# Monitoring & Logging Quick Reference

## Quick Start

### 1. Enable Monitoring

```bash
# backend/.env
LOG_LEVEL=INFO
ENVIRONMENT=production
ENABLE_METRICS=true
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
```

### 2. View Logs

```bash
# Application logs
tail -f backend/logs/app.log

# Error logs only
tail -f backend/logs/error.log

# Access logs (HTTP requests)
tail -f backend/logs/access.log
```

### 3. Check Health

```bash
# Basic health
curl http://localhost:8000/health

# Ready for requests?
curl http://localhost:8000/health/ready

# Detailed health with metrics
curl http://localhost:8000/health/detailed | jq .
```

### 4. View Metrics

```bash
# Prometheus metrics
curl http://localhost:8000/metrics
```

---

## Common Commands

### Logging

```python
import logging
logger = logging.getLogger(__name__)

# Basic logging
logger.info("Message")
logger.error("Error", exc_info=True)

# With context
logger.info("Message", extra={"user_id": "123", "request_id": "abc"})

# With context manager
from app.core.logging_config import LogContext

with LogContext(user_id="123", request_id="abc"):
    logger.info("Processing request")
```

### Performance Tracking

```python
from app.core.monitoring import track_performance

@track_performance("operation_name", service="service_name")
async def my_function():
    # Your code here
    pass
```

### Metrics

```python
from app.core.monitoring import (
    REQUEST_COUNT,
    REQUEST_DURATION,
    DB_QUERY_DURATION,
    AI_REQUEST_DURATION
)

# Count requests
REQUEST_COUNT.labels(method="POST", endpoint="/api/v1/speech", status="200").inc()

# Time operation
with REQUEST_DURATION.labels(method="POST", endpoint="/api/v1/speech").time():
    result = await process_request()

# Track database query
with DB_QUERY_DURATION.labels(operation="select", table="users").time():
    users = await get_users()

# Track AI service
with AI_REQUEST_DURATION.labels(service="anthropic", operation="chat").time():
    response = await claude_client.chat()
```

### Error Tracking (Sentry)

```python
import sentry_sdk

# Capture exception
try:
    risky_operation()
except Exception as e:
    sentry_sdk.capture_exception(e)

# Capture message
sentry_sdk.capture_message("Warning message", level="warning")

# Add context
with sentry_sdk.configure_scope() as scope:
    scope.set_user({"id": "123", "email": "user@example.com"})
    scope.set_context("custom", {"key": "value"})
```

---

## Health Check Endpoints

| Endpoint | Purpose | Use Case |
|----------|---------|----------|
| `/health` | Basic alive check | Quick uptime monitoring |
| `/health/ready` | Ready for requests | Kubernetes readiness probe |
| `/health/live` | Process is running | Kubernetes liveness probe |
| `/health/startup` | Startup complete | Kubernetes startup probe |
| `/health/detailed` | Full system status | Admin dashboard |
| `/metrics` | Prometheus metrics | Metrics scraping |

---

## Log Levels

| Level | When to Use |
|-------|-------------|
| `DEBUG` | Detailed diagnostic information |
| `INFO` | General informational messages |
| `WARNING` | Potentially harmful situations |
| `ERROR` | Error events that might still allow the app to continue |
| `CRITICAL` | Very severe error events that will presumably lead to abort |

---

## Prometheus Metrics

### HTTP Metrics

- `http_requests_total` - Total requests (counter)
- `http_request_duration_seconds` - Request duration (histogram)
- `http_request_size_bytes` - Request size (histogram)
- `http_response_size_bytes` - Response size (histogram)
- `http_requests_active` - Active requests (gauge)
- `http_errors_total` - Total errors (counter)

### Database Metrics

- `db_query_duration_seconds` - Query duration (histogram)
- `db_connection_pool_size` - Connection pool size (gauge)

### AI Service Metrics

- `ai_request_duration_seconds` - AI request duration (histogram)
- `ai_tokens_total` - Token usage (counter)

---

## Environment Variables

### Required

```bash
# Logging
LOG_LEVEL=INFO              # Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
ENVIRONMENT=production      # Environment (development, staging, production)

# Monitoring
ENABLE_METRICS=true         # Enable Prometheus metrics
```

### Optional

```bash
# Error Tracking
SENTRY_DSN=https://...      # Sentry DSN (leave empty to disable)

# Application
DEBUG=false                 # Debug mode (true/false)
```

---

## Troubleshooting

### Logs Not Appearing

