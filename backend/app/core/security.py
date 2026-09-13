"""
Enhanced security features: account lockout, HTTPS redirect, request size limits
"""

from fastapi import Request, HTTPException, status
from fastapi.responses import RedirectResponse
from starlette.middleware.base import BaseHTTPMiddleware
import redis.asyncio as redis
from datetime import datetime, timedelta
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class AccountLockout:
    """
    Handles account lockout after failed login attempts
    """

    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_DURATION_MINUTES = 15

    def __init__(self):
        self.redis_client = None

    async def get_redis(self):
        """Get Redis connection"""
        if not self.redis_client:
            self.redis_client = redis.from_url(
                f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
            )
        return self.redis_client

    async def record_failed_attempt(self, identifier: str) -> int:
        """
        Record a failed login attempt
        Returns the current count of failed attempts
        """
        try:
            r = await self.get_redis()
            key = f"login_attempts:{identifier}"

            # Increment counter
            attempts = await r.incr(key)

            # Set expiration on first attempt
            if attempts == 1:
                await r.expire(key, self.LOCKOUT_DURATION_MINUTES * 60)

            # If max attempts reached, set lockout
            if attempts >= self.MAX_FAILED_ATTEMPTS:
                lockout_key = f"account_locked:{identifier}"
                await r.setex(
                    lockout_key,
                    self.LOCKOUT_DURATION_MINUTES * 60,
                    "locked"
                )
                logger.warning(
                    f"Account locked for {identifier} due to {attempts} failed attempts"
                )

            return attempts

        except Exception as e:
            logger.error(f"Error recording failed attempt: {e}")
            return 0

    async def clear_failed_attempts(self, identifier: str):
        """Clear failed login attempts after successful login"""
        try:
            r = await self.get_redis()
            key = f"login_attempts:{identifier}"
            await r.delete(key)
        except Exception as e:
            logger.error(f"Error clearing failed attempts: {e}")

    async def is_locked(self, identifier: str) -> tuple[bool, Optional[int]]:
        """
        Check if account is locked
        Returns (is_locked, seconds_until_unlock)
        """
        try:
            r = await self.get_redis()
            lockout_key = f"account_locked:{identifier}"

            ttl = await r.ttl(lockout_key)

            if ttl > 0:
                return True, ttl

            return False, None

        except Exception as e:
            logger.error(f"Error checking lockout status: {e}")
            return False, None

    async def get_failed_attempts(self, identifier: str) -> int:
        """Get current failed attempt count"""
        try:
            r = await self.get_redis()
            key = f"login_attempts:{identifier}"
            attempts = await r.get(key)
            return int(attempts) if attempts else 0
        except Exception as e:
            logger.error(f"Error getting failed attempts: {e}")
            return 0


class HTTPSRedirectMiddleware(BaseHTTPMiddleware):
    """
    Middleware to redirect HTTP to HTTPS in production
    """

    async def dispatch(self, request: Request, call_next):
        # Only redirect in production
        if settings.ENVIRONMENT == "production":
            # Check if request is HTTP
            if request.url.scheme == "http":
                # Redirect to HTTPS
                url = request.url.replace(scheme="https")
                return RedirectResponse(url=str(url), status_code=301)

        response = await call_next(request)
        return response


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware to limit request body size
    """

    def __init__(self, app, max_size: int = 10 * 1024 * 1024):  # 10MB default
        super().__init__(app)
        self.max_size = max_size

    async def dispatch(self, request: Request, call_next):
        # Check Content-Length header
        content_length = request.headers.get("content-length")

        if content_length:
            content_length = int(content_length)

            # Special handling for audio uploads (allow up to 50MB)
            if "/speech" in request.url.path or "/audio" in request.url.path:
                max_allowed = 50 * 1024 * 1024  # 50MB
            else:
                max_allowed = self.max_size

            if content_length > max_allowed:
                logger.warning(
                    f"Request size {content_length} exceeds limit {max_allowed} for {request.url.path}"
                )
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"Request body too large. Maximum size is {max_allowed / (1024*1024):.1f}MB"
                )

        response = await call_next(request)
        return response


class SecurityHeaders:
    """
    Security headers to add to all responses
    """

    @staticmethod
    def get_headers() -> dict:
        """Get security headers"""
        return {
            # Prevent clickjacking
            "X-Frame-Options": "DENY",
            # Prevent MIME sniffing
            "X-Content-Type-Options": "nosniff",
            # XSS protection
            "X-XSS-Protection": "1; mode=block",
            # Referrer policy
            "Referrer-Policy": "strict-origin-when-cross-origin",
            # Content Security Policy
            "Content-Security-Policy": "default-src 'self'",
            # HSTS (only in production)
            **({"Strict-Transport-Security": "max-age=31536000; includeSubDomains"}
               if settings.ENVIRONMENT == "production" else {}),
        }


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add security headers to all responses
    """

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Add security headers
        for header, value in SecurityHeaders.get_headers().items():
            response.headers[header] = value

        return response


# Singleton instance
account_lockout = AccountLockout()
