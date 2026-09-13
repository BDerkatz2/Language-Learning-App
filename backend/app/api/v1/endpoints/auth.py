from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.auth import Token, UserCreate, UserResponse, RefreshTokenRequest
from app.services.auth_service import AuthService
from app.core.docs import auth_examples, responses_422_validation_error, responses_500_server_error
from app.core.rate_limit import limiter, RateLimitConfig
from app.core.security import account_lockout
from app.services.audit_log_service import AuditLogService, AuditActions

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "User successfully created",
            "content": {
                "application/json": {
                    "example": auth_examples["register_response"]
                }
            }
        },
        400: {
            "description": "Invalid input or email already exists",
            "content": {
                "application/json": {
                    "examples": {
                        "email_exists": {
                            "value": {"detail": "Email already registered"}
                        },
                        "weak_password": {
                            "value": {"detail": "Password must be at least 8 characters with uppercase, lowercase, and numbers"}
                        }
                    }
                }
            }
        },
        422: responses_422_validation_error,
        500: responses_500_server_error
    },
    summary="Register new user",
    description="""
    Create a new user account with email and password.

    **Requirements:**
    - Valid email address
    - Password: minimum 8 characters, must contain uppercase, lowercase, and numbers
    - Full name (optional but recommended)
    - Native language code (ISO 639-1)
    - Target languages array (optional)

    **Returns:**
    - User object with ID and profile information
    - Access token for immediate login
    """
)
@limiter.limit(RateLimitConfig.AUTH_STRICT)
async def register(
    request: Request,
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register a new user account"""
    audit = AuditLogService(db)

    try:
        auth_service = AuthService(db)
        user = await auth_service.create_user(user_data)

        # Log successful registration
        await audit.log_auth_event(
            action=AuditActions.REGISTER,
            user_id=user.id,
            email=user_data.email,
            request=request,
            success=True
        )

        return user
    except ValueError as e:
        # Log failed registration
        await audit.log_auth_event(
            action=AuditActions.REGISTER,
            user_id=None,
            email=user_data.email,
            request=request,
            success=False,
            details={"error": str(e)}
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/login",
    response_model=Token,
    responses={
        200: {
            "description": "Successfully authenticated",
            "content": {
                "application/json": {
                    "example": auth_examples["login_response"]
                }
            }
        },
        401: {
            "description": "Authentication failed",
            "content": {
                "application/json": {
                    "examples": {
                        "invalid_credentials": {
                            "value": {"detail": "Incorrect email or password"}
                        },
                        "inactive_account": {
                            "value": {"detail": "Account is inactive or suspended"}
                        }
                    }
                }
            }
        },
        422: responses_422_validation_error,
        500: responses_500_server_error
    },
    summary="Login user",
    description="""
    Authenticate user with email and password.

    **Form Data:**
    - username: User's email address
    - password: User's password

    **Returns:**
    - access_token: JWT token for API authentication (expires in 30 minutes)
    - refresh_token: Token to obtain new access tokens (expires in 7 days)
    - token_type: Always 'bearer'
    - expires_in: Seconds until access token expires

    **Usage:**
    Include access token in requests: `Authorization: Bearer <access_token>`
    """
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """Authenticate user and return access tokens"""
    auth_service = AuthService(db)
    token = await auth_service.authenticate_user(
        email=form_data.username,
        password=form_data.password
    )
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return token


@router.post(
    "/refresh",
    response_model=Token,
    responses={
        200: {
            "description": "New access token generated",
            "content": {
                "application/json": {
                    "example": auth_examples["login_response"]
                }
            }
        },
        401: {
            "description": "Invalid or expired refresh token",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid refresh token"}
                }
            }
        },
        500: responses_500_server_error
    },
    summary="Refresh access token",
    description="""
    Obtain a new access token using a refresh token.

    **When to use:**
    - When access token expires (after 30 minutes)
    - Before making important requests near expiration

    **Body:**
    - refresh_token: The refresh token obtained during login

    **Returns:**
    - New access_token with fresh 30-minute expiration
    - New refresh_token with a fresh expiry
    """
)
async def refresh_token(
    payload: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """Generate new access token from refresh token"""
    auth_service = AuthService(db)
    new_token = await auth_service.refresh_access_token(payload.refresh_token)
    if not new_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return new_token


@router.post("/logout")
async def logout():
    """Logout user"""
    # Token invalidation handled on client side
    return {"message": "Successfully logged out"}
