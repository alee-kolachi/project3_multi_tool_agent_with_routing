"""
core/cache.py
Simple caching system to reduce redundant API calls.
"""

import time
from typing import Any, Optional, Dict, Tuple
import hashlib
import json


class Cache:
    """
    Simple in-memory cache with TTL (time-to-live).
    
    Features:
    - Time-based expiration
    - Size limits
    - Cache statistics
    """
    
    def __init__(self, default_ttl: int = 300, max_size: int = 100):
        """
        Initialize cache.
        
        Args:
            default_ttl: Default time-to-live in seconds (5 minutes)
            max_size: Maximum number of cached items
        """
        self.default_ttl = default_ttl
        self.max_size = max_size
        self._cache: Dict[str, Tuple[Any, float]] = {}
        self._hits = 0
        self._misses = 0
    
    def _generate_key(self, key: Any) -> str:
        """
        Generate a cache key from any hashable object.
        
        Args:
            key: Key object (will be converted to string)
            
        Returns:
            Hash string
        """
        if isinstance(key, dict):
            # Sort dict for consistent hashing
            key_str = json.dumps(key, sort_keys=True)
        else:
            key_str = str(key)
        
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get(self, key: Any) -> Optional[Any]:
        """
        Get a value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        cache_key = self._generate_key(key)
        
        if cache_key not in self._cache:
            self._misses += 1
            return None
        
        value, expiry = self._cache[cache_key]
        
        # Check if expired
        if time.time() > expiry:
            del self._cache[cache_key]
            self._misses += 1
            return None
        
        self._hits += 1
        return value
    
    def set(self, key: Any, value: Any, ttl: Optional[int] = None) -> None:
        """
        Set a value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (uses default if None)
        """
        cache_key = self._generate_key(key)
        
        # Enforce max size
        if len(self._cache) >= self.max_size and cache_key not in self._cache:
            # Remove oldest entry
            oldest_key = min(self._cache.keys(), key=lambda k: self._cache[k][1])
            del self._cache[oldest_key]
        
        ttl = ttl if ttl is not None else self.default_ttl
        expiry = time.time() + ttl
        
        self._cache[cache_key] = (value, expiry)
    
    def delete(self, key: Any) -> bool:
        """
        Delete a value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if deleted, False if not found
        """
        cache_key = self._generate_key(key)
        if cache_key in self._cache:
            del self._cache[cache_key]
            return True
        return False
    
    def clear(self) -> None:
        """Clear all cached values."""
        self._cache.clear()
        self._hits = 0
        self._misses = 0
    
    def cleanup_expired(self) -> int:
        """
        Remove all expired entries.
        
        Returns:
            Number of entries removed
        """
        current_time = time.time()
        expired_keys = [
            key for key, (_, expiry) in self._cache.items()
            if current_time > expiry
        ]
        
        for key in expired_keys:
            del self._cache[key]
        
        return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dict with cache stats
        """
        total_requests = self._hits + self._misses
        hit_rate = (self._hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'size': len(self._cache),
            'max_size': self.max_size,
            'hits': self._hits,
            'misses': self._misses,
            'hit_rate': f"{hit_rate:.1f}%",
            'total_requests': total_requests
        }
    
    def __len__(self) -> int:
        """Return number of cached items."""
        return len(self._cache)
    
    def __repr__(self) -> str:
        return f"Cache(size={len(self._cache)}, hits={self._hits}, misses={self._misses})"


# Global cache instance
_global_cache: Optional[Cache] = None


def get_cache() -> Cache:
    """Get the global cache instance."""
    global _global_cache
    if _global_cache is None:
        _global_cache = Cache()
    return _global_cache