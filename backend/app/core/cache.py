"""Redis cache integration for improved performance."""

import json
from typing import Optional, Any, Callable
from functools import wraps

from redis import asyncio as aioredis

from app.core.config import settings

# Redis client (lazy initialization)
_redis_client: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    """Get or create Redis connection."""
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_client


async def close_redis():
    """Close Redis connection."""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


# Cache key helpers
def make_cache_key(prefix: str, *args, **kwargs) -> str:
    """Generate a cache key from prefix and arguments."""
    parts = [prefix]
    for arg in args:
        parts.append(str(arg))
    for key, value in sorted(kwargs.items()):
        parts.append(f"{key}={value}")
    return ":".join(parts)


# Cache decorator for async functions
def cached(prefix: str, ttl: int = 300):
    """Cache decorator for async functions using Redis.

    Usage:
        @cached("user", ttl=60)
        async def get_user(user_id: str):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                redis = await get_redis()
                cache_key = make_cache_key(prefix, *args, **kwargs)

                # Try to get from cache
                cached_value = await redis.get(cache_key)
                if cached_value is not None:
                    return json.loads(cached_value)

                # Execute function
                result = await func(*args, **kwargs)

                # Store in cache
                await redis.setex(cache_key, ttl, json.dumps(
                    result, default=str
                ))
                return result
            except Exception:
                # Fallback: execute function without cache
                return await func(*args, **kwargs)
        return wrapper
    return decorator


async def invalidate_cache(prefix: str, *args, **kwargs):
    """Invalidate a specific cache entry."""
    try:
        redis = await get_redis()
        cache_key = make_cache_key(prefix, *args, **kwargs)
        await redis.delete(cache_key)
    except Exception:
        pass


async def invalidate_cache_pattern(pattern: str):
    """Invalidate all cache entries matching a pattern."""
    try:
        redis = await get_redis()
        cursor = 0
        while True:
            cursor, keys = await redis.scan(cursor=cursor, match=pattern, count=100)
            if keys:
                await redis.delete(*keys)
            if cursor == 0:
                break
    except Exception:
        pass


# Concrete cache operations
async def cache_user_profile(user_id: str, data: dict, ttl: int = 600):
    """Cache user profile data."""
    redis = await get_redis()
    key = make_cache_key("user", "profile", user_id)
    await redis.setex(key, ttl, json.dumps(data, default=str))


async def get_cached_user_profile(user_id: str) -> Optional[dict]:
    """Get cached user profile."""
    try:
        redis = await get_redis()
        key = make_cache_key("user", "profile", user_id)
        data = await redis.get(key)
        return json.loads(data) if data else None
    except Exception:
        return None


async def cache_question_stats(question_id: str, data: dict, ttl: int = 300):
    """Cache question statistics."""
    redis = await get_redis()
    key = make_cache_key("question", "stats", question_id)
    await redis.setex(key, ttl, json.dumps(data, default=str))


async def cache_dashboard_data(student_id: str, data: dict, ttl: int = 120):
    """Cache student dashboard analytics."""
    redis = await get_redis()
    key = make_cache_key("dashboard", student_id)
    await redis.setex(key, ttl, json.dumps(data, default=str))
