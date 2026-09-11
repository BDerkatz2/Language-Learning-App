"""
Comprehensive audit logging service
"""

from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc
from fastapi import Request
import logging
import json

from app.models.user import User

logger = logging.getLogger(__name__)


class AuditLogEntry:
    """
    Represents an audit log entry
    """

    def __init__(
        self,
        user_id: Optional[int],
        action: str,
        resource_type: str,
        resource_id: Optional[str],
        details: Optional[Dict[str, Any]],
        ip_address: Optional[str],
        user_agent: Optional[str],
        status: str = "success",
        error_message: Optional[str] = None
    ):
        self.timestamp = datetime.utcnow()
        self.user_id = user_id
        self.action = action
        self.resource_type = resource_type
        self.resource_id = resource_id
        self.details = details or {}
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.status = status
        self.error_message = error_message

    def to_dict(self) -> dict:
        """Convert to dictionary for storage"""
        return {
            "timestamp": self.timestamp.isoformat(),
            "user_id": self.user_id,
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "details": self.details,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "status": self.status,
            "error_message": self.error_message
        }


class AuditActions:
    """Audit action constants"""

    # Authentication
    LOGIN = "auth.login"
    LOGOUT = "auth.logout"
    REGISTER = "auth.register"
    PASSWORD_RESET_REQUEST = "auth.password_reset_request"
    PASSWORD_RESET = "auth.password_reset"
    PASSWORD_CHANGE = "auth.password_change"
    TOKEN_REFRESH = "auth.token_refresh"

    # User management
    USER_CREATE = "user.create"
    USER_UPDATE = "user.update"
    USER_DELETE = "user.delete"
    USER_ACTIVATE = "user.activate"
    USER_DEACTIVATE = "user.deactivate"

    # Admin actions
    ADMIN_USER_VIEW = "admin.user.view"
    ADMIN_USER_UPDATE = "admin.user.update"
    ADMIN_USER_DELETE = "admin.user.delete"
    ADMIN_CONTENT_UPDATE = "admin.content.update"
    ADMIN_FLAG_CREATE = "admin.flag.create"
    ADMIN_FLAG_UPDATE = "admin.flag.update"
    ADMIN_FLAG_DELETE = "admin.flag.delete"

    # Content actions
    LESSON_VIEW = "content.lesson.view"
    LESSON_COMPLETE = "content.lesson.complete"
    CHALLENGE_START = "content.challenge.start"
    CHALLENGE_COMPLETE = "content.challenge.complete"

    # Audio/Speech actions
    AUDIO_UPLOAD = "audio.upload"
    SPEECH_ANALYZE = "speech.analyze"
    TONE_DETECT = "tone.detect"

    # System actions
    SYSTEM_ERROR = "system.error"
    RATE_LIMIT_EXCEEDED = "system.rate_limit_exceeded"
    SECURITY_ALERT = "system.security_alert"


class AuditLogService:
    """
    Service for comprehensive audit logging
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def extract_request_info(self, request: Request) -> tuple[str, str]:
        """Extract IP address and user agent from request"""
        # Get IP address
        ip_address = request.client.host if request.client else "unknown"

        # Check for forwarded IP (behind proxy/load balancer)
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            ip_address = forwarded.split(",")[0].strip()

        # Get user agent
        user_agent = request.headers.get("user-agent", "unknown")

        return ip_address, user_agent

    async def log(
        self,
        action: str,
        resource_type: str,
        user_id: Optional[int] = None,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        request: Optional[Request] = None,
        status: str = "success",
        error_message: Optional[str] = None
    ):
        """
        Log an audit event
        """
        try:
            # Extract request info if provided
            ip_address = "system"
            user_agent = "system"

            if request:
                ip_address, user_agent = self.extract_request_info(request)

            # Create log entry
            entry = AuditLogEntry(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=details,
                ip_address=ip_address,
                user_agent=user_agent,
                status=status,
                error_message=error_message
            )

            # Store in database (assuming activity_logs table exists)
            # For now, log to file/console
            log_data = entry.to_dict()

            if status == "success":
                logger.info(f"AUDIT: {json.dumps(log_data)}")
            else:
                logger.warning(f"AUDIT_FAILURE: {json.dumps(log_data)}")

            # TODO: Store in database
            # await self.db.execute(
            #     insert(ActivityLog).values(**log_data)
            # )
            # await self.db.commit()

        except Exception as e:
            logger.error(f"Error creating audit log: {e}")

    async def log_auth_event(
        self,
        action: str,
        user_id: Optional[int],
        email: str,
        request: Request,
        success: bool,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log authentication event"""
        await self.log(
            action=action,
            resource_type="authentication",
            user_id=user_id,
            resource_id=email,
            details={
                **(details or {}),
                "email": email
            },
            request=request,
            status="success" if success else "failure"
        )

    async def log_admin_action(
        self,
        action: str,
        admin_user_id: int,
        resource_type: str,
        resource_id: str,
        request: Request,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log admin panel action"""
        await self.log(
            action=action,
            resource_type=resource_type,
            user_id=admin_user_id,
            resource_id=resource_id,
            details={
                **(details or {}),
                "admin_action": True
            },
            request=request
        )

    async def log_security_event(
        self,
        action: str,
        severity: str,
        request: Request,
        user_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log security-related event"""
        await self.log(
            action=action,
            resource_type="security",
            user_id=user_id,
            details={
                **(details or {}),
                "severity": severity
            },
            request=request,
            status="alert"
        )


def get_audit_service(db: AsyncSession) -> AuditLogService:
    """Get audit service instance"""
    return AuditLogService(db)
