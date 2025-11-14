"""Example usage of the Crypto MCP Server client"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.crypto_client import CryptoClient
import json


def print_section(title):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def main():
    """Run example usage scenarios"""
    
    # Initialize client
    print_section("Initializing Crypto Client")
    client = CryptoClient(exchange_id='binance')
    print(f"✓ Connected to {client.exchange_id}")
    
    # Example 1: Get current price
    print_section("Example 1: Get Current Price")
    try:
        price_data = client.get_current_price('BTC/USDT')
        print(f"Symbol: {price_data['symbol']}")
        print(f"Price: ${price_data['price']:,.2f}")
        print(f"Bid: ${price_data['bid']:,.2f}")
        print(f"Ask: ${price_data['ask']:,.2f}")
        print(f"Volume: {price_data['volume']:,.2f}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 2: Get market data
    print_section("Example 2: Get Market Data")
    try:
        market_data = client.get_market_data('ETH/USDT')
        print(f"Symbol: {market_data['symbol']}")
        print(f"Last: ${market_data['last']:,.2f}")
        print(f"High: ${market_data['high']:,.2f}")
        print(f"Low: ${market_data['low']:,.2f}")
        print(f"Change: {market_data['percentage']:.2f}%")
        print(f"Volume: {market_data['volume']:,.2f}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 3: Get historical data
    print_section("Example 3: Get Historical Data (Last 5 Days)")
    try:
        historical = client.get_historical_data('BTC/USDT', '1d', 5)
        print(f"Retrieved {len(historical)} candles:\n")
        for candle in historical:
            print(f"Date: {candle['datetime'][:10]}")
            print(f"  Open:  ${candle['open']:,.2f}")
            print(f"  High:  ${candle['high']:,.2f}")
            print(f"  Low:   ${candle['low']:,.2f}")
            print(f"  Close: ${candle['close']:,.2f}")
            print(f"  Volume: {candle['volume']:,.2f}")
            print()
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 4: List available exchanges
    print_section("Example 4: Available Exchanges")
    try:
        exchanges = client.list_exchanges()
        print(f"Total exchanges: {len(exchanges)}")
        print(f"Sample exchanges: {', '.join(exchanges[:10])}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 5: Get exchange markets
    print_section("Example 5: Available Markets")
    try:
        markets = client.get_exchange_markets()
        print(f"Total markets: {len(markets)}")
        print(f"Sample markets: {', '.join(markets[:20])}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 6: Get exchange info
    print_section("Example 6: Exchange Information")
    try:
        info = client.get_exchange_info()
        print(f"Exchange ID: {info['id']}")
        print(f"Exchange Name: {info['name']}")
        print(f"Countries: {', '.join(info['countries'])}")
        print(f"Supported timeframes: {', '.join(info['timeframes'].keys())}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 7: Multiple symbols
    print_section("Example 7: Multiple Symbols Comparison")
    symbols = ['BTC/USDT', 'ETH/USDT', 'BNB/USDT']
    try:
        print(f"{'Symbol':<12} {'Price':>12} {'Change':>10}")
        print("-" * 35)
        for symbol in symbols:
            data = client.get_market_data(symbol)
            print(f"{symbol:<12} ${data['last']:>11,.2f} {data['percentage']:>9.2f}%")
    except Exception as e:
        print(f"Error: {e}")
    
    print_section("Examples Complete")


if __name__ == "__main__":
    main()
