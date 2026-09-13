"""
Password reset service with secure token generation
"""

from datetime import datetime, timedelta
from typing import Optional
import secrets
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.core.config import settings
from app.models.user import User
from app.services.auth_service import AuthService

logger = logging.getLogger(__name__)


class PasswordResetService:
    """
    Handles password reset flow with secure tokens
    """

    TOKEN_LENGTH = 32
    TOKEN_EXPIRY_HOURS = 1  # Token valid for 1 hour

    def __init__(self, db: AsyncSession):
        self.db = db
        self.auth_service = AuthService(db)

    async def get_redis(self):
        """Get Redis connection"""
        return redis.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
        )

    async def create_reset_token(self, email: str) -> Optional[str]:
        """
        Create a password reset token for a user
        Returns the token if user exists, None otherwise
        """
        # Check if user exists
        user = await self.auth_service.get_user_by_email(email)
        if not user:
            # Don't reveal if email exists or not (security best practice)
            logger.info(f"Password reset requested for non-existent email: {email}")
            return None

        if not user.is_active:
            logger.warning(f"Password reset requested for inactive user: {email}")
            return None

        # Generate secure token
        token = secrets.token_urlsafe(self.TOKEN_LENGTH)

        try:
            # Store token in Redis with expiry
            r = await self.get_redis()
            key = f"password_reset:{token}"

            # Store user_id with token
            await r.setex(
                key,
                self.TOKEN_EXPIRY_HOURS * 3600,
                str(user.id)
            )

            await r.close()

            logger.info(f"Password reset token created for user {user.id}")
            return token

        except Exception as e:
            logger.error(f"Error creating reset token: {e}")
            return None

    async def verify_reset_token(self, token: str) -> Optional[int]:
        """
        Verify a reset token and return user_id if valid
        Returns None if token is invalid or expired
        """
        try:
            r = await self.get_redis()
            key = f"password_reset:{token}"

            user_id = await r.get(key)
            await r.close()

            if not user_id:
                logger.warning("Invalid or expired reset token used")
                return None

            return int(user_id)

        except Exception as e:
            logger.error(f"Error verifying reset token: {e}")
            return None

    async def reset_password(self, token: str, new_password: str) -> bool:
        """
        Reset user password using valid token
        Returns True if successful, False otherwise
        """
        # Verify token
        user_id = await self.verify_reset_token(token)
        if not user_id:
            return False

        try:
            # Get user
            result = await self.db.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()

            if not user:
                logger.error(f"User {user_id} not found during password reset")
                return False

            # Update password
            user.hashed_password = self.auth_service.get_password_hash(new_password)
            user.updated_at = datetime.utcnow()

            await self.db.commit()

            # Delete token (one-time use)
            r = await self.get_redis()
            await r.delete(f"password_reset:{token}")
            await r.close()

            logger.info(f"Password reset successful for user {user_id}")
            return True

        except Exception as e:
            logger.error(f"Error resetting password: {e}")
            await self.db.rollback()
            return False

    async def can_request_reset(self, email: str) -> tuple[bool, Optional[int]]:
        """
        Check if user can request a password reset
        Prevents abuse by rate limiting reset requests
        Returns (can_request, seconds_until_next_request)
        """
        try:
            r = await self.get_redis()
            key = f"password_reset_limit:{email}"

            # Check if there's an active cooldown
            ttl = await r.ttl(key)

            if ttl > 0:
                await r.close()
                return False, ttl

            # Set cooldown (5 minutes between requests)
            await r.setex(key, 300, "1")
            await r.close()

            return True, None

        except Exception as e:
            logger.error(f"Error checking reset rate limit: {e}")
            # Fail open - allow request
            return True, None


async def send_password_reset_email(email: str, token: str):
    """
    Send password reset email to user
    TODO: Integrate with email service (SendGrid, AWS SES, etc.)
    """
    # For now, just log the reset link
    reset_link = f"{settings.FRONTEND_URL}/reset-password?token={token}"

    logger.info(
        f"Password reset email for {email}:\n"
        f"Reset link: {reset_link}\n"
        f"Token expires in 1 hour"
    )

    # TODO: Implement actual email sending
    # Example with SendGrid:
    # from sendgrid import SendGridAPIClient
    # from sendgrid.helpers.mail import Mail
    #
    # message = Mail(
    #     from_email='noreply@yourdomain.com',
    #     to_emails=email,
    #     subject='Password Reset Request',
    #     html_content=f'<p>Click <a href="{reset_link}">here</a> to reset your password.</p>'
    # )
    # sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
    # sg.send(message)

    return True
