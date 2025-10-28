# CliniVault Production Architecture Guide

## 🏗️ Multi-Project Architecture with Scaling & Resilience

This guide covers the production-ready CliniVault deployment with:
- **4 separate Supabase projects** for independent scaling
- **Connection pooling** (PgBouncer) for all databases
- **Read replicas** for high-availability
- **Automated backups** with Point-in-Time Recovery (PITR)
- **Comprehensive monitoring** with Prometheus & Grafana
- **Alerting** via Slack, PagerDuty, and email
- **Network isolation** with private/public networks

---

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     CLINIVAULT PRODUCTION                        │
└─────────────────────────────────────────────────────────────────┘

                        ┌──────────────┐
                        │     Kong     │ (API Gateway)
                        │   + CORS     │
                        └──────┬───────┘
                               │
                ┌──────────────┼──────────────┐
                │              │              │
         ┌──────▼─────┐ ┌─────▼────┐  ┌─────▼─────┐
         │  Keycloak  │ │PostgREST │  │ IBM FHIR  │
         │   + Auth   │ │ + RLS    │  │  Server   │
         └──────┬─────┘ └────┬─────┘  └─────┬─────┘
                │            │              │
         ┌──────▼─────┐ ┌───▼────┐   ┌─────▼────┐
         │ PgBouncer  │ │PgBouncer│   │PgBouncer │
         │ Keycloak   │ │  App    │   │  FHIR    │
         └──────┬─────┘ └───┬─────┘   └─────┬────┘
                │            │               │
         ┌──────▼─────┐ ┌───▼────┐   ┌──────▼──────┐
         │ Supabase   │ │Supabase│   │  Supabase   │
         │ Keycloak   │ │  App   │   │    FHIR     │
         │  Primary   │ │Primary │   │   Primary   │
         │     +      │ │   +    │   │      +      │
         │  Replica   │ │Replica │   │   Replica   │
         └────────────┘ └────────┘   └─────────────┘
                                            │
                                      ┌─────▼─────┐
                                      │ HAProxy   │
                                      │Load Balance│
                                      └───────────┘

         ┌──────────────────────────────────────────┐
         │          Monitoring Stack                │
         │  Prometheus + Grafana + Alertmanager     │
         │  + Postgres Exporters + Metrics          │
         └──────────────────────────────────────────┘

         ┌──────────────────────────────────────────┐
         │        Cross-Project Sync Service        │
         │   Keycloak → App → Analytics ETL         │
         └──────────────────────────────────────────┘
```

---

## 🗄️ Database Projects

### Project 1: Keycloak (Authentication)
- **Workload**: Auth-heavy, session management
- **Optimization**: Transaction processing, frequent reads/writes
- **Connections**: 300 max (via PgBouncer: 1000 clients → 50 pool)
- **Shared Buffers**: 512MB
- **Replication**: Primary + 1 replica (for failover)

### Project 2: FHIR (Healthcare Data)
- **Workload**: Large JSONB documents, complex queries
- **Optimization**: JSONB indexing, parallel queries
- **Connections**: 200 max (via PgBouncer: 2000 clients → 100 pool)
- **Shared Buffers**: 1GB
- **Replication**: Primary + 1 replica + HAProxy load balancer

### Project 3: App (Application Data)
- **Workload**: User profiles, features, AI data
- **Optimization**: Balanced read/write
- **Connections**: 200 max (via PgBouncer: 1000 clients → 50 pool)
- **Shared Buffers**: 512MB
- **Replication**: Primary + 1 replica

### Project 4: Analytics (OLAP)
- **Workload**: Long-running analytical queries, aggregations
- **Optimization**: Parallel workers, partitioning
- **Connections**: 100 max
- **Shared Buffers**: 2GB
- **Replication**: Primary only (can add replica for BI tools)

---

## 🔌 Connection Pooling (PgBouncer)

### Why PgBouncer?

Keycloak and IBM FHIR are connection-heavy applications. Without pooling:
- Keycloak can open 100+ connections per instance
- PostgreSQL max_connections gets exhausted quickly
- Connection overhead impacts performance

### PgBouncer Configuration

**Mode**: `transaction` (each transaction gets a connection)

| Project | Max Clients | Pool Size | Min Pool | Reserve Pool |
|---------|-------------|-----------|----------|--------------|
| Keycloak | 1000 | 50 | 10 | 10 |
| FHIR | 2000 | 100 | 20 | 20 |
| App | 1000 | 50 | 10 | 10 |

**Benefits**:
- 1000 client connections → 50 database connections
- 20x connection multiplexing
- Reduced connection overhead
- Better resource utilization

---

## 📖 Read Replicas & Load Balancing

### FHIR Read Replica Setup

**HAProxy Configuration**:
- Port 5432: Read-heavy queries (70% to replica, 30% to primary)
- Port 5433: Write queries (always to primary)

**Use Cases**:
- Search queries → Replica
- Reporting → Replica
- Resource creation → Primary
- Resource updates → Primary

**Configuration**:
```bash
# For read queries
FHIR_DB_URL=postgresql://pgbouncer-fhir:6432/postgres

