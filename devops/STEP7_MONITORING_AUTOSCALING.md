# Step 7: Auto-scaling and Monitoring - Complete Implementation Guide

## Overview

CliniVault platform includes comprehensive monitoring, alerting, and auto-scaling capabilities to ensure high availability, performance, and reliability. This implementation provides:

- **Real-time Monitoring**: Prometheus metrics collection from all services
- **Visualization**: Grafana dashboards for infrastructure, applications, and business metrics
- **Alerting**: Multi-channel alert notifications for critical events
- **Auto-scaling**: Horizontal and vertical pod autoscaling based on metrics
- **Health Checks**: Service health monitoring and automatic recovery

## Architecture

### Monitoring Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                     Monitoring Architecture                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   Services   │───▶│  Prometheus  │───▶│   Grafana    │      │
│  │ (Metrics)    │    │  (Collect)   │    │  (Visualize) │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         │                    │                                   │
│         │                    ▼                                   │
│         │            ┌──────────────┐                           │
│         │            │ Alertmanager │                           │
│         │            │  (Notify)    │                           │
│         │            └──────────────┘                           │
│         │                    │                                   │
│         ▼                    ▼                                   │
│  ┌──────────────┐    ┌──────────────┐                          │
│  │ Node Exporter│    │   Email/     │                          │
│  │  cAdvisor    │    │   Slack/     │                          │
│  │ Postgres Exp │    │  PagerDuty   │                          │
│  └──────────────┘    └──────────────┘                          │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### Components

1. **Prometheus**: Metrics collection and storage
2. **Grafana**: Dashboards and visualization
3. **Alertmanager**: Alert routing and notification
4. **Node Exporter**: Host-level metrics (CPU, memory, disk, network)
5. **cAdvisor**: Container metrics
6. **Postgres Exporter**: Database metrics
7. **Service Exporters**: Application-specific metrics from FHIR, MCP, etc.

## Deployment

### 1. Start Monitoring Stack

```bash
cd /Users/akhilkolli/Downloads/clinivault.code-workspace/devops

# Start all monitoring services
docker-compose up -d prometheus grafana alertmanager node-exporter cadvisor postgres-exporter

# Verify all services are running
docker-compose ps | grep -E "prometheus|grafana|alertmanager|exporter|cadvisor"

# Check logs
docker-compose logs -f prometheus grafana
```

### 2. Access Monitoring Interfaces

| Service | URL | Credentials | Purpose |
|---------|-----|-------------|---------|
| **Grafana** | http://localhost:3001 | admin/admin | Dashboards and visualization |
| **Prometheus** | http://localhost:9090 | N/A | Metrics query and exploration |
| **Alertmanager** | http://localhost:9093 | N/A | Alert management |
| **cAdvisor** | http://localhost:8080 | N/A | Container metrics |

### 3. Configure Dashboards

Grafana dashboards are automatically provisioned from `/devops/grafana/dashboards/`:

- **Infrastructure Overview**: CPU, memory, disk, network metrics
- **FHIR Server Dashboard**: Request rates, response times, errors
- **MCP Server Dashboard**: Tool invocations, context operations
- **Database Dashboard**: Connections, queries, replication lag
- **Storage Dashboard**: Bucket usage, file operations

### 4. Enable Auto-scaling (Production)

#### Docker Swarm

```bash
# Initialize Docker Swarm
docker swarm init

# Deploy with scaling configuration
docker stack deploy -c docker-compose.yml -c docker-compose.scale.yml clinivault

# Scale specific services
docker service scale clinivault_fhir-mcp=5
docker service scale clinivault_supabase-storage=3

# View service status
docker service ls
docker service ps clinivault_fhir-mcp
```

#### Kubernetes

```bash
# Apply Kubernetes manifests
kubectl create namespace clinivault
kubectl apply -f k8s/autoscaling.yaml

# View autoscaler status
kubectl get hpa -n clinivault
kubectl describe hpa fhir-mcp-hpa -n clinivault

# View pod scaling
kubectl get pods -n clinivault -w
```

## Metrics Endpoints

All services expose metrics for Prometheus scraping:

### Application Metrics

| Service | Endpoint | Port | Metrics |
|---------|----------|------|---------|
| **FHIR Server** | `/fhir/actuator/prometheus` | 8080 | Request rates, latency, errors, JVM metrics |
| **FHIR-MCP** | `/api/v1/metrics` | 8080 | Tool invocations, context operations, API metrics |
| **Keycloak** | `/metrics` | 8080 | Authentication, user sessions, token validation |
| **MinIO** | `/minio/v2/metrics/cluster` | 9000 | Storage usage, operations, bandwidth |
| **Kong** | `/metrics` | 8001 | Gateway requests, latency, upstream status |
| **Supabase Storage** | `/metrics` | 5000 | File operations, bandwidth, errors |
| **PostgREST** | `/metrics` | 3000 | Query performance, connection pool |

