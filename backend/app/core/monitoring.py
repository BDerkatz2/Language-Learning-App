"""
Monitoring middleware and utilities
Tracks request metrics, performance, and errors
"""

import time
import uuid
import logging
from typing import Callable
from fastapi import Request, Response
from fastapi.routing import APIRoute
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from prometheus_client import Counter, Histogram, Gauge
import psutil

from app.core.config import settings

logger = logging.getLogger(__name__)
access_logger = logging.getLogger("api.access")


# Prometheus metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)

REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"]
)

REQUEST_SIZE = Histogram(
    "http_request_size_bytes",
    "HTTP request size in bytes",
    ["method", "endpoint"]
)

RESPONSE_SIZE = Histogram(
    "http_response_size_bytes",
    "HTTP response size in bytes",
    ["method", "endpoint"]
)

ACTIVE_REQUESTS = Gauge(
    "http_requests_active",
    "Number of active HTTP requests"
)

# Error tracking
ERROR_COUNT = Counter(
    "http_errors_total",
    "Total HTTP errors",
    ["method", "endpoint", "error_type"]
)

# Database metrics
DB_QUERY_DURATION = Histogram(
    "db_query_duration_seconds",
    "Database query duration in seconds",
    ["operation", "table"]
)

DB_CONNECTION_POOL = Gauge(
    "db_connection_pool_size",
    "Database connection pool size",
    ["status"]  # active, idle
)

# AI Service metrics
AI_REQUEST_DURATION = Histogram(
    "ai_request_duration_seconds",
    "AI service request duration in seconds",
    ["service", "operation"]
)

AI_TOKEN_USAGE = Counter(
    "ai_tokens_total",
    "Total AI tokens used",
    ["service", "type"]  # input, output
)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for logging all HTTP requests with detailed metrics
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Track active requests
        ACTIVE_REQUESTS.inc()
        
        # Record request start time
        start_time = time.time()
        
        # Get request details
        method = request.method
        path = request.url.path
        client_host = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        # Log incoming request
        logger.info(
            f"Incoming request: {method} {path}",
            extra={
                "request_id": request_id,
                "method": method,
                "endpoint": path,
                "client_ip": client_host,
                "user_agent": user_agent
            }
        )
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Update metrics
            REQUEST_COUNT.labels(
                method=method,
                endpoint=path,
                status=response.status_code
            ).inc()
            
            REQUEST_DURATION.labels(
                method=method,
                endpoint=path
            ).observe(duration_ms / 1000)
            
            # Log completed request
            access_logger.info(
                f"Request completed: {method} {path}",
                extra={
                    "request_id": request_id,
                    "method": method,
                    "endpoint": path,
                    "status_code": response.status_code,
                    "duration_ms": round(duration_ms, 2),
                    "client_ip": client_host
                }
            )
            
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            
            return response
            
        except Exception as e:
            # Calculate duration even on error
            duration_ms = (time.time() - start_time) * 1000
            
            # Track error
            ERROR_COUNT.labels(
                method=method,
                endpoint=path,
                error_type=type(e).__name__
            ).inc()
            
            # Log error
            logger.error(
                f"Request failed: {method} {path}",
                extra={
                    "request_id": request_id,
                    "method": method,
                    "endpoint": path,
                    "duration_ms": round(duration_ms, 2),
                    "error_type": type(e).__name__,
                    "error_message": str(e)
                },
                exc_info=True
            )
            
            raise
        
        finally:
            # Always decrement active requests
            ACTIVE_REQUESTS.dec()


class TimedRoute(APIRoute):
    """
    Custom route class that automatically times endpoint execution
    """
    
    def get_route_handler(self) -> Callable:
        original_route_handler = super().get_route_handler()
        
        async def custom_route_handler(request: Request) -> Response:
            start_time = time.time()
            
            try:
                response = await original_route_handler(request)
                return response
            finally:
                # Log endpoint-specific timing
                duration_ms = (time.time() - start_time) * 1000
                logger.debug(
                    f"Endpoint execution time: {self.path}",
                    extra={
                        "endpoint": self.path,
                        "method": request.method,
                        "duration_ms": round(duration_ms, 2)
                    }
                )
        
        return custom_route_handler


# System metrics collection
def get_system_metrics() -> dict:
    """
    Collect system-level metrics (CPU, memory, disk)
    """
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "cpu": {
            "percent": cpu_percent,
            "count": psutil.cpu_count()
        },
        "memory": {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "used_percent": memory.percent
        },
        "disk": {
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "used_gb": round(disk.used / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2),
            "used_percent": disk.percent
        }
    }


# Performance tracking decorator
def track_performance(operation: str, service: str = "api"):
    """
    Decorator to track performance of functions
    
    Usage:
        @track_performance("user_registration", service="auth")
        async def register_user(user_data):
            ...
    """
    def decorator(func: Callable) -> Callable:
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                duration_s = time.time() - start_time
                
                logger.info(
                    f"{service}.{operation} completed",
                    extra={
                        "operation": operation,
                        "service": service,
                        "duration_ms": round(duration_s * 1000, 2),
                        "success": True
                    }
                )
                
                return result
            except Exception as e:
                duration_s = time.time() - start_time
                
                logger.error(
                    f"{service}.{operation} failed",
                    extra={
                        "operation": operation,
                        "service": service,
                        "duration_ms": round(duration_s * 1000, 2),
                        "success": False,
                        "error_type": type(e).__name__,
                        "error_message": str(e)
                    },
                    exc_info=True
                )
                
                raise
        
        return wrapper
    return decorator
