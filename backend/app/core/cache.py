"""Redis caching utilities"""
import json
import hashlib
from typing import Optional, Any, Callable
from functools import wraps
import redis.asyncio as aioredis
from app.core.config import settings


class CacheService:
    """Service for caching with Redis"""

    def __init__(self, redis_client: aioredis.Redis):
        self.redis = redis_client

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            # Log error but don't fail the request
            print(f"Cache get error: {e}")
            return None

    async def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        """Set value in cache with TTL in seconds"""
        try:
            serialized = json.dumps(value, default=str)
            await self.redis.setex(key, ttl, serialized)
            return True
        except Exception as e:
            print(f"Cache set error: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        try:
            await self.redis.delete(key)
            return True
        except Exception as e:
            print(f"Cache delete error: {e}")
            return False

    async def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern"""
        try:
            keys = await self.redis.keys(pattern)
            if keys:
                return await self.redis.delete(*keys)
            return 0
        except Exception as e:
            print(f"Cache delete pattern error: {e}")
            return 0

    def cache_key(self, *args, **kwargs) -> str:
        """Generate cache key from arguments"""
        key_data = f"{args}{sorted(kwargs.items())}"
        return hashlib.md5(key_data.encode()).hexdigest()


def cached(ttl: int = 300, key_prefix: str = ""):
    """Decorator for caching function results

    Args:
        ttl: Time to live in seconds (default 5 minutes)
        key_prefix: Prefix for cache key
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get cache service from DI if available
            cache_service = kwargs.get('cache_service')
            if not cache_service:
                # Fallback to calling function directly
                return await func(*args, **kwargs)

            # Generate cache key
            cache_key = f"{key_prefix}:{func.__name__}:{cache_service.cache_key(*args, **kwargs)}"

            # Try to get from cache
            cached_result = await cache_service.get(cache_key)
            if cached_result is not None:
                return cached_result

            # Call function and cache result
            result = await func(*args, **kwargs)
            await cache_service.set(cache_key, result, ttl)

            return result

        return wrapper
    return decorator


# Common cache keys and TTLs
class CacheKeys:
    """Cache key prefixes"""
    SPEAKERS = "speakers"
    RECORDINGS = "recordings"
    COLLECTIONS = "collections"
    USER_PROGRESS = "user_progress"
    LEADERBOARD = "leaderboard"


class CacheTTL:
    """Cache TTL values in seconds"""
    SHORT = 60           # 1 minute
    MEDIUM = 300         # 5 minutes
    LONG = 1800          # 30 minutes
    VERY_LONG = 3600     # 1 hour
    DAY = 86400          # 24 hours