### Infrastructure Metrics

| Service | Endpoint | Port | Metrics |
|---------|----------|------|---------|
| **Node Exporter** | `/metrics` | 9100 | CPU, memory, disk, network, filesystem |
| **cAdvisor** | `/metrics` | 8080 | Container CPU, memory, network, filesystem |
| **Postgres Exporter** | `/metrics` | 9187 | Database connections, queries, replication |

## Alert Rules

### Critical Alerts (Immediate Notification)

- **Service Down**: Any service unreachable for > 2 minutes
- **Critical CPU**: CPU usage > 95% for > 2 minutes
- **Critical Memory**: Memory usage > 90% for > 2 minutes
- **Critical Disk**: Disk usage > 90% for > 2 minutes
- **Database Down**: PostgreSQL unreachable for > 1 minute
- **High Error Rate**: Application error rate > 10% for > 2 minutes

### Warning Alerts (Delayed Notification)

- **High CPU**: CPU usage > 80% for > 5 minutes
- **High Memory**: Memory usage > 80% for > 5 minutes
- **High Disk**: Disk usage > 80% for > 5 minutes
- **High Response Time**: 95th percentile > 2s for > 5 minutes
- **High Connections**: Database connections > 80% for > 5 minutes

### HIPAA Compliance Alerts

- **Unauthorized Access**: Failed login attempts > 10/minute
- **Data Access**: Unauthorized data access attempts
- **Audit Log Issues**: Audit logging failures
- **Encryption Issues**: TLS/SSL certificate problems

## Alert Channels

### Email Notifications

Edit `/devops/alertmanager.yml`:

```yaml
receivers:
  - name: 'critical-alerts'
    email_configs:
      - to: 'oncall@clinivault.com'
        from: 'alerts@clinivault.com'
        smarthost: 'smtp.gmail.com:587'
        auth_username: 'alerts@clinivault.com'
        auth_password: '${SMTP_PASSWORD}'
```

### Slack Integration

```yaml
receivers:
  - name: 'critical-alerts'
    slack_configs:
      - api_url: '${SLACK_WEBHOOK_URL}'
        channel: '#critical-alerts'
        title: '[CRITICAL] {{ .GroupLabels.alertname }}'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
```

### PagerDuty Integration

```yaml
receivers:
  - name: 'critical-alerts'
    pagerduty_configs:
      - service_key: '${PAGERDUTY_SERVICE_KEY}'
        description: '{{ .GroupLabels.alertname }}'
```

## Auto-scaling Configuration

### Horizontal Pod Autoscaler (HPA)

**FHIR-MCP Server**:
- Min Replicas: 2
- Max Replicas: 10
- CPU Threshold: 70%
- Memory Threshold: 80%
- Request Rate: 1000 req/s

**Supabase Storage**:
- Min Replicas: 2
- Max Replicas: 8
- CPU Threshold: 70%
- Memory Threshold: 75%

**PostgREST**:
- Min Replicas: 2
- Max Replicas: 10
- CPU Threshold: 65%

### Scaling Behavior

**Scale Up**:
- Stabilization Window: 60 seconds
- Max Increase: 100% or 4 pods per 30 seconds

**Scale Down**:
- Stabilization Window: 300 seconds (5 minutes)
- Max Decrease: 50% or 2 pods per 60 seconds

### Resource Limits

```yaml
resources:
  limits:
    cpu: '2.0'
    memory: 4G
  requests:
    cpu: '0.5'
    memory: 1G
```

## Monitoring Best Practices

### 1. Regular Health Checks

```bash
# Check all service health
curl http://localhost:8100/api/v1/health
curl http://localhost:8090/fhir/metadata
curl http://localhost:9090/-/healthy
curl http://localhost:3001/api/health

# Run automated health check script
./scripts/check-all-health.sh
```

### 2. Review Dashboards Daily

- **Infrastructure**: Check CPU, memory, disk trends
- **Applications**: Review error rates, response times
- **Database**: Monitor query performance, connections
- **Storage**: Check bucket usage, file operations

### 3. Alert Tuning

- Review alert frequency and adjust thresholds
- Reduce false positives by tuning sensitivity
- Add inhibition rules to prevent alert storms
- Update notification channels as team changes

### 4. Capacity Planning

- Monitor growth trends (daily/weekly/monthly)
- Plan scaling based on projected load
- Review resource utilization patterns
- Optimize based on actual usage

### 5. Performance Optimization

- Identify slow queries from database metrics
- Optimize high-latency API endpoints
- Cache frequently accessed data
- Load balance across multiple instances

## Troubleshooting

