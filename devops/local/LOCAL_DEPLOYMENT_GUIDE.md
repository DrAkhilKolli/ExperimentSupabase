# CliniVault Local Development Deployment Guide

## Overview

This guide covers setting up the CliniVault platform for local development using Docker Compose. This setup is optimized for rapid development and testing, not for production use.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Configuration](#configuration)
- [Starting Services](#starting-services)
- [Accessing Services](#accessing-services)
- [Development Workflow](#development-workflow)
- [Troubleshooting](#troubleshooting)
- [Cleanup](#cleanup)

## Prerequisites

### Required Software

- **Docker Desktop** (v20.10+)
  - Download: https://www.docker.com/products/docker-desktop
  - RAM: Minimum 8GB allocated to Docker
  - Storage: 50GB free space

- **Docker Compose** (v2.0+)
  - Included with Docker Desktop
  - Verify: `docker-compose --version`

- **Git**
  - For cloning the repository
  - Download: https://git-scm.com/downloads

### Optional Tools

- **curl** or **Postman** - For API testing
- **psql** - PostgreSQL client for database inspection
- **VS Code** - Recommended IDE with Docker extension

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/DrAkhilKolli/clinivault-platform.git
cd clinivault-platform
```

### 2. Navigate to Local DevOps Directory

```bash
cd devops/local
```

### 3. Copy Environment Template

```bash
cp .env.example .env
```

### 4. Start All Services

```bash
docker-compose up -d
```

### 5. Verify Services

```bash
docker-compose ps
```

All services should show status as "healthy" or "running".

### 6. Access Services

- **Supabase Studio**: http://localhost:54323
- **Keycloak Admin**: http://localhost:8080
- **FHIR Server**: http://localhost:8090/fhir
- **FHIR-MCP API**: http://localhost:8100/api/v1
- **MinIO Console**: http://localhost:9001
- **Grafana**: http://localhost:3001
- **Prometheus**: http://localhost:9090

## Architecture

### Service Stack (7 Layers)

```
┌─────────────────────────────────────────────┐
│  Layer 7: Monitoring (Prometheus, Grafana) │
├─────────────────────────────────────────────┤
│  Layer 6: FHIR-MCP (Model Context Protocol)│
├─────────────────────────────────────────────┤
│  Layer 5: Edge Functions                    │
├─────────────────────────────────────────────┤
│  Layer 4: Auth Integration (Keycloak SSO)   │
├─────────────────────────────────────────────┤
│  Layer 3: FHIR Server (HAPI FHIR)          │
├─────────────────────────────────────────────┤
│  Layer 2: Keycloak (Identity Management)    │
├─────────────────────────────────────────────┤
│  Layer 1: Supabase Core (Database, Storage) │
└─────────────────────────────────────────────┘
```

### Key Components

1. **Supabase Core**
   - PostgreSQL database
   - Kong API Gateway
   - PostgREST (Auto REST API)
   - Realtime WebSocket
   - Storage API
   - Auth Service (GoTrue)
   - Studio (Admin UI)

2. **Keycloak**
   - Identity & Access Management
   - OAuth2/OIDC provider
   - User federation
   - Custom CliniVault theme
   - Auto-import realm configuration

3. **FHIR Server**
   - Custom HAPI FHIR build
   - PostgreSQL backend
   - Keycloak OAuth2 integration
   - FHIR R4 API

4. **FHIR-MCP**
   - Model Context Protocol server
   - FHIR resource management
   - Clinical Decision Support
   - Bulk operations
   - Terminology services

5. **Storage**
   - MinIO (S3-compatible)
   - Local file storage
   - Multi-bucket setup

6. **Monitoring**
   - Prometheus (metrics collection)
   - Grafana (visualization)
   - Alertmanager (notifications)
   - Node Exporter (host metrics)
   - cAdvisor (container metrics)
   - PostgreSQL Exporter (DB metrics)

## Configuration

### Environment Variables

Edit `devops/local/.env` to customize:

```bash
# Database
POSTGRES_PASSWORD=devpassword123

# Keycloak
KEYCLOAK_ADMIN=admin
KEYCLOAK_ADMIN_PASSWORD=admin

# JWT Secrets
JWT_SECRET=super-secret-jwt-token-with-at-least-32-characters-long

# Supabase Keys (Development Only)
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin

# Monitoring
GRAFANA_ADMIN_PASSWORD=admin
```

### Custom Configuration Files

Located in `devops/local/`:

- `kong.yml` - API Gateway routes
- `prometheus.yml` - Metrics scraping config
- `alert_rules.yml` - Alerting rules
- `alertmanager.yml` - Alert routing
- `grafana/` - Dashboard definitions
- `fhir-config/application.yml` - FHIR server config
- `keycloak-config/` - Realm configurations
- `functions/` - Edge function code
- `init-supabase.sql` - Database initialization

## Starting Services

### Start All Services

```bash
cd devops/local
docker-compose up -d
```

### Start Specific Services

```bash
# Start only Supabase core
docker-compose up -d supabase-db supabase-kong supabase-rest supabase-storage

# Start FHIR stack
docker-compose up -d supabase-db keycloak fhir-server fhir-mcp
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f fhir-server

# Last 100 lines
docker-compose logs --tail=100 fhir-mcp
```

### Check Service Health

```bash
# Service status
docker-compose ps

# Detailed health checks
docker-compose ps --format json | jq '.[] | {name: .Name, status: .Status, health: .Health}'
```

## Accessing Services

### Supabase Studio

**URL**: http://localhost:54323

**Purpose**: Database management, table editor, SQL runner

**Default Credentials**: N/A (auto-connected)

**Features**:
- Visual table editor
- SQL query runner
- API documentation
- Real-time subscriptions
- Storage browser

### Keycloak Admin Console

**URL**: http://localhost:8080

**Username**: `admin`
**Password**: `admin` (from .env)

**Key Tasks**:
- User management
- Client configuration
- Realm settings
- Identity provider setup

**Pre-configured Realm**: `clini`
- Location: `devops/local/keycloak-config/clini-realm.json`
- Auto-imported on startup

### FHIR Server

**Base URL**: http://localhost:8090/fhir

**Endpoints**:
- Metadata: `GET /fhir/metadata`
- Patient Search: `GET /fhir/Patient?name=Smith`
- Create Resource: `POST /fhir/Patient`

**Authentication**: OAuth2 Bearer token (from Keycloak)

**Test Request**:
```bash
# Get metadata (no auth required)
curl http://localhost:8090/fhir/metadata

# Get access token
curl -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=password" \
  -d "client_id=fhir-server" \
  -d "client_secret=yv7xjF0jcJ8qnjdRZqgQ0HkxD3VOVsAN" \
  -d "username=admin" \
  -d "password=admin"

# Use token to access FHIR
curl http://localhost:8090/fhir/Patient \
  -H "Authorization: Bearer <token>"
```

### FHIR-MCP Server

**Base URL**: http://localhost:8100/api/v1

**Endpoints**:
- Health: `GET /api/v1/health`
- Resources: `GET /api/v1/resources`
- Context: `GET /api/v1/context`
- API Docs: http://localhost:8100/docs

**Features**:
- FHIR resource CRUD
- Context management
- Bulk operations
- Clinical Decision Support
- Terminology services

### MinIO Console

**URL**: http://localhost:9001

**Username**: `minioadmin`
**Password**: `minioadmin`

**Buckets**:
- `clinivault-storage` - Main storage
- `fhir-server` - FHIR attachments
- `fhir-mcp` - Bulk export/import
- `frontend-app` - UI assets
- `ai-agent` - AI model artifacts

### Grafana

**URL**: http://localhost:3001

**Username**: `admin`
**Password**: `admin`

**Pre-configured Dashboards**:
- CliniVault Overview
- FHIR Server Metrics
- Database Performance
- Container Resource Usage

### Prometheus

**URL**: http://localhost:9090

**Key Metrics**:
- `fhir_server_requests_total` - FHIR API requests
- `keycloak_logins_total` - Authentication events
- `postgres_connections_active` - Database connections
- `container_memory_usage_bytes` - Memory usage

## Development Workflow

### Code Changes

#### FHIR Server Changes

```bash
# Make changes to FHIR-main/
cd FHIR-main
# Edit Java source files

# Rebuild and restart
cd ../devops/local
docker-compose build fhir-server
docker-compose up -d fhir-server

# Watch logs
docker-compose logs -f fhir-server
```

#### Keycloak Changes

```bash
# Update theme or realm config
cd keycloak-main/themes/clinivault/

# Rebuild and restart
cd ../../devops/local
docker-compose build keycloak
docker-compose up -d keycloak
```

#### FHIR-MCP Changes

```bash
# Make changes to FHIR-MCP/
cd FHIR-MCP
# Edit Python source files

# Rebuild and restart
cd ../devops/local
docker-compose build fhir-mcp
docker-compose up -d fhir-mcp

# Watch logs
docker-compose logs -f fhir-mcp
```

### Database Access

#### Using psql

```bash
# Connect to Supabase PostgreSQL
docker-compose exec supabase-db psql -U postgres -d postgres

# Common queries
\l              # List databases
\c fhir         # Connect to FHIR database
\dt             # List tables
SELECT * FROM hfj_resource LIMIT 10;
```

#### Using Database Tools

Connect with:
- **Host**: localhost
- **Port**: 5432
- **User**: postgres
- **Password**: devpassword123
- **Databases**: postgres, fhir, keycloak, fhir_mcp

### Running Tests

```bash
# FHIR-MCP tests
docker-compose exec fhir-mcp pytest tests/ -v

# With coverage
docker-compose exec fhir-mcp pytest tests/ --cov=src/fhir_mcp --cov-report=html
```

### Resetting Data

```bash
# Stop all services
docker-compose down

# Remove volumes (DELETES ALL DATA)
docker-compose down -v

# Restart fresh
docker-compose up -d
```

### Viewing Metrics

```bash
# FHIR Server metrics
curl http://localhost:8090/actuator/prometheus

# FHIR-MCP metrics
curl http://localhost:8100/metrics
```

## Troubleshooting

### Service Won't Start

**Check logs**:
```bash
docker-compose logs <service-name>
```

**Common issues**:
- Port already in use
- Insufficient Docker resources
- Database not ready

**Solutions**:
```bash
# Check ports
lsof -i :8080
netstat -an | grep LISTEN

# Increase Docker resources
# Docker Desktop → Settings → Resources → Memory: 8GB+

# Wait for dependencies
docker-compose up supabase-db
# Wait 30 seconds
docker-compose up keycloak fhir-server
```

### Database Connection Errors

**Symptoms**: "Connection refused" or "password authentication failed"

**Solutions**:
```bash
# Verify database is running
docker-compose ps supabase-db

# Check database logs
docker-compose logs supabase-db

# Verify credentials in .env
grep POSTGRES .env

# Restart database
docker-compose restart supabase-db
```

### Out of Memory

**Symptoms**: Services crashing, slow performance

**Solutions**:
```bash
# Check Docker resource usage
docker stats

# Increase Docker Desktop memory
# Settings → Resources → Memory: 8GB minimum

# Reduce running services
docker-compose stop monitoring grafana prometheus
```

### Keycloak Not Importing Realm

**Symptoms**: Missing clients, users, or roles

**Solutions**:
```bash
# Verify realm file exists
ls -l devops/local/keycloak-config/clini-realm.json

# Check Keycloak logs
docker-compose logs keycloak | grep "realm"

# Manual import
docker-compose exec keycloak /opt/keycloak/bin/kc.sh import \
  --file /opt/keycloak/data/import/clini-realm.json
```

### FHIR Server 401 Unauthorized

**Symptoms**: "Invalid token" or "Unauthorized"

**Solutions**:
```bash
# Verify Keycloak is running
docker-compose ps keycloak

# Get new token
curl -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "grant_type=client_credentials" \
  -d "client_id=fhir-server" \
  -d "client_secret=yv7xjF0jcJ8qnjdRZqgQ0HkxD3VOVsAN"

# Check FHIR server OAuth config
docker-compose logs fhir-server | grep -i oauth
```

### MinIO Bucket Not Found

**Symptoms**: "NoSuchBucket" errors

**Solutions**:
```bash
# Verify MinIO is running
docker-compose ps minio

# Check minio-setup logs
docker-compose logs minio-setup

# Manually create buckets
docker-compose exec minio mc alias set local http://localhost:9000 minioadmin minioadmin
docker-compose exec minio mc mb local/clinivault-storage
```

### Services Not Healthy

**Check health status**:
```bash
docker-compose ps
docker inspect <container-id> | jq '.[0].State.Health'
```

**Common causes**:
- Service still starting (wait 2-3 minutes)
- Dependency not ready
- Configuration error

**Solutions**:
```bash
# Restart unhealthy service
docker-compose restart <service-name>

# Check dependency order
docker-compose up -d supabase-db
sleep 30
docker-compose up -d keycloak
sleep 30
docker-compose up -d fhir-server
```

## Cleanup

### Stop Services

```bash
# Stop all services (keeps data)
docker-compose down

# Stop and remove volumes (DELETES DATA)
docker-compose down -v

# Stop and remove images
docker-compose down --rmi all
```

### Prune Docker

```bash
# Remove unused containers
docker container prune

# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a --volumes
```

### Free Space

```bash
# Check Docker disk usage
docker system df

# Remove old logs
docker-compose exec fhir-server rm -rf /app/logs/*
docker-compose exec fhir-mcp rm -rf /var/log/fhir-mcp/*
```

## Performance Tips

### 1. Allocate More Resources

Docker Desktop → Settings → Resources:
- **CPUs**: 4+ cores
- **Memory**: 8GB+ RAM
- **Swap**: 2GB
- **Disk**: 100GB+

### 2. Use Docker BuildKit

```bash
export DOCKER_BUILDKIT=1
docker-compose build --parallel
```

### 3. Cache Maven Dependencies

Create `~/.m2` volume mount for FHIR server to cache Maven artifacts.

### 4. Optimize Database

```bash
# Increase PostgreSQL shared_buffers
docker-compose exec supabase-db psql -U postgres -c \
  "ALTER SYSTEM SET shared_buffers = '2GB';"
docker-compose restart supabase-db
```

### 5. Disable Unnecessary Services

Comment out in `docker-compose.yml`:
- Monitoring stack (if not needed)
- Edge functions (if not using)
- Realtime (if not using WebSockets)

## Best Practices

1. **Always use `.env` file** - Never commit secrets to Git
2. **Check service health** - Wait for dependencies before starting dependent services
3. **Review logs regularly** - Catch errors early
4. **Backup data** - Export important data before cleanup
5. **Keep images updated** - Pull latest images regularly
6. **Monitor resources** - Use `docker stats` to watch usage
7. **Use named volumes** - Easier to manage than anonymous volumes

## Next Steps

- [Cloud Deployment Guide](../cloud/CLOUD_DEPLOYMENT_GUIDE.md) - Production deployment to AWS EKS
- [API Documentation](../../docs/API.md) - Complete API reference
- [Development Guide](../../docs/DEVELOPMENT.md) - Contributing to the project

## Support

- **Issues**: https://github.com/DrAkhilKolli/clinivault-platform/issues
- **Discussions**: https://github.com/DrAkhilKolli/clinivault-platform/discussions
- **Email**: support@clinivault.com
