"""Tests for cache module"""

import pytest
import time
from src.cache import CacheManager


class TestCacheManager:
    """Test cases for CacheManager"""
    
    def test_cache_initialization(self):
        """Test cache initialization"""
        cache = CacheManager(maxsize=100, ttl=60)
        assert len(cache) == 0
    
    def test_cache_set_and_get(self):
        """Test setting and getting cache values"""
        cache = CacheManager(maxsize=100, ttl=60)
        cache.set("test_value", "key1", param="value1")
        result = cache.get("key1", param="value1")
        assert result == "test_value"
    
    def test_cache_miss(self):
        """Test cache miss returns None"""
        cache = CacheManager(maxsize=100, ttl=60)
        result = cache.get("nonexistent_key")
        assert result is None
    
    def test_cache_ttl_expiration(self):
        """Test cache expiration after TTL"""
        cache = CacheManager(maxsize=100, ttl=1)  # 1 second TTL
        cache.set("test_value", "key1")
        
        # Should be in cache immediately
        assert cache.get("key1") == "test_value"
        
        # Wait for expiration
        time.sleep(1.5)
        
        # Should be expired
        assert cache.get("key1") is None
    
    def test_cache_clear(self):
        """Test clearing cache"""
        cache = CacheManager(maxsize=100, ttl=60)
        cache.set("value1", "key1")
        cache.set("value2", "key2")
        assert len(cache) == 2
        
        cache.clear()
        assert len(cache) == 0
    
    def test_cache_key_generation(self):
        """Test cache key generation with different arguments"""
        cache = CacheManager(maxsize=100, ttl=60)
        
        # Same args should generate same key
        cache.set("value1", "arg1", "arg2", kwarg1="val1")
        result = cache.get("arg1", "arg2", kwarg1="val1")
        assert result == "value1"
        
        # Different args should generate different key
        result = cache.get("arg1", "arg2", kwarg1="val2")
        assert result is None
    
    def test_cache_maxsize(self):
        """Test cache respects maxsize"""
        cache = CacheManager(maxsize=2, ttl=60)
        cache.set("value1", "key1")
        cache.set("value2", "key2")
        cache.set("value3", "key3")
        
        # Cache should not exceed maxsize
        assert len(cache) <= 2