# For writes (if needed separately)
FHIR_WRITE_URL=jdbc:postgresql://supabase-fhir-primary:5432/postgres
```

---

## 💾 Backup & PITR Strategy

### Automated Backups

**Schedule**: Daily at 2 AM UTC (cron: `0 2 * * *`)

**What Gets Backed Up**:
1. Full database dumps (compressed)
2. WAL (Write-Ahead Log) archives
3. Checksums for verification

**Storage**:
- Local: `/backups/{project}/`
- S3: `s3://clinivault-backups/clinivault/{project}/`

**Retention**:
- Local: 30 days
- S3 Standard-IA: 90 days
- S3 Glacier: 7 years (HIPAA compliance)

### Running Backups

```bash
# Automated (via cron)
0 2 * * * /opt/clinivault/scripts/backup-databases.sh

# Manual backup
./scripts/backup-databases.sh

# Backup specific project
docker compose exec supabase-keycloak-primary \
  pg_dump -U postgres -F c -Z 9 > /backups/keycloak/manual_backup.sql.gz
```

### Point-in-Time Recovery (PITR)

Restore database to any point in time within retention window.

```bash
# Restore keycloak to specific time
./scripts/pitr-restore.sh \
  --project keycloak \
  --target-time "2024-01-15 14:30:00"

# Restore from specific backup
./scripts/pitr-restore.sh \
  --project fhir \
  --backup-file /backups/fhir/postgres_20240115.sql.gz \
  --target-time "2024-01-15 15:00:00"
```

**How PITR Works**:
1. Restore base backup (most recent before target time)
2. Replay WAL logs up to target timestamp
3. Promote recovered database
4. Verify and report

---

## 📈 Monitoring & Metrics

### Prometheus Metrics

**Scraped Every**: 15 seconds

**Metrics Collected**:

**PostgreSQL** (via postgres_exporter):
- Connection count: `pg_stat_database_numbackends`
- Transaction rate: `pg_stat_database_xact_commit`
- Replication lag: `pg_replication_lag`
- Cache hit ratio: `pg_stat_database_blks_hit / pg_stat_database_blks_read`
- Deadlocks: `pg_stat_database_deadlocks`
- Long-running queries: `pg_stat_activity_max_tx_duration`

**PgBouncer**:
- Active connections: `pgbouncer_pools_client_active_connections`
- Waiting clients: `pgbouncer_pools_client_waiting_connections`
- Pool saturation

**Keycloak**:
- Response time: `http_server_requests_seconds`
- Error rate: `http_server_requests_seconds_count{status=~"5.."}`
- JVM memory: `jvm_memory_used_bytes / jvm_memory_max_bytes`

**IBM FHIR**:
- Request latency: `http_server_requests_seconds`
- JVM heap usage
- Error rates

### Grafana Dashboards

Access: `http://localhost:3000`

**Pre-configured Dashboards**:
1. **PostgreSQL Overview**: All 4 projects at a glance
2. **Connection Pooling**: PgBouncer metrics
3. **Replication Health**: Lag, streaming status
4. **Keycloak Performance**: Auth metrics, sessions
5. **FHIR Performance**: Query latency, resource types
6. **System Resources**: CPU, memory, disk I/O
7. **Alerting Status**: Active alerts, history

---

## 🚨 Alerting

### Alert Channels

| Severity | Channels | Example |
|----------|----------|---------|
| Critical | Slack + PagerDuty + Email | Connection exhaustion, service down |
| Warning | Slack + Email | High connections, replication lag |
| Info | Slack | Backup completed |

### Key Alerts

#### Database Alerts
- ⚠️ **HighDatabaseConnections**: > 180 connections for 5m
- 🚨 **DatabaseConnectionExhaustion**: > 90% max_connections
- ⚠️ **ReplicationLag**: > 10 seconds
- 🚨 **CriticalReplicationLag**: > 60 seconds
- ⚠️ **LowCacheHitRatio**: < 95% for 15m
- ⚠️ **LongRunningQueries**: > 5 minutes
- ⚠️ **DatabaseDeadlocks**: Any deadlocks detected