```bash
# Check log directory exists
ls backend/logs/

# Check permissions
chmod 755 backend/logs/

# Check log level
grep LOG_LEVEL backend/.env

# Restart application
docker-compose restart backend
```

### Metrics Not Working

```bash
# Test metrics endpoint
curl http://localhost:8000/metrics

# Check if metrics are enabled
grep ENABLE_METRICS backend/.env

# Verify Prometheus configuration
cat prometheus.yml
```

### Health Checks Failing

```bash
# Test health endpoint
curl http://localhost:8000/health/ready

# Check logs for errors
tail -f backend/logs/error.log

# Verify database connectivity
docker-compose ps
psql -h localhost -U postgres -d language_learning -c "SELECT 1;"
```

### Sentry Not Working

```bash
# Check DSN is set
grep SENTRY_DSN backend/.env

# Test Sentry in Python
python -c "import sentry_sdk; sentry_sdk.init('your-dsn'); sentry_sdk.capture_message('test')"

# Check Sentry dashboard
# Visit https://sentry.io/organizations/your-org/issues/
```

---

## Best Practices

### DO ✅

- Use structured logging with `extra` fields
- Include correlation IDs (request_id, user_id)
- Log at appropriate levels
- Use context managers for automatic context
- Monitor critical operations
- Set up alerts for errors
- Track performance metrics

### DON'T ❌

- Log sensitive data (passwords, tokens, API keys)
- Use `print()` statements
- Log at DEBUG level in production
- Create high-cardinality metrics labels
- Ignore error trends
- Forget to rotate logs

---

## Example: Complete Request Logging

```python
from fastapi import APIRouter, Request
from app.core.logging_config import LogContext
from app.core.monitoring import track_performance
import logging
import sentry_sdk

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/speech/recognize")
@track_performance("speech_recognition", service="speech")
async def recognize_speech(request: Request, audio: bytes):
    # Get request ID from middleware
    request_id = request.state.request_id
    
    # Get user from auth (example)
    user_id = "user_123"
    
    # Add context to all logs in this scope
    with LogContext(request_id=request_id, user_id=user_id):
        logger.info(
            "Starting speech recognition",
            extra={"audio_size_bytes": len(audio)}
        )
        
        try:
            # Process audio
            result = await process_audio(audio)
            
            logger.info(
                "Speech recognition completed",
                extra={
                    "recognized_text": result.text,
                    "confidence": result.confidence
                }
            )
            
            return result
            
        except Exception as e:
            # Log error with full context
            logger.error(
                "Speech recognition failed",
                extra={
                    "audio_size_bytes": len(audio),
                    "error_type": type(e).__name__
                },
                exc_info=True
            )
            
            # Send to Sentry with additional context
            with sentry_sdk.configure_scope() as scope:
                scope.set_user({"id": user_id})
                scope.set_context("audio", {
                    "size_bytes": len(audio),
                    "request_id": request_id
                })
                sentry_sdk.capture_exception(e)
            
            raise
```

This example demonstrates:
- ✅ Request ID from middleware
- ✅ LogContext for automatic correlation
- ✅ Structured logging with extra fields
- ✅ Performance tracking decorator
- ✅ Exception logging with stack traces
- ✅ Sentry error capture with context

---

## Grafana Dashboard Queries

### Request Rate (requests/second)

```promql
rate(http_requests_total[5m])
```

### Request Duration (p95)

```promql
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))
```

### Error Rate

```promql
rate(http_errors_total[5m])
```

### Active Requests

```promql
http_requests_active
```

### Database Query Duration (p99)

```promql
histogram_quantile(0.99, rate(db_query_duration_seconds_bucket[5m]))
```

---

## Docker Compose Example

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    environment:
      - LOG_LEVEL=INFO
      - ENVIRONMENT=production
      - ENABLE_METRICS=true
      - SENTRY_DSN=${SENTRY_DSN}
    volumes:
      - ./backend/logs:/app/logs
    ports:
      - "8000:8000"

  prometheus:
    image: prom/prometheus:latest
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'

  grafana:
    image: grafana/grafana:latest
    volumes:
      - grafana_data:/var/lib/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin

volumes:
  prometheus_data:
  grafana_data:
```

---

## Resources

- Full Guide: [docs/MONITORING.md](MONITORING.md)
- Configuration: [backend/.env.example](../backend/.env.example)
- Health Checks: [backend/app/api/health.py](../backend/app/api/health.py)
- Logging Setup: [backend/app/core/logging_config.py](../backend/app/core/logging_config.py)
- Monitoring Utils: [backend/app/core/monitoring.py](../backend/app/core/monitoring.py)
