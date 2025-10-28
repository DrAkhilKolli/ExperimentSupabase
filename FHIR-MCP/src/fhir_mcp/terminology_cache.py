"""
Enhanced Terminology Caching Layer for FHIR-MCP.

This module provides intelligent caching for terminology operations with:
- Multi-level caching (memory + Redis)
- TTL management
- Cache invalidation strategies
- Performance optimization
"""

import hashlib
import json
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from cachetools import TTLCache, LRUCache
from loguru import logger
import asyncio

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logger.warning("Redis not available. Using memory-only caching.")


class TerminologyCacheManager:
    """
    Advanced caching manager for terminology operations with multi-level support.
    
    Features:
    - L1 Cache: In-memory LRU for hot data
    - L2 Cache: Redis for distributed caching (optional)
    - Smart TTL management based on operation type
    - Cache key generation with content hashing
    - Batch operation support
    """
    
    def __init__(
        self,
        redis_url: Optional[str] = None,
        l1_max_size: int = 500,
        l1_ttl: int = 300,  # 5 minutes
        l2_ttl: int = 3600,  # 1 hour
        enable_redis: bool = True
    ):
        """Initialize the caching manager."""
        # L1 Cache: Fast in-memory cache
        self._l1_cache = TTLCache(maxsize=l1_max_size, ttl=l1_ttl)
        self._l1_ttl = l1_ttl
        self._l2_ttl = l2_ttl
        
        # L2 Cache: Redis for distributed/persistent caching
        self._redis_client: Optional[redis.Redis] = None
        self._redis_enabled = enable_redis and REDIS_AVAILABLE and redis_url
        
        if self._redis_enabled:
            try:
                self._redis_client = redis.from_url(
                    redis_url,
                    encoding="utf-8",
                    decode_responses=True
                )
                logger.info("Redis caching enabled for terminology services")
            except Exception as e:
                logger.warning(f"Failed to initialize Redis: {e}. Using memory-only caching.")
                self._redis_enabled = False
        
        # Statistics
        self._stats = {
            "l1_hits": 0,
            "l2_hits": 0,
            "misses": 0,
            "sets": 0,
            "evictions": 0
        }
    
    async def close(self):
        """Close Redis connection."""
        if self._redis_client:
            await self._redis_client.close()
    
    def _generate_cache_key(self, operation: str, params: Dict[str, Any]) -> str:
        """
        Generate a deterministic cache key for an operation.
        
        Args:
            operation: Operation name (expand, lookup, validate, etc.)
            params: Operation parameters
            
        Returns:
            SHA256-based cache key
        """
        # Sort params to ensure consistency
        sorted_params = json.dumps(params, sort_keys=True)
        key_string = f"{operation}:{sorted_params}"
        hash_digest = hashlib.sha256(key_string.encode()).hexdigest()
        return f"terminology:{operation}:{hash_digest[:16]}"
    
    async def get(self, operation: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached result for a terminology operation.
        
        Args:
            operation: Operation name
            params: Operation parameters
            
        Returns:
            Cached result or None if not found
        """
        cache_key = self._generate_cache_key(operation, params)
        
        # Try L1 cache first
        if cache_key in self._l1_cache:
            self._stats["l1_hits"] += 1
            logger.debug(f"L1 cache hit for {operation}")
            return self._l1_cache[cache_key]
        
        # Try L2 cache (Redis)
        if self._redis_enabled and self._redis_client:
            try:
                cached_data = await self._redis_client.get(cache_key)
                if cached_data:
                    result = json.loads(cached_data)
                    # Populate L1 cache
                    self._l1_cache[cache_key] = result
                    self._stats["l2_hits"] += 1
                    logger.debug(f"L2 cache hit for {operation}")
                    return result
            except Exception as e:
                logger.warning(f"Redis get failed: {e}")
        
        self._stats["misses"] += 1
        return None
    
    async def set(
        self,
        operation: str,
        params: Dict[str, Any],
        result: Dict[str, Any],
        ttl: Optional[int] = None
    ):
        """
        Cache a terminology operation result.
        
        Args:
            operation: Operation name
            params: Operation parameters
            result: Operation result to cache
            ttl: Time-to-live in seconds (uses defaults if not specified)
        """
        cache_key = self._generate_cache_key(operation, params)
        
        # Set in L1 cache
        self._l1_cache[cache_key] = result
        
        # Set in L2 cache (Redis)
        if self._redis_enabled and self._redis_client:
            try:
                l2_ttl = ttl or self._l2_ttl
                await self._redis_client.setex(
                    cache_key,
                    l2_ttl,
                    json.dumps(result)
                )
                logger.debug(f"Cached {operation} result in L1+L2")
            except Exception as e:
                logger.warning(f"Redis set failed: {e}")
        else:
            logger.debug(f"Cached {operation} result in L1")
        
        self._stats["sets"] += 1
    
    async def invalidate(self, operation: str, params: Optional[Dict[str, Any]] = None):
        """
        Invalidate cache entries.
        
        Args:
            operation: Operation name
            params: Specific parameters to invalidate (None = invalidate all for operation)
        """
        if params:
            # Invalidate specific entry
            cache_key = self._generate_cache_key(operation, params)
            if cache_key in self._l1_cache:
                del self._l1_cache[cache_key]
            
            if self._redis_enabled and self._redis_client:
                try:
                    await self._redis_client.delete(cache_key)
                except Exception as e:
                    logger.warning(f"Redis delete failed: {e}")
        else:
            # Invalidate all entries for operation
            pattern = f"terminology:{operation}:*"
            
            # Clear L1
            keys_to_delete = [k for k in self._l1_cache.keys() if k.startswith(f"terminology:{operation}:")]
            for key in keys_to_delete:
                del self._l1_cache[key]
            
            # Clear L2
            if self._redis_enabled and self._redis_client:
                try:
                    cursor = 0
                    while True:
                        cursor, keys = await self._redis_client.scan(cursor, match=pattern, count=100)
                        if keys:
                            await self._redis_client.delete(*keys)
                        if cursor == 0:
                            break
                except Exception as e:
                    logger.warning(f"Redis pattern delete failed: {e}")
        
        logger.info(f"Invalidated cache for operation: {operation}")
    
    async def invalidate_value_set(self, url: str):
        """Invalidate all cache entries related to a ValueSet URL."""
        # This is a simplified version - in production, you'd track ValueSet URLs
        await self.invalidate("expand")
        await self.invalidate("validate_code")
        logger.info(f"Invalidated cache for ValueSet: {url}")
    
    async def invalidate_code_system(self, url: str):
        """Invalidate all cache entries related to a CodeSystem URL."""
        await self.invalidate("lookup")
        await self.invalidate("subsumes")
        logger.info(f"Invalidated cache for CodeSystem: {url}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self._stats["l1_hits"] + self._stats["l2_hits"] + self._stats["misses"]
        hit_rate = (
            (self._stats["l1_hits"] + self._stats["l2_hits"]) / total_requests * 100
            if total_requests > 0 else 0
        )
        
        return {
            **self._stats,
            "l1_size": len(self._l1_cache),
            "l1_max_size": self._l1_cache.maxsize,
            "total_requests": total_requests,
            "hit_rate": round(hit_rate, 2),
            "redis_enabled": self._redis_enabled
        }
    
    def clear_stats(self):
        """Reset statistics."""
        self._stats = {
            "l1_hits": 0,
            "l2_hits": 0,
            "misses": 0,
            "sets": 0,
            "evictions": 0
        }


class CachingStrategy:
    """
    Smart caching strategies for different terminology operations.
    """
    
    # Default TTLs by operation type (in seconds)
    TTL_CONFIG = {
        # ValueSet operations
        "expand": 3600,  # 1 hour (expansions are expensive)
        "validate_code": 1800,  # 30 minutes
        
        # CodeSystem operations
        "lookup": 7200,  # 2 hours (code definitions rarely change)
        "subsumes": 7200,  # 2 hours
        "validate_code_system": 1800,  # 30 minutes
        
        # ConceptMap operations
        "translate": 3600,  # 1 hour
        "closure": 86400,  # 24 hours (rarely changes)
        
        # Search operations
        "search_value_sets": 600,  # 10 minutes (metadata changes more frequently)
        "search_code_systems": 600,  # 10 minutes
        "search_concept_maps": 600,  # 10 minutes
    }
    
    @classmethod
    def get_ttl(cls, operation: str, params: Dict[str, Any]) -> int:
        """
        Get appropriate TTL for an operation based on its characteristics.
        
        Args:
            operation: Operation name
            params: Operation parameters
            
        Returns:
            TTL in seconds
        """
        base_ttl = cls.TTL_CONFIG.get(operation, 300)  # Default 5 minutes
        
        # Adjust TTL based on parameters
        if operation == "expand":
            # Larger expansions can be cached longer
            if params.get("count", 100) > 1000:
                return base_ttl * 2
            # Filtered expansions cached for less time
            if params.get("filter"):
                return base_ttl // 2
        
        if operation == "validate_code":
            # Active-only validations can be cached longer
            if params.get("activeOnly"):
                return base_ttl * 2
        
        return base_ttl
    
    @classmethod
    def should_cache(cls, operation: str, params: Dict[str, Any], result: Dict[str, Any]) -> bool:
        """
        Determine if a result should be cached.
        
        Args:
            operation: Operation name
            params: Operation parameters
            result: Operation result
            
        Returns:
            True if should cache, False otherwise
        """
        # Don't cache errors
        if result.get("resourceType") == "OperationOutcome":
            severity = result.get("issue", [{}])[0].get("severity")
            if severity in ["error", "fatal"]:
                return False
        
        # Don't cache empty expansions
        if operation == "expand":
            expansion = result.get("expansion", {})
            if not expansion.get("contains"):
                return False
        
        # Don't cache failed validations (they might succeed later)
        if operation in ["validate_code", "validate_code_system"]:
            if not result.get("result"):
                return False
        
        return True


# Global cache manager instance
_cache_manager: Optional[TerminologyCacheManager] = None


async def get_cache_manager(
    redis_url: Optional[str] = None,
    **kwargs
) -> TerminologyCacheManager:
    """Get or create the global cache manager instance."""
    global _cache_manager
    
    if _cache_manager is None:
        _cache_manager = TerminologyCacheManager(redis_url=redis_url, **kwargs)
    
    return _cache_manager


async def close_cache_manager():
    """Close the global cache manager."""
    global _cache_manager
    
    if _cache_manager:
        await _cache_manager.close()
        _cache_manager = None
