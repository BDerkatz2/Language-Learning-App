"""
Password reset endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.rate_limit import limiter, RateLimitConfig
from app.services.password_reset_service import (
    PasswordResetService,
    send_password_reset_email
)
from app.services.audit_log_service import AuditLogService, AuditActions

router = APIRouter()


class PasswordResetRequest(BaseModel):
    """Request password reset"""
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Confirm password reset with token"""
    token: str = Field(..., min_length=32)
    new_password: str = Field(..., min_length=8)


class PasswordResetResponse(BaseModel):
    """Password reset response"""
    message: str
    success: bool


@router.post(
    "/password-reset/request",
    response_model=PasswordResetResponse,
    status_code=status.HTTP_200_OK
)
@limiter.limit(RateLimitConfig.AUTH_STRICT)
async def request_password_reset(
    request: Request,
    data: PasswordResetRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Request a password reset email

    Rate limited to 5 requests per minute to prevent abuse.
    Always returns success to avoid email enumeration attacks.
    """
    service = PasswordResetService(db)
    audit = AuditLogService(db)

    # Check rate limit
    can_request, seconds_until_next = await service.can_request_reset(data.email)
    if not can_request:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many reset requests. Please try again in {seconds_until_next} seconds."
        )

    # Create reset token
    token = await service.create_reset_token(data.email)

    # Log audit event
    await audit.log_auth_event(
        action=AuditActions.PASSWORD_RESET_REQUEST,
        user_id=None,
        email=data.email,
        request=request,
        success=token is not None
    )

    # Send email if token was created
    if token:
        await send_password_reset_email(data.email, token)

    # Always return success (security best practice)
    return PasswordResetResponse(
        message="If the email exists, a password reset link has been sent.",
        success=True
    )


@router.post(
    "/password-reset/confirm",
    response_model=PasswordResetResponse,
    status_code=status.HTTP_200_OK
)
@limiter.limit(RateLimitConfig.AUTH_MODERATE)
async def confirm_password_reset(
    request: Request,
    data: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db)
):
    """
    Reset password using valid token

    Token is single-use and expires after 1 hour.
    """
    service = PasswordResetService(db)
    audit = AuditLogService(db)

    # Reset password
    success = await service.reset_password(data.token, data.new_password)

    if not success:
        # Log failed attempt
        await audit.log(
            action=AuditActions.PASSWORD_RESET,
            resource_type="authentication",
            request=request,
            status="failure",
            error_message="Invalid or expired token"
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )

    # Log successful reset
    await audit.log(
        action=AuditActions.PASSWORD_RESET,
        resource_type="authentication",
        request=request,
        status="success"
    )

    return PasswordResetResponse(
        message="Password has been reset successfully. You can now login with your new password.",
        success=True
    )
