"""Rate limiting middleware using Redis"""
import json
import time
import logging
from fastapi import Request
from fastapi.responses import JSONResponse

from core.config import settings
from db.redis_client import get_redis

logger = logging.getLogger(__name__)


async def rate_limit_middleware(request: Request, call_next):
    """Rate limiting using Redis sliding window"""
    if not request.url.path.startswith("/api/extract"):
        return await call_next(request)

    client_ip = request.client.host if request.client else "unknown"
    redis_key = f"rate_limit:{client_ip}"

    try:
        redis = await get_redis()
        now = time.time()
        window_start = now - settings.RATE_LIMIT_WINDOW

        pipe = redis.pipeline()
        pipe.zremrangebyscore(redis_key, 0, window_start)
        pipe.zadd(redis_key, {str(now): now})
        pipe.zcard(redis_key)
        pipe.expire(redis_key, settings.RATE_LIMIT_WINDOW)
        results = await pipe.execute()

        request_count = results[2]

        if request_count > settings.RATE_LIMIT_REQUESTS:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded. Please try again later.",
                    "retry_after": settings.RATE_LIMIT_WINDOW,
                },
                headers={"Retry-After": str(settings.RATE_LIMIT_WINDOW)},
            )

    except Exception as e:
        logger.error(f"Rate limiter error: {e}")
        # Fail open - allow request if Redis is unavailable

    response = await call_next(request)
    return response
