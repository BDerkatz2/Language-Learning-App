# Monitoring & Logging Guide

## Overview

This guide covers the comprehensive monitoring and logging system implemented for the Language Learning API. The system provides:

- **Structured Logging**: JSON-formatted logs with contextual information
- **Metrics Collection**: Prometheus-compatible metrics for performance monitoring
- **Error Tracking**: Sentry integration for error reporting and alerting
- **Health Checks**: Multiple health check endpoints for orchestration
- **Performance Monitoring**: Request timing, database queries, and AI service calls

---

## Table of Contents

1. [Logging System](#logging-system)
2. [Metrics & Monitoring](#metrics--monitoring)
3. [Health Checks](#health-checks)
4. [Error Tracking](#error-tracking)
5. [Performance Monitoring](#performance-monitoring)
6. [Configuration](#configuration)
7. [Best Practices](#best-practices)
8. [Troubleshooting](#troubleshooting)

---

## Logging System

### Architecture

The logging system uses structured logging with JSON formatting for production and colored console output for development.

**Key Features:**
- JSON-formatted logs for easy parsing by log aggregation tools (ELK, Splunk, CloudWatch)
- Automatic log rotation (10MB per file, 5 backups for app logs, 10 for errors)
- Separate log files for different purposes (app.log, error.log, access.log)
- Correlation IDs for tracking requests across services
- Contextual information (user_id, request_id, endpoint, etc.)

### Log Files

```
backend/logs/
├── app.log          # General application logs (10MB, 5 backups)
├── error.log        # Errors and critical issues (10MB, 10 backups)
└── access.log       # HTTP request/response logs (50MB, 10 backups)
```

### Log Levels

- **DEBUG**: Detailed information for diagnosing problems
- **INFO**: General informational messages
- **WARNING**: Warning messages for potentially harmful situations
- **ERROR**: Error messages for serious problems
- **CRITICAL**: Critical messages for very serious errors

### Configuration

Set the log level via environment variable:

```bash
# .env
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
ENVIRONMENT=production  # development, staging, production
```

### Log Format

#### Production (JSON)

```json
{
  "timestamp": "2024-01-15T10:30:45.123456Z",
  "level": "INFO",
  "logger": "app.api.endpoints.speech",
  "message": "Speech recognition completed",
  "module": "speech",
  "function": "recognize_speech",
  "line": 45,
  "request_id": "abc123-def456-ghi789",
  "user_id": "user_12345",
  "endpoint": "/api/v1/speech/recognize",
  "method": "POST",
  "duration_ms": 1234.56,
  "status_code": 200
}
```

#### Development (Colored Console)

```
2024-01-15 10:30:45 - app.api.endpoints.speech - INFO - Speech recognition completed
```

### Using the Logger

#### Basic Logging

```python
import logging

logger = logging.getLogger(__name__)

# Simple logging
logger.info("User logged in")
logger.error("Failed to connect to database")
logger.debug("Processing speech audio", extra={"audio_length_ms": 5000})
```

#### Logging with Context

```python
from app.core.logging_config import LogContext

# Add context that will be included in all logs within the block
with LogContext(user_id="user_123", request_id="req_abc"):
    logger.info("Processing user request")
    # ... your code ...
    logger.info("Request completed")
```

Both log entries will automatically include `user_id` and `request_id`.

#### Logging Exceptions

```python
try:
    result = await process_audio(file)
except Exception as e:
    logger.error(
        "Audio processing failed",
        extra={
            "file_size": len(file),
            "error_type": type(e).__name__
        },
        exc_info=True  # Includes full stack trace
    )
```

### Access Logging

All HTTP requests are automatically logged to `access.log`:

```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "level": "INFO",
  "logger": "api.access",
  "message": "Request completed: POST /api/v1/speech/recognize",
  "request_id": "req_abc123",
  "method": "POST",
  "endpoint": "/api/v1/speech/recognize",
  "status_code": 200,
  "duration_ms": 1234.56,
  "client_ip": "192.168.1.100"
}
```

---

## Metrics & Monitoring

### Prometheus Metrics

The application exposes Prometheus-compatible metrics at `/metrics`.

#### Available Metrics

**HTTP Metrics:**

- `http_requests_total` - Counter of total HTTP requests by method, endpoint, and status
- `http_request_duration_seconds` - Histogram of request duration by method and endpoint
- `http_request_size_bytes` - Histogram of request size by method and endpoint
- `http_response_size_bytes` - Histogram of response size by method and endpoint
- `http_requests_active` - Gauge of currently active requests
- `http_errors_total` - Counter of HTTP errors by method, endpoint, and error type

**Database Metrics:**

- `db_query_duration_seconds` - Histogram of database query duration by operation and table
- `db_connection_pool_size` - Gauge of database connection pool size (active, idle)

**AI Service Metrics:**

- `ai_request_duration_seconds` - Histogram of AI service request duration by service and operation
- `ai_tokens_total` - Counter of AI tokens used by service and type (input, output)

### Accessing Metrics

```bash
# Get metrics in Prometheus format
curl http://localhost:8000/metrics
```

Example output:

```
# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total{endpoint="/api/v1/speech/recognize",method="POST",status="200"} 1234.0

# HELP http_request_duration_seconds HTTP request duration in seconds
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{endpoint="/api/v1/speech/recognize",method="POST",le="0.1"} 100.0
http_request_duration_seconds_bucket{endpoint="/api/v1/speech/recognize",method="POST",le="0.5"} 450.0
```

### Setting Up Prometheus

1. **Install Prometheus:**

```bash
# Using Docker
docker run -d -p 9090:9090 --name prometheus prom/prometheus
```

2. **Configure Prometheus** (`prometheus.yml`):

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'language-learning-api'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
```

3. **Access Prometheus UI:**

```
http://localhost:9090
```

### Grafana Dashboards

1. **Install Grafana:**

```bash
docker run -d -p 3000:3000 --name grafana grafana/grafana
```

2. **Add Prometheus Data Source:**
   - Navigate to Configuration → Data Sources
   - Add Prometheus: `http://localhost:9090`

3. **Import Dashboard:**
   - Create dashboard with panels for:
     - Request rate (requests/sec)
     - Request duration (p50, p95, p99)
     - Error rate
     - Active requests
     - Database query performance

---

## Health Checks

Multiple health check endpoints for different orchestration needs.

### Endpoints

#### 1. Basic Health Check

```bash
GET /health
```

**Purpose:** Simple alive check  
**Response Time:** <10ms  
**Use Case:** Quick uptime check

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:45.123Z",
  "service": "Language Learning API",
  "version": "1.0.0",
  "environment": "production"
}
```

#### 2. Readiness Check

```bash
GET /health/ready
```

**Purpose:** Verify service can handle requests  
**Checks:** Database connectivity, critical dependencies  
**Use Case:** Kubernetes readiness probe

**Response (Healthy):**

```json
{
  "status": "ready",
  "timestamp": "2024-01-15T10:30:45.123Z",
  "checks": {
    "postgresql": {
      "status": "healthy",
      "message": "Database connection successful"
    }
  }
}
```

**Response (Unhealthy) - HTTP 503:**

```json
{
  "status": "unhealthy",
  "timestamp": "2024-01-15T10:30:45.123Z",
  "checks": {
    "postgresql": {
      "status": "unhealthy",
      "message": "Database connection failed: connection timeout"
    }
  }
}
```

#### 3. Liveness Check

```bash
GET /health/live
```

**Purpose:** Verify process is running  
**Checks:** None (just returns 200)  
**Use Case:** Kubernetes liveness probe

**Response:**

```json
{
  "status": "alive",
  "timestamp": "2024-01-15T10:30:45.123Z"
}
```

#### 4. Detailed Health Check

```bash
GET /health/detailed
```

**Purpose:** Comprehensive health status with system metrics  
**Checks:** Database, connection pools, system resources  
**Use Case:** Admin dashboard, detailed monitoring

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:45.123Z",
  "service": {
    "name": "Language Learning API",
    "version": "1.0.0",
    "environment": "production",
    "debug_mode": false
  },
  "checks": {
    "postgresql": {
      "status": "healthy",
      "version": "PostgreSQL 16.1",
      "pool": {
        "size": 10,
        "checked_in": 8,
        "checked_out": 2,
        "overflow": 0
      }
    },
    "system": {
      "status": "healthy",
      "metrics": {
        "cpu": {
          "percent": 15.5,
          "count": 8
        },
        "memory": {
          "total_gb": 16.0,
          "available_gb": 8.5,
          "used_percent": 46.9
        },
        "disk": {
          "total_gb": 500.0,
          "used_gb": 250.0,
          "free_gb": 250.0,
          "used_percent": 50.0
        }
      }
    }
  }
}
```

#### 5. Startup Check

```bash
GET /health/startup
```

**Purpose:** Verify service has started correctly  
**Checks:** Critical dependencies during startup  
**Use Case:** Kubernetes startup probe

### Kubernetes Integration

**deployment.yaml:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: language-learning-api
spec:
  template:
    spec:
      containers:
        - name: api
          image: language-learning-api:latest
          ports:
            - containerPort: 8000
          livenessProbe:
            httpGet:
              path: /health/live
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 10
            timeoutSeconds: 5
            failureThreshold: 3
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 5
            timeoutSeconds: 3
            failureThreshold: 3
          startupProbe:
            httpGet:
              path: /health/startup
              port: 8000
            initialDelaySeconds: 0
            periodSeconds: 5
            timeoutSeconds: 3
            failureThreshold: 30
```

---

## Error Tracking

### Sentry Integration

Sentry provides real-time error tracking, performance monitoring, and alerting.

#### Configuration

```bash
# .env
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
ENVIRONMENT=production
```

#### Features

- **Automatic Error Capture**: All unhandled exceptions are automatically sent to Sentry
- **Performance Tracing**: Track request performance and slow endpoints
- **Release Tracking**: Associate errors with specific releases
- **User Context**: Attach user information to error reports
- **Breadcrumbs**: See events leading up to an error

#### Manual Error Capture

```python
import sentry_sdk

# Capture exception
try:
    risky_operation()
except Exception as e:
    sentry_sdk.capture_exception(e)

# Capture message
sentry_sdk.capture_message("Something went wrong", level="error")

# Add context
with sentry_sdk.configure_scope() as scope:
    scope.set_user({"id": user_id, "email": user_email})
    scope.set_context("audio", {"duration_ms": 5000, "format": "wav"})
```

#### Setting Up Sentry

1. **Create Account**: Sign up at [sentry.io](https://sentry.io)

2. **Create Project**: Create a new Python/FastAPI project

3. **Get DSN**: Copy your DSN from project settings

4. **Configure Environment**:

```bash
SENTRY_DSN=https://your-key@sentry.io/project-id
```

5. **Verify**: The application will automatically start sending errors

#### Sentry Dashboard

Access your Sentry dashboard to:
- View real-time errors
- Set up alerts (email, Slack, PagerDuty)
- Track error trends
- Monitor performance
- Create custom dashboards

---

## Performance Monitoring

### Request Tracking

All requests are automatically tracked with:
- **Request ID**: Unique identifier for each request
- **Duration**: Total processing time
- **Status Code**: HTTP response status
- **Endpoint**: Request path
- **Method**: HTTP method

### Performance Decorator

Use the `@track_performance` decorator to monitor specific operations:

```python
from app.core.monitoring import track_performance

@track_performance("speech_recognition", service="speech")
async def recognize_speech(audio_data: bytes):
    # Your code here
    result = await process_audio(audio_data)
    return result
```

This automatically logs:
- Operation start/completion
- Duration
- Success/failure
- Error details (if failed)

### Database Query Monitoring

Track slow database queries:

```python
from app.core.monitoring import DB_QUERY_DURATION

# Measure query time
with DB_QUERY_DURATION.labels(operation="select", table="users").time():
    users = await session.execute(select(User).where(User.active == True))
```

### AI Service Monitoring

Track AI service calls:

```python
from app.core.monitoring import AI_REQUEST_DURATION, AI_TOKEN_USAGE

# Measure AI request time
with AI_REQUEST_DURATION.labels(service="anthropic", operation="chat").time():
    response = await claude_client.messages.create(...)

# Track token usage
AI_TOKEN_USAGE.labels(service="anthropic", type="input").inc(prompt_tokens)
AI_TOKEN_USAGE.labels(service="anthropic", type="output").inc(completion_tokens)
```

---

## Configuration

### Environment Variables

```bash
# Logging
LOG_LEVEL=INFO                    # DEBUG, INFO, WARNING, ERROR, CRITICAL
ENVIRONMENT=production            # development, staging, production

# Monitoring
ENABLE_METRICS=true              # Enable Prometheus metrics
SENTRY_DSN=https://...           # Sentry DSN for error tracking
```

### Production Settings

**Recommended production configuration:**

```bash
# .env.production
LOG_LEVEL=INFO
ENVIRONMENT=production
DEBUG=false
ENABLE_METRICS=true
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
```

### Development Settings

**Recommended development configuration:**

```bash
# .env.local
LOG_LEVEL=DEBUG
ENVIRONMENT=development
DEBUG=true
ENABLE_METRICS=true
SENTRY_DSN=  # Leave empty for development
```

---

## Best Practices

### 1. Logging Best Practices

**Do:**
- Use structured logging with extra fields
- Include correlation IDs (request_id, user_id)
- Log at appropriate levels
- Use LogContext for automatic context
- Log exceptions with exc_info=True

**Don't:**
- Log sensitive data (passwords, API keys, tokens)
- Use print() statements
- Log at DEBUG level in production
- Log the same information multiple times

**Example:**

```python
# Good
logger.info(
    "User login successful",
    extra={"user_id": user.id, "login_method": "email"}
)

# Bad
print(f"User {user.email} logged in with password {password}")  # Never log passwords!
```

### 2. Metrics Best Practices

**Do:**
- Use consistent label names
- Keep cardinality low (avoid high-cardinality labels like user_id)
- Use histograms for timing data
- Use counters for events
- Use gauges for current values

**Don't:**
- Create metrics with unbounded labels
- Record metrics synchronously if it impacts performance
- Use metrics for logging (use logs instead)

### 3. Error Tracking Best Practices

**Do:**
- Add context to errors (user info, request data)
- Set appropriate error levels
- Group similar errors
- Use breadcrumbs for debugging
- Set up alerts for critical errors

**Don't:**
- Send every error to Sentry (filter known/expected errors)
- Include sensitive data in error context
- Ignore error trends

### 4. Performance Monitoring Best Practices

**Do:**
- Track critical user journeys
- Monitor external API calls
- Set performance budgets
- Track database query performance
- Use distributed tracing for microservices

**Don't:**
- Track every single operation (overhead)
- Ignore slow queries
- Forget to optimize based on metrics

---

## Troubleshooting

### High Log Volume

**Issue:** Log files growing too large

**Solutions:**
1. Increase log rotation limits
2. Adjust log level (INFO instead of DEBUG)
3. Filter verbose third-party loggers
4. Use log sampling for high-traffic endpoints

```python
# Suppress verbose loggers
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("azure").setLevel(logging.WARNING)
```

### Missing Metrics

**Issue:** Metrics not appearing in Prometheus

**Solutions:**
1. Check `/metrics` endpoint is accessible
2. Verify Prometheus scrape configuration
3. Check ENABLE_METRICS=true in environment
4. Ensure Prometheus can reach the service

```bash
# Test metrics endpoint
curl http://localhost:8000/metrics
```

### Sentry Not Capturing Errors

**Issue:** Errors not appearing in Sentry

**Solutions:**
1. Verify SENTRY_DSN is set correctly
2. Check environment setting
3. Ensure errors are not caught without re-raising
4. Check Sentry rate limits

```python
# Test Sentry
import sentry_sdk
sentry_sdk.capture_message("Test message")
```

### Health Checks Failing

**Issue:** Health checks returning 503

**Solutions:**
1. Check database connectivity
2. Verify database credentials
3. Check network/firewall rules
4. Review logs for specific error

```bash
# Test health endpoint
curl http://localhost:8000/health/ready

# Check logs
tail -f backend/logs/error.log
```

### Performance Issues

**Issue:** Slow request processing

**Solutions:**
1. Check `/health/detailed` for system metrics
2. Review slow query logs
3. Check external API latency
4. Monitor database connection pool

```bash
# Check detailed health
curl http://localhost:8000/health/detailed | jq .
```

---

## Monitoring Stack Recommendations

### Minimal Setup (Development)

- **Logging**: File-based logs with rotation
- **Metrics**: Built-in `/metrics` endpoint
- **Errors**: Log files + basic Sentry (free tier)
- **Health**: Health check endpoints

### Production Setup (Small)

- **Logging**: Centralized logging (AWS CloudWatch, Azure Monitor)
- **Metrics**: Prometheus + Grafana
- **Errors**: Sentry (paid tier with alerting)
- **Health**: Health checks + uptime monitoring (UptimeRobot)
- **APM**: Basic performance monitoring

### Enterprise Setup (Large Scale)

- **Logging**: ELK Stack (Elasticsearch, Logstash, Kibana)
- **Metrics**: Prometheus + Grafana + Alertmanager
- **Errors**: Sentry with integrations (Slack, PagerDuty)
- **Health**: Kubernetes probes + Datadog
- **APM**: Full APM solution (Datadog, New Relic)
- **Tracing**: Distributed tracing (Jaeger, Zipkin)

---

## Additional Resources

- [FastAPI Logging](https://fastapi.tiangolo.com/tutorial/debugging/)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Sentry FastAPI Integration](https://docs.sentry.io/platforms/python/guides/fastapi/)
- [Grafana Dashboards](https://grafana.com/grafana/dashboards/)
- [Kubernetes Health Checks](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

---

## Summary

This monitoring and logging system provides comprehensive observability for the Language Learning API:

✅ **Structured JSON logging** with automatic rotation  
✅ **Prometheus metrics** for performance monitoring  
✅ **Multiple health check endpoints** for orchestration  
✅ **Sentry integration** for error tracking  
✅ **Request/response logging** with correlation IDs  
✅ **Performance tracking** for critical operations  
✅ **System metrics** (CPU, memory, disk)  
✅ **Database connection monitoring**  
✅ **AI service tracking**

The system is production-ready and scales from development to enterprise deployments.
