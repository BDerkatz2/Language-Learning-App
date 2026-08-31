# Grafana Dashboard Setup Guide

## Quick Start

### 1. Start Monitoring Stack

```bash
# From project root
docker-compose -f docker-compose.monitoring.yml up -d
```

### 2. Access Grafana

```
URL: http://localhost:3000
Username: admin
Password: admin
```

**Change password on first login!**

---

## Add Prometheus Data Source

1. Navigate to **Configuration** → **Data Sources**
2. Click **Add data source**
3. Select **Prometheus**
4. Configure:
   - **Name**: Prometheus
   - **URL**: `http://prometheus:9090` (if using Docker network)
   - **URL**: `http://localhost:9090` (if running locally)
5. Click **Save & Test**

---

## Create Dashboard for Language Learning API

### Dashboard Configuration

**Name**: Language Learning API Overview  
**Refresh**: 5s  
**Time Range**: Last 1 hour

---

### Panel 1: Request Rate

**Type**: Graph  
**Title**: Requests per Second  
**Query**:
```promql
rate(http_requests_total[5m])
```

**Legend**: `{{method}} {{endpoint}}`

---

### Panel 2: Request Duration (Percentiles)

**Type**: Graph  
**Title**: Request Duration (p50, p95, p99)  

**Queries**:
```promql
# p50
histogram_quantile(0.5, rate(http_request_duration_seconds_bucket[5m]))

# p95
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# p99
histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))
```

**Legend**:
- p50 (median)
- p95
- p99

**Unit**: seconds (s)

---

### Panel 3: Error Rate

**Type**: Graph  
**Title**: Error Rate per Second  
**Query**:
```promql
rate(http_errors_total[5m])
```

**Legend**: `{{method}} {{endpoint}} - {{error_type}}`  
**Color**: Red

---

### Panel 4: Active Requests

**Type**: Gauge  
**Title**: Active Requests  
**Query**:
```promql
http_requests_active
```

**Thresholds**:
- Green: 0-50
- Yellow: 51-100
- Red: 101+

---

### Panel 5: HTTP Status Codes

**Type**: Pie Chart  
**Title**: HTTP Status Code Distribution  
**Query**:
```promql
sum by (status) (increase(http_requests_total[1h]))
```

**Legend**: `Status {{status}}`

---

### Panel 6: Database Query Duration

**Type**: Graph  
**Title**: Database Query Duration (p95)  
**Query**:
```promql
histogram_quantile(0.95, rate(db_query_duration_seconds_bucket[5m]))
```

**Legend**: `{{operation}} on {{table}}`  
**Unit**: seconds (s)

---

### Panel 7: CPU Usage

**Type**: Gauge  
**Title**: CPU Usage  
**Query**:
```promql
# This requires system metrics to be exposed
# You may need to add node_exporter or use custom metrics
```

**For now, check detailed health endpoint:**
```bash
curl http://localhost:8000/health/detailed | jq '.checks.system.metrics.cpu'
```

---

### Panel 8: Memory Usage

**Type**: Gauge  
**Title**: Memory Usage  
**Query**:
```promql
# Similar to CPU, requires system metrics exporter
```

**Alternative**: Use `/health/detailed` endpoint

---

### Panel 9: Request Size Distribution

**Type**: Heatmap  
**Title**: Request Size Distribution  
**Query**:
```promql
rate(http_request_size_bytes_bucket[5m])
```

---

### Panel 10: Response Size Distribution

**Type**: Heatmap  
**Title**: Response Size Distribution  
**Query**:
```promql
rate(http_response_size_bytes_bucket[5m])
```

---

### Panel 11: AI Service Request Duration

**Type**: Graph  
**Title**: AI Service Performance  
**Query**:
```promql
histogram_quantile(0.95, rate(ai_request_duration_seconds_bucket[5m]))
```

**Legend**: `{{service}} - {{operation}}`

---

### Panel 12: AI Token Usage

**Type**: Graph  
**Title**: AI Tokens Used  
**Query**:
```promql
rate(ai_tokens_total[5m])
```

**Legend**: `{{service}} - {{type}}`

---

## Dashboard Layout

