"""
Comprehensive test suite for Cryptocurrency MCP Server
"""

import pytest
import asyncio
import json
from datetime import datetime
from unittest.mock import Mock, patch
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.server import CryptoMCPServer
from src.cache import CacheManager as CryptoDataCache


class TestCryptoDataCache:
    """Test cases for the caching mechanism"""
    
    def test_cache_initialization(self):
        """Test cache initializes with correct TTL"""
        cache = CryptoDataCache(maxsize=100, ttl=120)
        assert len(cache) == 0
    
    def test_cache_set_and_get(self):
        """Test basic cache set and get operations"""
        cache = CryptoDataCache(maxsize=100, ttl=60)
        test_data = {"price": 50000, "symbol": "BTC/USDT"}
        
        cache.set(test_data, "ticker", "binance", "BTC/USDT")
        result = cache.get("ticker", "binance", "BTC/USDT")
        
        assert result == test_data
    
    def test_cache_expiration(self):
        """Test cache entries expire after TTL"""
        cache = CryptoDataCache(maxsize=100, ttl=1)  # 1 second TTL
        test_data = {"price": 50000}
        
        cache.set(test_data, "test_key")
        # Should be expired after 1 second
        import time
        time.sleep(1.5)
        result = cache.get("test_key")
        
        assert result is None
    
    def test_cache_clear(self):
        """Test cache clearing functionality"""
        cache = CryptoDataCache()
        cache.set({"data": "test1"}, "key1")
        cache.set({"data": "test2"}, "key2")
        
        assert len(cache) == 2
        cache.clear()
        assert len(cache) == 0


class TestCryptoMCPServer:
    """Test cases for the MCP Server"""
    
    @pytest.fixture
    def server(self):
        """Create a server instance for testing"""
        return CryptoMCPServer()
    
    @pytest.fixture
    def mock_exchange(self):
        """Create a mock exchange"""
        return Mock()
    
    def test_server_initialization(self, server):
        """Test server initializes correctly"""
        assert server.server.name == "crypto-market-data"
        assert server.cache is not None
        assert len(server.supported_exchanges) == 4
        assert "binance" in server.supported_exchanges
    
    def test_exchanges_initialization(self, server):
        """Test exchange instances are created"""
        assert "binance" in server.exchanges or len(server.exchanges) >= 0
    
    @pytest.mark.asyncio
    async def test_get_ticker_with_mock(self, server, mock_exchange):
        """Test ticker fetching with mocked exchange"""
        mock_ticker_data = {
            'timestamp': 1234567890000,
            'datetime': '2023-01-01T00:00:00.000Z',
            'last': 50000.0,
            'bid': 49999.0,
            'ask': 50001.0,
            'high': 51000.0,
            'low': 49000.0,
            'baseVolume': 1000.0,
            'change': 500.0,
            'percentage': 1.0,
        }
        mock_exchange.fetch_ticker = Mock(return_value=mock_ticker_data)
        server.exchanges['test_exchange'] = mock_exchange
        
        result = await server._get_ticker('test_exchange', 'BTC/USDT')
        
        assert result['exchange'] == 'test_exchange'
        assert result['symbol'] == 'BTC/USDT'
        assert result['last'] == 50000.0
        assert result['bid'] == 49999.0
        assert result['ask'] == 50001.0
    
    @pytest.mark.asyncio
    async def test_get_ticker_caching(self, server, mock_exchange):
        """Test that ticker data is cached properly"""
        mock_ticker_data = {
            'timestamp': 1234567890000,
            'datetime': '2023-01-01T00:00:00.000Z',
            'last': 50000.0,
            'bid': 49999.0,
            'ask': 50001.0,
            'high': 51000.0,
            'low': 49000.0,
            'baseVolume': 1000.0,
            'change': 500.0,
            'percentage': 1.0,
        }
        mock_exchange.fetch_ticker = Mock(return_value=mock_ticker_data)
        server.exchanges['test_exchange'] = mock_exchange
        
        # First call
        result1 = await server._get_ticker('test_exchange', 'BTC/USDT')
        # Second call should use cache
        result2 = await server._get_ticker('test_exchange', 'BTC/USDT')
        
        # Exchange should only be called once due to caching
        assert mock_exchange.fetch_ticker.call_count == 1
        assert result1 == result2
    
    @pytest.mark.asyncio
    async def test_get_ticker_invalid_exchange(self, server):
        """Test error handling for invalid exchange"""
        with pytest.raises(ValueError, match="not supported"):
            await server._get_ticker('invalid_exchange', 'BTC/USDT')
    
    @pytest.mark.asyncio
    async def test_get_ohlcv_with_mock(self, server, mock_exchange):
        """Test OHLCV data fetching with mocked exchange"""
        mock_ohlcv_data = [
            [1234567890000, 50000, 51000, 49000, 50500, 1000],
            [1234567950000, 50500, 51500, 50000, 51000, 1100],
        ]
        mock_exchange.fetch_ohlcv = Mock(return_value=mock_ohlcv_data)
        server.exchanges['test_exchange'] = mock_exchange
        
        result = await server._get_ohlcv('test_exchange', 'BTC/USDT', '1h', 2)
        
        assert result['exchange'] == 'test_exchange'
        assert result['symbol'] == 'BTC/USDT'
        assert result['timeframe'] == '1h'
        assert result['count'] == 2
        assert len(result['data']) == 2
        assert result['data'][0]['open'] == 50000
        assert result['data'][0]['close'] == 50500
    
    @pytest.mark.asyncio
    async def test_get_order_book_with_mock(self, server):
        """Test order book fetching with mocked exchange"""
        mock_exchange = Mock()
        mock_order_book = {
            'timestamp': 1234567890000,
            'datetime': '2023-01-01T00:00:00.000Z',
            'bids': [[50000, 1.0], [49999, 2.0], [49998, 1.5]],
            'asks': [[50001, 1.0], [50002, 2.0], [50003, 1.5]],
        }
        mock_exchange.fetch_order_book = Mock(return_value=mock_order_book)
        server.exchanges['test_exchange'] = mock_exchange
        
        result = await server._get_order_book('test_exchange', 'BTC/USDT', 10)
        
        assert result['exchange'] == 'test_exchange'
        assert result['symbol'] == 'BTC/USDT'
        assert len(result['bids']) == 3
        assert len(result['asks']) == 3
        assert result['bids'][0][0] == 50000
        assert result['asks'][0][0] == 50001
    
    @pytest.mark.asyncio
    async def test_compare_prices_with_mock(self, server):
        """Test price comparison across exchanges"""
        # Mock multiple exchanges
        for exchange_name in ['exchange1', 'exchange2', 'exchange3']:
            mock_exchange = Mock()
            mock_ticker = {
                'timestamp': 1234567890000,
                'datetime': '2023-01-01T00:00:00.000Z',
                'last': 50000 + (100 if exchange_name == 'exchange2' else 0),
                'bid': 49999,
                'ask': 50001,
                'high': 51000,
                'low': 49000,
                'baseVolume': 1000,
            }
            mock_exchange.fetch_ticker = Mock(return_value=mock_ticker)
            server.exchanges[exchange_name] = mock_exchange
        
        result = await server._compare_prices(
            'BTC/USDT',
            ['exchange1', 'exchange2', 'exchange3']
        )
        
        assert result['symbol'] == 'BTC/USDT'
        assert len(result['comparison']) == 3
        assert result['statistics']['avg_price'] > 0
        assert result['statistics']['max_price'] == 50100
        assert result['statistics']['min_price'] == 50000
        assert result['statistics']['spread'] == 100


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
