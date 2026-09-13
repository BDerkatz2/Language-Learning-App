from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
import os
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.core.logging_config import setup_logging
from app.core.monitoring import RequestLoggingMiddleware
from app.core.docs import tags_metadata, openapi_custom
from app.core.rate_limit import limiter, _rate_limit_exceeded_handler
from app.core.security import (
    HTTPSRedirectMiddleware,
    RequestSizeLimitMiddleware,
    SecurityHeadersMiddleware
)
from app.api.v1.router import api_router
from app.api.health import router as health_router
from app.core.database import init_databases, close_databases
# Import models to register them with SQLAlchemy
from app.models import user  # noqa: F401
from app.models import audio_library  # noqa: F401

# Setup structured logging
setup_logging()
logger = logging.getLogger(__name__)

# Initialize Sentry for error tracking (if configured)
if settings.SENTRY_DSN:
    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.ENVIRONMENT,
        release=f"{settings.PROJECT_NAME}@{settings.VERSION}",
        integrations=[
            FastApiIntegration(),
            SqlalchemyIntegration(),
        ],
        traces_sample_rate=0.1 if settings.ENVIRONMENT == "production" else 1.0,
        profiles_sample_rate=0.1 if settings.ENVIRONMENT == "production" else 1.0,
    )
    logger.info("Sentry error tracking initialized")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    logger.info(
        "Starting up application",
        extra={
            "environment": settings.ENVIRONMENT,
            "version": settings.VERSION,
            "debug": settings.DEBUG
        }
    )

    # Create audio storage directory if it doesn't exist
    os.makedirs(settings.AUDIO_STORAGE_PATH, exist_ok=True)
    logger.info(f"Audio storage directory: {settings.AUDIO_STORAGE_PATH}")

    await init_databases()
    logger.info("Application startup complete")
    yield
    # Shutdown
    logger.info("Shutting down application")
    await close_databases()
    logger.info("Application shutdown complete")


app = FastAPI(
    title=openapi_custom["info"]["title"],
    version=openapi_custom["info"]["version"],
    description=openapi_custom["info"]["description"],
    contact=openapi_custom["info"]["contact"],
    license_info=openapi_custom["info"]["license"],
    openapi_tags=tags_metadata,
    servers=openapi_custom["servers"],
    lifespan=lifespan,
    debug=settings.DEBUG,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Configure rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add security middlewares (order matters!)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestSizeLimitMiddleware, max_size=10 * 1024 * 1024)  # 10MB
app.add_middleware(HTTPSRedirectMiddleware)

# Add monitoring middleware
app.add_middleware(RequestLoggingMiddleware)

# Add compression middleware for responses > 500 bytes
from fastapi.middleware.gzip import GZipMiddleware
app.add_middleware(GZipMiddleware, minimum_size=500)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, tags=["health"])
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

# Mount static files for audio (check if directory exists first)
if os.path.exists(settings.AUDIO_STORAGE_PATH):
    app.mount("/audio", StaticFiles(directory=settings.AUDIO_STORAGE_PATH), name="audio")
else:
    logger.warning(f"Audio storage directory does not exist: {settings.AUDIO_STORAGE_PATH}")

# Mount static files for admin panel
static_path = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_path):
    app.mount("/admin-static", StaticFiles(directory=static_path), name="admin-static")
else:
    logger.warning(f"Static directory does not exist: {static_path}")


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Language Learning API",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
