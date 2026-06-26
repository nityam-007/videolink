"""Caching service using Redis"""
import hashlib
import json
import logging
from typing import Optional

from core.config import settings
from db.redis_client import get_redis

logger = logging.getLogger(__name__)


def make_cache_key(url: str) -> str:
    """Create a consistent cache key from URL"""
    url_hash = hashlib.sha256(url.encode()).hexdigest()[:16]
    return f"extract:{url_hash}"


async def get_cached_result(url: str) -> Optional[dict]:
    """Get cached extraction result"""
    try:
        redis = await get_redis()
        key = make_cache_key(url)
        data = await redis.get(key)
        if data:
            logger.info(f"Cache HIT for {url}")
            return json.loads(data)
    except Exception as e:
        logger.error(f"Cache get error: {e}")
    return None


async def cache_result(url: str, result: dict, ttl: int = None) -> bool:
    """Cache an extraction result"""
    try:
        redis = await get_redis()
        key = make_cache_key(url)
        ttl = ttl or settings.CACHE_TTL
        await redis.setex(key, ttl, json.dumps(result))
        logger.info(f"Cached result for {url} (TTL: {ttl}s)")
        return True
    except Exception as e:
        logger.error(f"Cache set error: {e}")
        return False


async def invalidate_cache(url: str) -> bool:
    """Invalidate cached result for a URL"""
    try:
        redis = await get_redis()
        key = make_cache_key(url)
        await redis.delete(key)
        return True
    except Exception as e:
        logger.error(f"Cache invalidation error: {e}")
        return False
