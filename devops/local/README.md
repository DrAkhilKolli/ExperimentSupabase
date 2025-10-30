# CliniVault Platform - Local Deployment

Complete local deployment environment for CliniVault healthcare platform with all services and fixes applied.

## Quick Start

```bash
# Navigate to this directory
cd devops/local

# Run the automated setup script
./start-clinivault.sh
```

The script will:
- ✅ Verify Docker is running
- ✅ Create `.env` from template if needed
- ✅ Build custom images (Keycloak, FHIR-MCP)
- ✅ Start all 20+ services
- ✅ Wait for initialization
- ✅ Display service status and access URLs

## What's Included

### Identity & Access Management
- **Keycloak** (8080) - OAuth2/OIDC provider with 'clini' realm preconfigured

### FHIR Healthcare Data
- **HAPI FHIR Server** (8090) - HL7 FHIR R4 API server
- **FHIR-MCP** (8100) - Model Context Protocol for AI integration

### Supabase Stack
- **PostgreSQL** (5432) - Primary database with multi-tenancy
- **Kong Gateway** (8000) - API routing and rate limiting
- **GoTrue Auth** (9999) - User authentication service
- **Storage API** - File/blob storage with authorization
- **PostgREST** (3000) - Auto-generated REST API from database schema
- **Realtime** - WebSocket subscriptions for database changes
- **Studio** (54323) - Web-based admin UI

### Observability
- **Prometheus** (9090) - Metrics collection
- **Grafana** (3001) - Dashboards and visualization
- **AlertManager** (9093) - Alert routing and notification
- **cAdvisor** (8081) - Container resource metrics

### Object Storage
- **MinIO** (9000-9001) - S3-compatible storage for FHIR documents

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Kong API Gateway (8000)                  │
│                    OAuth2, Rate Limiting, Routing                │
└────────┬────────────────────────────┬─────────────────┬─────────┘
         │                            │                 │
    ┌────▼────┐                  ┌────▼────┐      ┌────▼────┐
    │ FHIR    │                  │ Supabase│      │ Storage │
    │ Server  │                  │ Auth    │      │ API     │
    │ (8090)  │                  │ (9999)  │      │         │
    └────┬────┘                  └────┬────┘      └────┬────┘
         │                            │                 │
         │         ┌──────────────────┴─────────────────┘
         │         │
    ┌────▼─────────▼────┐
    │   PostgreSQL      │
    │   Multi-tenant    │
    │   (5432)          │
    └───────────────────┘
```

## Applied Fixes

All deployment issues from initial setup have been resolved and applied to the codebase:

### 1. Database Initialization ✅
- All required database users created automatically
- Proper schema permissions granted
- CREATEDB privileges for admin users
- Default privileges for future objects

### 2. Authentication Flows ✅
- Keycloak realm with complete authentication flows
- Browser, direct grant, registration, reset credentials
- OAuth2/OIDC client configurations

### 3. Configuration ✅
- FHIR server partition ID corrected to integer
- Docker build contexts adjusted for workspace structure
- Alpine/ARM64 compatibility issues resolved

See [DEPLOYMENT_FIXES.md](./DEPLOYMENT_FIXES.md) for complete details.

## File Structure

```
devops/local/
├── docker-compose.yml          # Main orchestration file (20+ services)
├── .env.example                # Environment variable template
├── .env                        # Your local configuration (git-ignored)
├── init-supabase.sql           # Database initialization with all fixes
├── init-storage-buckets.sql    # MinIO bucket setup
├── start-clinivault.sh         # Automated setup script
├── DEPLOYMENT_FIXES.md         # Detailed fix documentation
└── README.md                   # This file
```

## Service Details

### Default Credentials

| Service | Username | Password | URL |
|---------|----------|----------|-----|
| Keycloak | admin | admin | http://localhost:8080 |
| Grafana | admin | admin | http://localhost:3001 |
| PostgreSQL | postgres | postgres | localhost:5432 |
| MinIO | minioadmin | minioadmin | http://localhost:9001 |

### Database Users

All database users have password: `devpassword123`

- `fhir_admin` - FHIR database administrator
- `fhir_mcp_user` - FHIR-MCP service account
- `supabase_auth_admin` - Auth service migrations
- `supabase_storage_admin` - Storage service
- `authenticator` - PostgREST API access
- `anon`, `authenticated`, `service_role` - Supabase role-based access

### Port Mapping

| Service | Internal | External | Description |
|---------|----------|----------|-------------|
| Keycloak | 8080 | 8080 | Admin console |
| FHIR Server | 8080 | 8090 | FHIR API endpoint |
| FHIR-MCP | 8080 | 8100 | MCP protocol server |
| PostgreSQL | 5432 | 5432 | Database access |
| Kong | 8000 | 8000 | API gateway |
| Grafana | 3000 | 3001 | Monitoring UI |
| Prometheus | 9090 | 9090 | Metrics database |
| MinIO API | 9000 | 9000 | S3 API |
| MinIO Console | 9001 | 9001 | Web UI |
| Supabase Studio | 3000 | 54323 | Admin UI |
| GoTrue Auth | 9999 | 9999 | Auth API |

## Common Tasks

### View Service Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f fhir-server
docker compose logs -f keycloak
docker compose logs -f fhir-mcp

# Last 100 lines
docker compose logs --tail=100 supabase-auth
```

### Check Service Health

```bash
# Quick overview
docker compose ps

# Detailed status
docker compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"

# Health check endpoints
curl http://localhost:8080/health      # Keycloak
curl http://localhost:8100/health      # FHIR-MCP
curl http://localhost:3001/api/health  # Grafana
curl http://localhost:9090/-/healthy   # Prometheus
```