```
┌──────────────────────────────────────────────────────────────┐
│                  Language Learning API Overview               │
├──────────────────────────────┬───────────────────────────────┤
│   Request Rate (Graph)       │  Request Duration (Graph)     │
│                              │  (p50, p95, p99)              │
├──────────────────────────────┼───────────────────────────────┤
│   Error Rate (Graph)         │  Active Requests (Gauge)      │
│                              │                               │
├──────────────────────────────┴───────────────────────────────┤
│   HTTP Status Code Distribution (Pie Chart)                  │
├──────────────────────────────┬───────────────────────────────┤
│   Database Query Duration    │  CPU Usage (Gauge)            │
│   (Graph)                    │                               │
├──────────────────────────────┼───────────────────────────────┤
│   Memory Usage (Gauge)       │  AI Service Performance       │
│                              │  (Graph)                      │
├──────────────────────────────┴───────────────────────────────┤
│   Request/Response Size Distribution (Heatmaps)              │
└──────────────────────────────────────────────────────────────┘
```

---

## Alert Rules

### High Error Rate Alert

**Condition**: Error rate > 5% of total requests for 5 minutes

**Query**:
```promql
(
  rate(http_errors_total[5m]) /
  rate(http_requests_total[5m])
) > 0.05
```

**Actions**:
- Send email to team
- Post to Slack channel
- Create PagerDuty incident

---

### Slow Response Time Alert

**Condition**: p95 response time > 2 seconds for 5 minutes

**Query**:
```promql
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2
```

**Actions**:
- Send email to team
- Log to incident tracker

---

### High CPU Usage Alert

**Condition**: CPU usage > 80% for 10 minutes

**Actions**:
- Send warning email
- Trigger auto-scaling (if configured)

---

### Database Connection Pool Exhaustion

**Condition**: All connections checked out

**Query**:
```promql
db_connection_pool_size{status="checked_out"} / 
db_connection_pool_size{status="size"} > 0.9
```

**Actions**:
- Send critical alert
- Page on-call engineer

---

## Import Pre-built Dashboard

### Option 1: Import from Grafana.com

1. Go to **Dashboards** → **Import**
2. Enter Dashboard ID:
   - FastAPI Dashboard: `11710`
   - Prometheus Stats: `2`
3. Click **Load**
4. Select Prometheus data source
5. Click **Import**

### Option 2: Import JSON

1. Save dashboard as JSON
2. Go to **Dashboards** → **Import**
3. Click **Upload JSON file**
4. Select your JSON file
5. Click **Import**

---

## Dashboard Variables

Create variables for dynamic filtering:

### Variable: Environment

**Name**: `environment`  
**Type**: Query  
**Query**: `label_values(http_requests_total, environment)`  
**Multi-value**: Yes

### Variable: Endpoint

**Name**: `endpoint`  
**Type**: Query  
**Query**: `label_values(http_requests_total{environment="$environment"}, endpoint)`  
**Multi-value**: Yes

### Variable: Time Range

**Name**: `timerange`  
**Type**: Interval  
**Values**: `5m,15m,1h,6h,24h`

**Usage in queries**:
```promql
rate(http_requests_total{environment="$environment", endpoint=~"$endpoint"}[$timerange])
```

---

## Advanced Features

### Annotations

Add annotations for deployments:

1. **Dashboards** → **Settings** → **Annotations**
2. **Add annotation query**:
   - Name: Deployments
   - Data source: Prometheus
   - Query: `changes(process_start_time_seconds[1m]) > 0`

### Dashboard Links

Add links to related dashboards:

- **Health Checks**: `http://localhost:8000/health/detailed`
- **Metrics Raw**: `http://localhost:8000/metrics`
- **Sentry Dashboard**: `https://sentry.io/...`
- **Logs**: Link to log aggregator

### Template Variables in Titles

Use variables in panel titles:

```
Request Rate - $environment - $endpoint
```

---

## Grafana Plugins

### Recommended Plugins

1. **Pie Chart Panel**: For status code distribution
2. **Heatmap Panel**: For size distributions
3. **Status Panel**: For service health overview
4. **World Map Panel**: For geographic user distribution

**Install via CLI**:
```bash
docker exec language_learning_grafana grafana-cli plugins install grafana-piechart-panel
docker restart language_learning_grafana
```