#### Application Alerts
- 🚨 **KeycloakHighResponseTime**: p95 > 2s
- 🚨 **KeycloakHighErrorRate**: > 10 errors/sec
- ⚠️ **KeycloakHighMemoryUsage**: > 90% JVM memory
- 🚨 **FHIRHighResponseTime**: p95 > 5s
- 🚨 **ServiceDown**: Any service unavailable

#### System Alerts
- ⚠️ **HighCPUUsage**: > 85% for 10m
- ⚠️ **HighMemoryUsage**: > 90% for 5m
- ⚠️ **HighIOWait**: > 10% for 5m

### Configure Alerting

**Edit**: `monitoring/alertmanager.yml`

```yaml
receivers:
  - name: 'critical-alerts'
    slack_configs:
      - channel: '#clinivault-critical'
    pagerduty_configs:
      - service_key: ${PAGERDUTY_SERVICE_KEY}
```

---

## 🔒 Network Isolation & Security

### Network Architecture

**Two Networks**:

1. **clinivault-public**: External-facing services
   - Kong Gateway
   - Grafana
   - Frontend

2. **clinivault-private**: Internal services only
   - All databases
   - PgBouncer
   - Sync service
   - Prometheus
   - Redis

### SSL/TLS Configuration

**Enabled Services**:
- PostgreSQL: SSL required for all connections
- Keycloak: HTTPS (production)
- IBM FHIR: HTTPS
- Kong: HTTPS with TLS 1.2+

**Certificate Setup**:
```bash
# Generate self-signed for testing
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/server.key -out ssl/server.crt

# Production: Use Let's Encrypt or corporate CA
certbot certonly --standalone -d auth.clinivault.com
```

### Firewall Rules

```bash
# Allow only necessary ports
ufw allow 443/tcp   # HTTPS
ufw allow 8080/tcp  # Keycloak (should be behind reverse proxy)
ufw deny 5432/tcp   # Block direct DB access
ufw deny 6432/tcp   # Block direct PgBouncer access
```

---

## 🔄 Cross-Project Sync Service

### Purpose

Synchronizes user data from Keycloak to App database for application queries.

### Sync Methods

1. **Real-time** (WebSocket/Kafka): < 1 second lag
2. **Scheduled** (Cron): Every 60 seconds
3. **On-demand** (API): Manual sync via REST

### Synced Data

```
Keycloak (auth.users)  →  App (auth.users)
    ↓
  Analytics (user_events)
```

### Configuration

```yaml
sync-service:
  environment:
    SYNC_INTERVAL: 60          # Seconds
    BATCH_SIZE: 1000           # Records per batch
    ENABLE_REAL_TIME: "true"   # WebSocket sync
    REDIS_URL: redis://redis:6379/0
```

### Monitoring Sync

```bash
# Check sync lag
curl http://localhost:8001/metrics | grep sync_lag_seconds

# Manual sync trigger
curl -X POST http://localhost:8001/sync/trigger
```

---

## 🚀 Deployment

### Prerequisites

1. **System Requirements**:
   - 16 GB RAM minimum (32 GB recommended)
   - 4 CPU cores (8 recommended)
   - 500 GB disk space (SSD)
   - Docker 24.0+
   - Docker Compose 2.20+

2. **External Services**:
   - S3 bucket for backups
   - Slack workspace + webhook
   - PagerDuty account (optional)
   - SMTP server for email alerts

### Step 1: Environment Setup

```bash
# Copy template
cp .env.production.template .env.production

# Edit with actual values
nano .env.production

# CRITICAL: Change ALL passwords!
```

### Step 2: SSL Certificates

```bash
# Production certificates
mkdir -p ssl
cp /path/to/server.crt ssl/
cp /path/to/server.key ssl/
chmod 600 ssl/server.key
```

### Step 3: Initialize Databases

```bash
# Start databases only
docker compose -f docker-compose.production.yml up -d \
  supabase-keycloak-primary \
  supabase-fhir-primary \
  supabase-app-primary \
  supabase-analytics-primary

# Wait for health checks
docker compose ps
```

### Step 4: Start Replicas

```bash
# Start read replicas
docker compose -f docker-compose.production.yml up -d \
  supabase-keycloak-replica \
  supabase-fhir-replica \
  supabase-app-replica
```

### Step 5: Start Connection Poolers

```bash
# Start PgBouncer instances
docker compose -f docker-compose.production.yml up -d \
  pgbouncer-keycloak \
  pgbouncer-fhir \
  pgbouncer-app
```

### Step 6: Start Application Services

```bash
# Start remaining services
docker compose -f docker-compose.production.yml up -d
```

### Step 7: Verify Deployment

