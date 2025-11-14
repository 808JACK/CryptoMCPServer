"""Caching utilities for the MCP server"""

from cachetools import TTLCache
from typing import Any, Optional
import hashlib
import json


class CacheManager:
    """Manages caching for API responses"""
    
    def __init__(self, maxsize: int = 1000, ttl: int = 60):
        """
        Initialize cache manager
        
        Args:
            maxsize: Maximum number of items in cache
            ttl: Time to live in seconds
        """
        self.cache = TTLCache(maxsize=maxsize, ttl=ttl)
    
    def _generate_key(self, *args, **kwargs) -> str:
        """Generate cache key from arguments"""
        key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True)
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, *args, **kwargs) -> Optional[Any]:
        """Get value from cache"""
        key = self._generate_key(*args, **kwargs)
        return self.cache.get(key)
    
    def set(self, value: Any, *args, **kwargs) -> None:
        """Set value in cache"""
        key = self._generate_key(*args, **kwargs)
        self.cache[key] = value
    
    def clear(self) -> None:
        """Clear all cache"""
        self.cache.clear()
    
    def __len__(self) -> int:
        """Get cache size"""
        return len(self.cache)