### Prometheus Not Scraping Metrics

**Problem**: Prometheus shows targets as "DOWN"

**Solution**:
```bash
# Check target is accessible
curl http://fhir-mcp:8080/api/v1/metrics

# Check Prometheus configuration
docker exec prometheus cat /etc/prometheus/prometheus.yml

# Restart Prometheus
docker-compose restart prometheus

# Check Prometheus logs
docker-compose logs prometheus | grep ERROR
```

### High Memory Usage

**Problem**: Service using > 80% memory

**Solution**:
```bash
# Identify memory-hungry containers
docker stats

# Check container resource limits
docker inspect <container_id> | grep -i memory

# Increase memory limits in docker-compose.yml
# Or scale horizontally to distribute load
docker-compose -f docker-compose.yml -f docker-compose.scale.yml up -d --scale fhir-mcp=3
```

### Alerts Not Sending

**Problem**: Alertmanager not sending notifications

**Solution**:
```bash
# Check Alertmanager status
curl http://localhost:9093/-/healthy

# Check alert rules are loaded
curl http://localhost:9090/api/v1/rules

# Test SMTP configuration
docker exec alertmanager cat /etc/alertmanager/alertmanager.yml

# Check Alertmanager logs
docker-compose logs alertmanager | grep ERROR
```

### Dashboard Not Loading

**Problem**: Grafana dashboard shows no data

**Solution**:
```bash
# Check Grafana can reach Prometheus
docker exec grafana wget -O- http://prometheus:9090/-/healthy

# Check datasource configuration
curl -u admin:admin http://localhost:3001/api/datasources

# Reload dashboards
docker-compose restart grafana
```

## Production Deployment Checklist

- [ ] Configure production SMTP for alerts
- [ ] Set up Slack/PagerDuty integrations
- [ ] Enable HTTPS for Grafana with SSL certificate
- [ ] Configure long-term metrics storage (remote write)
- [ ] Set up metrics backup and retention policies
- [ ] Enable authentication for Prometheus (basic auth or OAuth)
- [ ] Configure firewall rules for metrics ports
- [ ] Set up log aggregation (ELK or Loki)
- [ ] Enable audit logging for Grafana changes
- [ ] Document runbooks for common alerts
- [ ] Train team on dashboard usage
- [ ] Schedule regular capacity planning reviews

## Metrics Retention

**Default Retention**: 30 days (configurable in `prometheus.yml`)

```bash
# Change retention period
docker-compose stop prometheus
# Edit docker-compose.yml: --storage.tsdb.retention.time=90d
docker-compose up -d prometheus
```

**Long-term Storage** (Production):

Configure remote write to long-term storage:

```yaml
# In prometheus.yml
remote_write:
  - url: "https://prometheus-prod.clinivault.com/api/v1/write"
    basic_auth:
      username: "clinivault"
      password: "${PROMETHEUS_REMOTE_WRITE_PASSWORD}"
```

## Testing Auto-scaling

### Load Testing

```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Generate load on FHIR-MCP
ab -n 10000 -c 100 http://localhost:8100/api/v1/health

# Monitor scaling
watch kubectl get hpa -n clinivault
watch docker service ls

# Monitor metrics in Grafana
open http://localhost:3001/d/fhir-mcp
```

### Simulate CPU Load

```bash
# Generate CPU load in container
docker exec fhir-mcp sh -c "yes > /dev/null" &

# Watch HPA scale up
kubectl get hpa fhir-mcp-hpa -w

# Stop load test
docker exec fhir-mcp pkill yes
```

## Cost Optimization

### Resource Right-sizing

- Review actual resource usage vs limits
- Reduce over-provisioned resources
- Use vertical pod autoscaler for optimal sizing
- Set appropriate HPA min/max replicas

### Metrics Optimization

- Reduce scrape frequency for stable metrics
- Increase retention for critical metrics only
- Use metric relabeling to drop unused metrics
- Compress metrics for long-term storage

## Next Steps

1. **Custom Dashboards**: Build domain-specific dashboards (patient metrics, FHIR resource trends)
2. **Business Metrics**: Track KPIs (API usage, user activity, data growth)
3. **ML-based Anomaly Detection**: Use Prometheus with ML for predictive alerts
4. **Distributed Tracing**: Add Jaeger or Zipkin for request tracing
5. **Log Aggregation**: Implement ELK stack or Loki for centralized logging

## Support

- Grafana Docs: https://grafana.com/docs/
- Prometheus Docs: https://prometheus.io/docs/
- Alertmanager Docs: https://prometheus.io/docs/alerting/latest/alertmanager/
- Kubernetes HPA: https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/

---

**Document Version**: 1.0  
**Last Updated**: January 29, 2025  
**Status**: Production Ready
