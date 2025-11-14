"""
Cryptocurrency Market Data MCP Server
A robust MCP server for fetching real-time and historical cryptocurrency data
"""

import asyncio
import json
from datetime import datetime
from typing import Any, Optional, Sequence
import ccxt
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Resource, Tool, TextContent
import logging
from .cache import CacheManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("crypto-mcp-server")


class CryptoMCPServer:
    """MCP Server for cryptocurrency market data"""
    
    def __init__(self):
        self.server = Server("crypto-market-data")
        self.exchanges = {}
        self.cache = CacheManager(maxsize=1000, ttl=60)
        self.supported_exchanges = ['binance', 'coinbase', 'kraken', 'bitfinex']
        self._initialize_exchanges()
        self._setup_handlers()
    
    def _initialize_exchanges(self):
        """Initialize CCXT exchange instances"""
        for exchange_name in self.supported_exchanges:
            try:
                exchange_class = getattr(ccxt, exchange_name)
                self.exchanges[exchange_name] = exchange_class({
                    'enableRateLimit': True,
                    'timeout': 30000,
                })
                logger.info(f"Initialized {exchange_name} exchange")
            except Exception as e:
                logger.error(f"Failed to initialize {exchange_name}: {e}")
    
    def _setup_handlers(self):
        """Setup MCP protocol handlers"""
        
        @self.server.list_resources()
        async def list_resources() -> list[Resource]:
            """List available cryptocurrency data resources"""
            return [
                Resource(
                    uri="crypto://markets/list",
                    name="Available Markets",
                    mimeType="application/json",
                    description="List all available cryptocurrency markets"
                ),
                Resource(
                    uri="crypto://exchanges/list",
                    name="Supported Exchanges",
                    mimeType="application/json",
                    description="List all supported exchanges"
                ),
                Resource(
                    uri="crypto://ticker/{exchange}/{symbol}",
                    name="Real-time Ticker",
                    mimeType="application/json",
                    description="Get real-time ticker data for a symbol"
                ),
            ]
        
        @self.server.read_resource()
        async def read_resource(uri: str) -> str:
            """Read cryptocurrency data resource"""
            try:
                if uri == "crypto://markets/list":
                    markets = await self._get_all_markets()
                    return json.dumps(markets, indent=2)
                
                elif uri == "crypto://exchanges/list":
                    return json.dumps({
                        "exchanges": self.supported_exchanges,
                        "count": len(self.supported_exchanges)
                    }, indent=2)
                
                elif uri.startswith("crypto://ticker/"):
                    parts = uri.split("/")
                    if len(parts) >= 4:
                        exchange = parts[3]
                        symbol = parts[4] if len(parts) > 4 else "BTC/USDT"
                        ticker = await self._get_ticker(exchange, symbol)
                        return json.dumps(ticker, indent=2)
                
                return json.dumps({"error": "Resource not found"})
            
            except Exception as e:
                logger.error(f"Error reading resource {uri}: {e}")
                return json.dumps({"error": str(e)})
        
        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List available cryptocurrency tools"""
            return [
                Tool(
                    name="get_ticker",
                    description="Get real-time ticker data for a cryptocurrency pair",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "exchange": {
                                "type": "string",
                                "description": "Exchange name (binance, coinbase, kraken, bitfinex)",
                                "enum": self.supported_exchanges
                            },
                            "symbol": {
                                "type": "string",
                                "description": "Trading pair symbol (e.g., BTC/USDT, ETH/USD)",
                                "default": "BTC/USDT"
                            }
                        },
                        "required": ["exchange", "symbol"]
                    }
                ),
                Tool(
                    name="get_ohlcv",
                    description="Get historical OHLCV (candlestick) data",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "exchange": {
                                "type": "string",
                                "description": "Exchange name",
                                "enum": self.supported_exchanges
                            },
                            "symbol": {
                                "type": "string",
                                "description": "Trading pair symbol"
                            },
                            "timeframe": {
                                "type": "string",
                                "description": "Timeframe (1m, 5m, 15m, 1h, 4h, 1d)",
                                "default": "1d"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Number of candles to fetch",
                                "default": 100
                            }
                        },
                        "required": ["exchange", "symbol"]
                    }
                ),
                Tool(
                    name="get_order_book",
                    description="Get current order book (bids and asks)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "exchange": {
                                "type": "string",
                                "description": "Exchange name",
                                "enum": self.supported_exchanges
                            },
                            "symbol": {
                                "type": "string",
                                "description": "Trading pair symbol"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Number of orders to fetch",
                                "default": 20
                            }
                        },
                        "required": ["exchange", "symbol"]
                    }
                ),
                Tool(
                    name="get_trades",
                    description="Get recent trades for a symbol",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "exchange": {
                                "type": "string",
                                "description": "Exchange name",
                                "enum": self.supported_exchanges
                            },
                            "symbol": {
                                "type": "string",
                                "description": "Trading pair symbol"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Number of trades to fetch",
                                "default": 50
                            }
                        },
                        "required": ["exchange", "symbol"]
                    }
                ),
                Tool(
                    name="compare_prices",
                    description="Compare prices across multiple exchanges",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "symbol": {
                                "type": "string",
                                "description": "Trading pair symbol"
                            },
                            "exchanges": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of exchanges to compare",
                                "default": ["binance", "coinbase", "kraken"]
                            }
                        },
                        "required": ["symbol"]
                    }
                ),
                Tool(
                    name="get_market_summary",
                    description="Get comprehensive market summary for a symbol",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "exchange": {
                                "type": "string",
                                "description": "Exchange name",
                                "enum": self.supported_exchanges
                            },
                            "symbol": {
                                "type": "string",
                                "description": "Trading pair symbol"
                            }
                        },
                        "required": ["exchange", "symbol"]
                    }
                ),
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> Sequence[TextContent]:
            """Execute cryptocurrency data tool"""
            try:
                if name == "get_ticker":
                    result = await self._get_ticker(
                        arguments["exchange"],
                        arguments["symbol"]
                    )
                
                elif name == "get_ohlcv":
                    result = await self._get_ohlcv(
                        arguments["exchange"],
                        arguments["symbol"],
                        arguments.get("timeframe", "1d"),
                        arguments.get("limit", 100)
                    )
                
                elif name == "get_order_book":
                    result = await self._get_order_book(
                        arguments["exchange"],
                        arguments["symbol"],
                        arguments.get("limit", 20)
                    )
                
                elif name == "get_trades":
                    result = await self._get_trades(
                        arguments["exchange"],
                        arguments["symbol"],
                        arguments.get("limit", 50)
                    )
                
                elif name == "compare_prices":
                    result = await self._compare_prices(
                        arguments["symbol"],
                        arguments.get("exchanges", ["binance", "coinbase", "kraken"])
                    )
                
                elif name == "get_market_summary":
                    result = await self._get_market_summary(
                        arguments["exchange"],
                        arguments["symbol"]
                    )
                
                else:
                    result = {"error": f"Unknown tool: {name}"}
                
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            
            except Exception as e:
                logger.error(f"Error executing tool {name}: {e}")
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": str(e)})
                )]
    
    async def _get_ticker(self, exchange_name: str, symbol: str) -> dict:
        """Get real-time ticker data with caching"""
        # Check cache first
        cached = self.cache.get("ticker", exchange_name, symbol)
        if cached:
            return cached
        
        if exchange_name not in self.exchanges:
            raise ValueError(f"Exchange {exchange_name} not supported")
        
        exchange = self.exchanges[exchange_name]
        ticker = exchange.fetch_ticker(symbol)
        
        result = {
            "exchange": exchange_name,
            "symbol": symbol,
            "timestamp": ticker.get('timestamp'),
            "datetime": ticker.get('datetime'),
            "last": ticker.get('last'),
            "bid": ticker.get('bid'),
            "ask": ticker.get('ask'),
            "high": ticker.get('high'),
            "low": ticker.get('low'),
            "volume": ticker.get('baseVolume'),
            "change": ticker.get('change'),
            "percentage": ticker.get('percentage'),
        }
        
        # Cache the result
        self.cache.set(result, "ticker", exchange_name, symbol)
        return result
    
    async def _get_ohlcv(self, exchange_name: str, symbol: str, 
                         timeframe: str, limit: int) -> dict:
        """Get historical OHLCV data"""
        if exchange_name not in self.exchanges:
            raise ValueError(f"Exchange {exchange_name} not supported")
        
        exchange = self.exchanges[exchange_name]
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        
        return {
            "exchange": exchange_name,
            "symbol": symbol,
            "timeframe": timeframe,
            "count": len(ohlcv),
            "data": [
                {
                    "timestamp": candle[0],
                    "datetime": datetime.fromtimestamp(candle[0]/1000).isoformat(),
                    "open": candle[1],
                    "high": candle[2],
                    "low": candle[3],
                    "close": candle[4],
                    "volume": candle[5]
                }
                for candle in ohlcv
            ]
        }
    
    async def _get_order_book(self, exchange_name: str, symbol: str, 
                              limit: int) -> dict:
        """Get order book data"""
        if exchange_name not in self.exchanges:
            raise ValueError(f"Exchange {exchange_name} not supported")
        
        exchange = self.exchanges[exchange_name]
        order_book = exchange.fetch_order_book(symbol, limit)
        
        return {
            "exchange": exchange_name,
            "symbol": symbol,
            "timestamp": order_book.get('timestamp'),
            "datetime": order_book.get('datetime'),
            "bids": order_book['bids'][:limit],
            "asks": order_book['asks'][:limit],
            "bid_count": len(order_book['bids']),
            "ask_count": len(order_book['asks']),
        }
    
    async def _get_trades(self, exchange_name: str, symbol: str, 
                          limit: int) -> dict:
        """Get recent trades"""
        if exchange_name not in self.exchanges:
            raise ValueError(f"Exchange {exchange_name} not supported")
        
        exchange = self.exchanges[exchange_name]
        trades = exchange.fetch_trades(symbol, limit=limit)
        
        return {
            "exchange": exchange_name,
            "symbol": symbol,
            "count": len(trades),
            "trades": [
                {
                    "id": trade.get('id'),
                    "timestamp": trade.get('timestamp'),
                    "datetime": trade.get('datetime'),
                    "price": trade.get('price'),
                    "amount": trade.get('amount'),
                    "side": trade.get('side'),
                }
                for trade in trades
            ]
        }
    
    async def _compare_prices(self, symbol: str, exchange_names: list) -> dict:
        """Compare prices across multiple exchanges"""
        results = []
        
        for exchange_name in exchange_names:
            if exchange_name in self.exchanges:
                try:
                    ticker = await self._get_ticker(exchange_name, symbol)
                    results.append({
                        "exchange": exchange_name,
                        "price": ticker.get('last'),
                        "volume": ticker.get('volume'),
                        "bid": ticker.get('bid'),
                        "ask": ticker.get('ask'),
                    })
                except Exception as e:
                    logger.error(f"Error fetching from {exchange_name}: {e}")
                    results.append({
                        "exchange": exchange_name,
                        "error": str(e)
                    })
        
        # Calculate statistics
        prices = [r['price'] for r in results if 'price' in r and r['price']]
        
        return {
            "symbol": symbol,
            "comparison": results,
            "statistics": {
                "avg_price": sum(prices) / len(prices) if prices else None,
                "min_price": min(prices) if prices else None,
                "max_price": max(prices) if prices else None,
                "spread": max(prices) - min(prices) if prices else None,
            }
        }
    
    async def _get_market_summary(self, exchange_name: str, symbol: str) -> dict:
        """Get comprehensive market summary"""
        ticker = await self._get_ticker(exchange_name, symbol)
        order_book = await self._get_order_book(exchange_name, symbol, 10)
        trades = await self._get_trades(exchange_name, symbol, 20)
        
        return {
            "exchange": exchange_name,
            "symbol": symbol,
            "ticker": ticker,
            "order_book_snapshot": {
                "top_bid": order_book['bids'][0] if order_book['bids'] else None,
                "top_ask": order_book['asks'][0] if order_book['asks'] else None,
                "spread": order_book['asks'][0][0] - order_book['bids'][0][0] 
                         if order_book['bids'] and order_book['asks'] else None,
            },
            "recent_trades": trades['trades'][:5],
        }
    
    async def _get_all_markets(self) -> dict:
        """Get all available markets from exchanges"""
        all_markets = {}
        
        for exchange_name, exchange in self.exchanges.items():
            try:
                markets = exchange.load_markets()
                all_markets[exchange_name] = {
                    "count": len(markets),
                    "symbols": list(markets.keys())[:50]  # Limit for response size
                }
            except Exception as e:
                logger.error(f"Error loading markets for {exchange_name}: {e}")
                all_markets[exchange_name] = {"error": str(e)}
        
        return all_markets
    
    async def run(self):
        """Run the MCP server"""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


async def main():
    """Main entry point"""
    server = CryptoMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())