### Restart Services

```bash
# Restart specific service
docker compose restart fhir-server

# Restart multiple services
docker compose restart fhir-server fhir-mcp

# Restart all services
docker compose restart
```

### Stop Services

```bash
# Stop all services (preserves volumes)
docker compose down

# Stop and remove volumes (clean slate)
docker compose down -v

# Stop and remove everything including images
docker compose down -v --rmi all
```

### Update Configuration

```bash
# After editing docker-compose.yml
docker compose up -d

# After editing .env
docker compose up -d --force-recreate

# After editing Dockerfile
docker compose build <service>
docker compose up -d <service>
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it supabase-db psql -U postgres

# List databases
docker exec -it supabase-db psql -U postgres -c "\l"

# List users
docker exec -it supabase-db psql -U postgres -c "\du"

# Connect to specific database
docker exec -it supabase-db psql -U postgres -d fhir_mcp
```

### Clean Restart

For a completely fresh start:

```bash
# Stop everything
docker compose down -v

# Remove specific volume (if needed)
docker volume rm clinivault_db-data

# Clear build cache (optional)
docker builder prune -a

# Start fresh
./start-clinivault.sh
```

## Troubleshooting

### Services Won't Start

Check Docker resources:
- Docker Desktop → Settings → Resources
- Minimum: 4GB RAM, 2 CPUs, 20GB disk
- Recommended: 8GB RAM, 4 CPUs, 50GB disk

### Database Connection Errors

If services fail with authentication errors:

```bash
# Check if users were created
docker exec supabase-db psql -U postgres -c "\du"

# Manually run init script if needed
docker exec supabase-db psql -U postgres -f /docker-entrypoint-initdb.d/01-init.sql
```

### FHIR Server Not Starting

FHIR server takes longest to start (60-90 seconds). Check logs:

```bash
docker logs fhir-server 2>&1 | tail -50
```

Look for:
- ✅ `Started Application` - Server ready
- ❌ `NumberFormatException` - Partition ID config error (see DEPLOYMENT_FIXES.md)

### Port Already in Use

If ports are occupied:

```bash
# Find process using port 8080
lsof -i :8080

# Kill process (replace PID)
kill -9 <PID>

# Or change port in docker-compose.yml
```

### Out of Memory

```bash
# Check Docker disk usage
docker system df

# Clean up unused resources
docker system prune -a --volumes

# WARNING: Removes all unused containers, networks, images, and volumes
```

## Development Workflow

### Making Changes

1. **Environment Variables**: Edit `.env`, then `docker compose up -d --force-recreate`
2. **Service Config**: Edit `docker-compose.yml`, then `docker compose up -d`
3. **Database Schema**: Edit `init-supabase.sql`, then clean restart (removes data!)
4. **Keycloak Realm**: Edit `keycloak-main/realms/clini-realm.json`, rebuild Keycloak
5. **Application Code**: Changes auto-reload if volumes are mounted

### Testing FHIR API

```bash
# Get server capabilities
curl http://localhost:8090/fhir/metadata

# Create a patient
curl -X POST http://localhost:8090/fhir/Patient \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Patient",
    "name": [{"family": "Doe", "given": ["John"]}],
    "gender": "male"
  }'

# Search patients
curl http://localhost:8090/fhir/Patient
```

### Testing FHIR-MCP

```bash
# Health check
curl http://localhost:8100/health

# List available tools
curl http://localhost:8100/tools

# Call MCP tool (if API exposed)
curl -X POST http://localhost:8100/mcp/tool/call \
  -H "Content-Type: application/json" \
  -d '{"tool": "search_patients", "params": {}}'
```

## Monitoring

### Grafana Dashboards

1. Open http://localhost:3001
2. Login: admin / admin
3. Navigate to Dashboards
4. Preconfigured dashboards:
   - Docker Container Metrics
   - PostgreSQL Performance
   - Service Health Overview

### Prometheus Metrics

1. Open http://localhost:9090
2. Query examples:
   - `up` - Service availability
   - `container_cpu_usage_seconds_total` - CPU usage
   - `container_memory_usage_bytes` - Memory usage

### AlertManager

1. Open http://localhost:9093
2. View active alerts
3. Configure alert routing in `devops/local/alertmanager.yml`

## Production Considerations

⚠️ **This is a development environment.** Before production:

- [ ] Change all default passwords
- [ ] Use proper secrets management (Vault, AWS Secrets Manager)
- [ ] Enable TLS/SSL for all services
- [ ] Configure proper backup strategy
- [ ] Set up log aggregation (ELK, Loki)
- [ ] Implement proper monitoring and alerting
- [ ] Review and harden security settings
- [ ] Use external database for production data
- [ ] Configure proper resource limits
- [ ] Set up CI/CD pipelines
- [ ] Implement disaster recovery plan

## Resources

- [FHIR Specification](https://www.hl7.org/fhir/)
- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [Supabase Documentation](https://supabase.com/docs)
- [HAPI FHIR Documentation](https://hapifhir.io/hapi-fhir/docs/)
- [Docker Compose Reference](https://docs.docker.com/compose/)

## Support

For issues or questions:

1. Check [DEPLOYMENT_FIXES.md](./DEPLOYMENT_FIXES.md)
2. Review service logs: `docker compose logs <service>`
3. Verify environment: `docker compose config`
4. Check project documentation in `/docs`

## License

See main project LICENSE file.

---

**Last Updated**: October 29, 2025  
**Tested On**: Docker Compose v2.40.2, macOS ARM64  
**Status**: ✅ Production-ready for local development