```bash
# Check all services are healthy
docker compose ps

# Run health checks
curl http://localhost:8080/health/ready  # Keycloak
curl http://localhost:3001/rest/         # PostgREST
curl http://localhost:8001/health        # Sync service
curl http://localhost:9090/-/healthy     # Prometheus
curl http://localhost:3000/api/health    # Grafana
```

### Step 8: Setup Monitoring

```bash
# Access Grafana
open http://localhost:3000
# Login: admin / ${GRAFANA_PASSWORD}

# Import dashboards from monitoring/grafana-dashboards/

# Test alerts
curl -X POST http://localhost:9093/api/v1/alerts
```

### Step 9: Configure Backups

```bash
# Make scripts executable
chmod +x scripts/*.sh

# Test backup
./scripts/backup-databases.sh

# Add to crontab
crontab -e
# Add: 0 2 * * * /opt/clinivault/scripts/backup-databases.sh
```

---

## 📊 Performance Tuning

### Database Optimization

**Keycloak** (auth-heavy):
```sql
-- Indexes for Keycloak
CREATE INDEX idx_user_entity_email ON keycloak.user_entity(email);
CREATE INDEX idx_user_session_user_id ON keycloak.user_session(user_id);
CREATE INDEX idx_client_session_client ON keycloak.client_session(client_id);
```

**FHIR** (JSONB-heavy):
```sql
-- JSONB GIN indexes
CREATE INDEX idx_patient_resource ON fhir.patient USING gin(resource jsonb_path_ops);
CREATE INDEX idx_observation_resource ON fhir.observation USING gin(resource jsonb_path_ops);

-- Partition large tables
CREATE TABLE fhir.observation_2024 PARTITION OF fhir.observation
FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
```

**Analytics** (OLAP):
```sql
-- Enable parallel query
SET max_parallel_workers_per_gather = 4;
SET max_parallel_workers = 8;

-- Materialized views for common aggregations
CREATE MATERIALIZED VIEW analytics.daily_stats AS
SELECT date_trunc('day', created_at) as day,
       count(*) as total_records
FROM app.events
GROUP BY day;

-- Refresh periodically
REFRESH MATERIALIZED VIEW CONCURRENTLY analytics.daily_stats;
```

### Application Tuning

**Keycloak JVM**:
```bash
JAVA_OPTS_APPEND="-Xms512m -Xmx2g 
  -XX:+UseG1GC 
  -XX:MaxGCPauseMillis=200 
  -XX:+ParallelRefProcEnabled"
```

**IBM FHIR JVM**:
```bash
JAVA_OPTS="-Xms1g -Xmx4g 
  -XX:+UseG1GC 
  -XX:MaxGCPauseMillis=200 
  -XX:+HeapDumpOnOutOfMemoryError 
  -XX:HeapDumpPath=/tmp"
```

---

## 🔍 Troubleshooting

### High Connection Count

```bash
# Check connections per database
docker compose exec supabase-keycloak-primary psql -U postgres -c \
  "SELECT datname, count(*) FROM pg_stat_activity GROUP BY datname;"

# Check PgBouncer pools
docker compose exec pgbouncer-keycloak psql -U postgres -p 6432 -c "SHOW POOLS;"
```

### Replication Lag

```bash
# Check lag on replica
docker compose exec supabase-fhir-replica psql -U postgres -c \
  "SELECT now() - pg_last_xact_replay_timestamp() AS replication_lag;"

# Check replication status on primary
docker compose exec supabase-fhir-primary psql -U postgres -c \
  "SELECT * FROM pg_stat_replication;"
```

### Slow Queries

```bash
# Enable slow query logging
docker compose exec supabase-fhir-primary psql -U postgres -c \
  "ALTER SYSTEM SET log_min_duration_statement = 1000;"  # 1 second

# View slow queries
docker compose exec supabase-fhir-primary psql -U postgres -c \
  "SELECT query, mean_exec_time, calls 
   FROM pg_stat_statements 
   ORDER BY mean_exec_time DESC 
   LIMIT 10;"
```

---

## 📚 Additional Resources

- [PostgreSQL High Availability](https://www.postgresql.org/docs/current/high-availability.html)
- [PgBouncer Documentation](https://www.pgbouncer.org/)
- [Prometheus Best Practices](https://prometheus.io/docs/practices/)
- [Keycloak Performance Tuning](https://www.keycloak.org/high-availability/concepts-memory-and-cpu-sizing)
- [FHIR Server Configuration](https://ibm.github.io/FHIR/)

---

**Version**: 2.0.0 - Production Multi-Project Architecture  
**Status**: ✅ Production Ready with HA, Monitoring, and Backups
