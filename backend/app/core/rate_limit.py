"""
Rate limiting middleware and utilities
"""

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request, HTTPException, status
from typing import Optional
import redis.asyncio as redis
from datetime import datetime, timedelta
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200/hour", "50/minute"],
    storage_uri=f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
    strategy="fixed-window",
)


class RateLimitConfig:
    """Rate limit configurations for different endpoint types"""

    # Authentication endpoints (more restrictive)
    AUTH_STRICT = "5/minute"  # Login, register
    AUTH_MODERATE = "10/minute"  # Token refresh

    # API endpoints
    API_DEFAULT = "100/minute"
    API_HEAVY = "20/minute"  # AI-powered endpoints
    API_LIGHT = "200/minute"  # Simple reads

    # Admin endpoints
    ADMIN_DEFAULT = "50/minute"

    # Public endpoints
    PUBLIC = "500/minute"


async def check_user_rate_limit(
    request: Request,
    user_id: Optional[str] = None,
    limit: str = "100/minute"
) -> bool:
    """
    Check rate limit for authenticated users
    Uses user_id instead of IP for better tracking
    """
    if not user_id:
        return True

    try:
        # Get Redis connection
        redis_client = redis.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
        )

        # Parse limit (e.g., "100/minute")
        count, period = limit.split("/")
        count = int(count)

        # Determine TTL in seconds
        ttl_map = {
            "second": 1,
            "minute": 60,
            "hour": 3600,
            "day": 86400
        }
        ttl = ttl_map.get(period, 60)

        # Rate limit key
        key = f"rate_limit:user:{user_id}:{period}"

        # Increment counter
        current = await redis_client.incr(key)

        # Set TTL on first request
        if current == 1:
            await redis_client.expire(key, ttl)

        await redis_client.close()

        # Check if limit exceeded
        if current > count:
            logger.warning(
                f"Rate limit exceeded for user {user_id}: {current}/{count} per {period}"
            )
            return False

        return True

    except Exception as e:
        logger.error(f"Error checking user rate limit: {e}")
        # Fail open - allow request if rate limit check fails
        return True


class IPRateLimitMiddleware:
    """
    Middleware for IP-based rate limiting with configurable limits
    """

    def __init__(self, app, requests_per_minute: int = 100):
        self.app = app
        self.requests_per_minute = requests_per_minute
        self.window_size = 60  # seconds

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        # Get client IP
        client_ip = None
        for header_name, header_value in scope.get("headers", []):
            if header_name == b"x-forwarded-for":
                client_ip = header_value.decode().split(",")[0].strip()
                break
            elif header_name == b"x-real-ip":
                client_ip = header_value.decode()
                break

        if not client_ip:
            client_ip = scope.get("client", ["unknown"])[0]

        # Check rate limit
        try:
            redis_client = redis.from_url(
                f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
            )

            key = f"rate_limit:ip:{client_ip}"
            current = await redis_client.incr(key)

            if current == 1:
                await redis_client.expire(key, self.window_size)

            await redis_client.close()

            # Rate limit exceeded
            if current > self.requests_per_minute:
                response = {
                    "type": "http.response.start",
                    "status": 429,
                    "headers": [
                        [b"content-type", b"application/json"],
                        [b"retry-after", str(self.window_size).encode()],
                    ],
                }
                await send(response)

                body = {
                    "type": "http.response.body",
                    "body": b'{"detail":"Rate limit exceeded. Please try again later."}',
                }
                await send(body)
                return

        except Exception as e:
            logger.error(f"Error in IP rate limit middleware: {e}")
            # Fail open

        await self.app(scope, receive, send)


def get_rate_limiter():
    """Get the rate limiter instance"""
    return limiter


def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    """Custom handler for rate limit exceeded errors"""
    return {
        "error": "Rate limit exceeded",
        "detail": str(exc.detail),
        "retry_after": exc.detail.split("in ")[-1] if "in" in exc.detail else "60 seconds"
    }
