"""
Health check endpoints for monitoring service status
"""

import logging
from typing import Dict, Any
from datetime import datetime
from fastapi import APIRouter, status, HTTPException
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
import asyncio

from app.core.config import settings
from app.core.database import async_session, engine
from app.core.monitoring import get_system_metrics
from sqlalchemy import text

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/health", status_code=status.HTTP_200_OK, tags=["health"])
async def health_check() -> Dict[str, Any]:
    """
    Basic health check endpoint
    Returns 200 if service is running
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT
    }


@router.get("/health/ready", status_code=status.HTTP_200_OK, tags=["health"])
async def readiness_check() -> Dict[str, Any]:
    """
    Readiness check - verifies all dependencies are available
    Returns 200 if service is ready to handle requests
    Returns 503 if any critical dependency is unavailable
    """
    checks = {}
    all_healthy = True
    
    # Check PostgreSQL database
    try:
        async with async_session() as session:
            result = await session.execute(text("SELECT 1"))
            checks["postgresql"] = {
                "status": "healthy",
                "message": "Database connection successful"
            }
    except Exception as e:
        all_healthy = False
        checks["postgresql"] = {
            "status": "unhealthy",
            "message": f"Database connection failed: {str(e)}"
        }
        logger.error("PostgreSQL health check failed", exc_info=True)
    
    # Check Redis (if configured)
    # Add Redis health check here when implemented
    
    # Check MongoDB (if configured)
    # Add MongoDB health check here when implemented
    
    # Return appropriate status code
    if not all_healthy:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "checks": checks
            }
        )
    
    return {
        "status": "ready",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "checks": checks
    }


@router.get("/health/live", status_code=status.HTTP_200_OK, tags=["health"])
async def liveness_check() -> Dict[str, str]:
    """
    Liveness check - verifies the service is alive
    Returns 200 if the service is running (doesn't check dependencies)
    """
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@router.get("/metrics", tags=["monitoring"])
async def metrics():
    """
    Prometheus metrics endpoint
    Returns metrics in Prometheus format
    """
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@router.get("/health/detailed", status_code=status.HTTP_200_OK, tags=["health"])
async def detailed_health_check() -> Dict[str, Any]:
    """
    Detailed health check with system metrics
    Includes database status, system resources, and service info
    """
    checks = {}
    
    # Database check with connection pool info
    try:
        async with async_session() as session:
            # Check PostgreSQL
            result = await session.execute(text("SELECT version()"))
            pg_version = result.scalar()
            
            # Get connection pool stats
            pool = engine.pool
            checks["postgresql"] = {
                "status": "healthy",
                "version": pg_version,
                "pool": {
                    "size": pool.size(),
                    "checked_in": pool.checkedin(),
                    "checked_out": pool.checkedout(),
                    "overflow": pool.overflow()
                }
            }
    except Exception as e:
        checks["postgresql"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        logger.error("PostgreSQL detailed check failed", exc_info=True)
    
    # System metrics
    try:
        system_metrics = get_system_metrics()
        checks["system"] = {
            "status": "healthy",
            "metrics": system_metrics
        }
    except Exception as e:
        checks["system"] = {
            "status": "error",
            "error": str(e)
        }
    
    # Service information
    service_info = {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "debug_mode": settings.DEBUG
    }
    
    return {
        "status": "healthy" if all(
            c.get("status") == "healthy" for c in checks.values()
        ) else "degraded",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "service": service_info,
        "checks": checks
    }


@router.get("/health/startup", status_code=status.HTTP_200_OK, tags=["health"])
async def startup_check() -> Dict[str, Any]:
    """
    Startup check - used by orchestrators to verify service has started correctly
    Similar to readiness but may have different timeout/retry behavior
    """
    try:
        # Test critical dependencies
        async with async_session() as session:
            await session.execute(text("SELECT 1"))
        
        return {
            "status": "started",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "message": "Service has started successfully"
        }
    except Exception as e:
        logger.error("Startup check failed", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "starting",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "message": f"Service is still starting: {str(e)}"
            }
        )
