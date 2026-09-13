"""
Admin authentication and authorization middleware
"""

from functools import wraps
from typing import Optional
from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User


def require_admin(func):
    """
    Decorator to require admin privileges for endpoint access
    Usage:
        @router.get("/admin/users")
        @require_admin
        async def get_users(current_user: User = Depends(get_current_user)):
            ...
    """
    @wraps(func)
    async def wrapper(*args, **kwargs):
        # Extract current_user from kwargs (injected by Depends)
        current_user = kwargs.get('current_user')

        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated"
            )

        if not is_admin(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin privileges required"
            )

        return await func(*args, **kwargs)

    return wrapper


def is_admin(user: User) -> bool:
    """
    Check if user has admin role
    """
    # Check if user has admin role
    # Assuming User model has a 'role' field or 'is_admin' boolean
    return getattr(user, 'is_admin', False) or getattr(user, 'role', '') == 'admin'


def is_moderator(user: User) -> bool:
    """
    Check if user has moderator or admin role
    """
    role = getattr(user, 'role', '')
    return role in ['admin', 'moderator'] or getattr(user, 'is_admin', False)


async def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current user and verify admin status
    Usage:
        @router.get("/admin/users")
        async def get_users(admin: User = Depends(get_current_admin_user)):
            ...
    """
    if not is_admin(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user


async def get_current_moderator_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current user and verify moderator/admin status
    """
    if not is_moderator(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Moderator privileges required"
        )
    return current_user


class AdminPermissions:
    """
    Admin permission constants and helpers
    """
    # Permission levels
    READ_ONLY = "read_only"
    MODERATOR = "moderator"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

    # Specific permissions
    VIEW_USERS = "view_users"
    MANAGE_USERS = "manage_users"
    VIEW_ANALYTICS = "view_analytics"
    MANAGE_CONTENT = "manage_content"
    MANAGE_FEATURE_FLAGS = "manage_feature_flags"
    VIEW_LOGS = "view_logs"
    MANAGE_SYSTEM = "manage_system"

    @staticmethod
    def has_permission(user: User, permission: str) -> bool:
        """
        Check if user has specific permission
        """
        if is_admin(user):
            return True

        # Get user permissions (from database or cache)
        user_permissions = getattr(user, 'permissions', [])
        return permission in user_permissions

    @staticmethod
    def require_permission(permission: str):
        """
        Decorator to require specific permission
        """
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                current_user = kwargs.get('current_user')

                if not current_user:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Not authenticated"
                    )

                if not AdminPermissions.has_permission(current_user, permission):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Permission '{permission}' required"
                    )

                return await func(*args, **kwargs)

            return wrapper
        return decorator