---

## Sharing Dashboards

### Export Dashboard

1. **Dashboard Settings** → **JSON Model**
2. Copy JSON
3. Save to `grafana/dashboards/language-learning-api.json`
4. Commit to version control

### Provisioning

Create `grafana/provisioning/dashboards/dashboard.yml`:

```yaml
apiVersion: 1

providers:
  - name: 'Language Learning API'
    orgId: 1
    folder: ''
    type: file
    disableDeletion: false
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: /etc/grafana/provisioning/dashboards
```

Place dashboard JSON in provisioning directory.

---

## Monitoring Best Practices

### Dashboard Organization

✅ **Logical Grouping**: Group related panels together  
✅ **Consistent Layout**: Use grid system (12 columns)  
✅ **Color Coding**: Use colors meaningfully (red=error, green=success)  
✅ **Appropriate Chart Types**: Graph for trends, gauge for current state  
✅ **Clear Titles**: Descriptive panel titles  
✅ **Units**: Always specify units (seconds, bytes, etc.)  

### Query Optimization

✅ **Use Recording Rules**: For frequently used queries  
✅ **Appropriate Time Ranges**: Match to use case (5m for recent, 1h for trends)  
✅ **Limit Cardinality**: Avoid high-cardinality labels  
✅ **Use Aggregations**: sum, avg, max, min  

### Alert Configuration

✅ **Meaningful Thresholds**: Based on actual usage patterns  
✅ **Appropriate Duration**: Avoid alert fatigue  
✅ **Clear Messages**: Include context in alerts  
✅ **Actionable Alerts**: Alerts should require action  
✅ **Test Alerts**: Verify alert routing works  

---

## Example: Complete Request Monitoring Panel

**Panel Name**: Request Monitoring  
**Type**: Graph  
**Height**: 8  
**Width**: 12

**Queries**:

```promql
# Total requests per second
sum(rate(http_requests_total{environment="$environment"}[5m]))

# Success rate (2xx, 3xx)
sum(rate(http_requests_total{environment="$environment", status=~"2..|3.."}[5m]))

# Error rate (4xx, 5xx)
sum(rate(http_requests_total{environment="$environment", status=~"4..|5.."}[5m]))
```

**Legend**:
- Total Requests
- Successful Requests
- Failed Requests

**Display**:
- Lines and points
- Fill below to
- Stacked: No

**Axes**:
- Left Y: Requests/sec
- Right Y: None

**Alerts**:
- Error rate > 10% for 5 minutes

---

## Useful Grafana Queries

### Top 10 Slowest Endpoints

```promql
topk(10, 
  histogram_quantile(0.95, 
    sum by (endpoint) (rate(http_request_duration_seconds_bucket[5m]))
  )
)
```

### Request Success Rate

```promql
sum(rate(http_requests_total{status=~"2.."}[5m])) / 
sum(rate(http_requests_total[5m])) * 100
```

### Average Response Time

```promql
sum(rate(http_request_duration_seconds_sum[5m])) /
sum(rate(http_request_duration_seconds_count[5m]))
```

### Requests by Status Code

```promql
sum by (status) (rate(http_requests_total[5m]))
```

### Database Queries per Second

```promql
sum(rate(db_query_duration_seconds_count[5m]))
```

---

## Next Steps

1. ✅ Set up Grafana and add Prometheus data source
2. ✅ Create basic dashboard with request metrics
3. ✅ Add database and AI service panels
4. ✅ Configure alerts for critical metrics
5. ✅ Export and save dashboard JSON to version control
6. ✅ Set up alert notifications (email, Slack, PagerDuty)
7. ✅ Create separate dashboards for different teams
8. ✅ Document dashboard usage for team

---

## Resources

- [Grafana Documentation](https://grafana.com/docs/)
- [Prometheus Query Examples](https://prometheus.io/docs/prometheus/latest/querying/examples/)
- [Pre-built Dashboards](https://grafana.com/grafana/dashboards/)
- [Grafana Best Practices](https://grafana.com/docs/grafana/latest/best-practices/)

---

**Tip**: Start with a simple dashboard and iterate. Add panels as you identify what metrics are most valuable for your team!
