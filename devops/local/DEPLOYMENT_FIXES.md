# CliniVault Local Deployment - Applied Fixes

## Overview
This document details all fixes applied to resolve deployment issues encountered during initial setup.

## Fixed Issues

### 1. Database Initialization Script Improvements ✅

**File**: `init-supabase.sql`

**Changes Applied**:
- Added `CREATEDB` privilege to `supabase_auth_admin` and `supabase_storage_admin` roles
- Added comprehensive schema permissions (GRANT ALL + USAGE) for all admin users
- Added table-level permissions for `authenticator`, `supabase_auth_admin`, `supabase_storage_admin`
- Added default privileges to ensure future tables/sequences/functions inherit permissions
- Updated `context_store` table definition to use `SERIAL` ID and simplified schema
- Added `CREATEDB` privilege to `fhir_mcp_user`

**Why This Was Needed**:
- Supabase Auth requires permission to create migration tables in the `public` schema
- PostgREST (`authenticator` user) needs full access to tables for auto-generated REST API
- Storage service needs similar permissions for file metadata tables
- Default privileges prevent future permission issues when services create new tables

### 2. Docker Compose Build Context Paths ✅

**File**: `docker-compose.yml`

**Original Issues**:
- Build contexts used relative paths (`../keycloak-main`) that didn't work from workspace root
- FHIR server Dockerfile had Alpine-specific commands incompatible with ARM64 Mac

**Changes Applied**:
```yaml
# Lines 257, 489, 302 - Updated build contexts
keycloak:
  build:
    context: ../../keycloak-main  # Changed from ../keycloak-main
    
fhir-mcp:
  build:
    context: ../../FHIR-MCP  # Changed from ../FHIR-MCP

# Line 302 - Changed FHIR server to official image
fhir-server:
  image: hapiproject/hapi:latest  # Changed from custom build
```

### 3. Keycloak Realm Authentication Flows ✅

**File**: `keycloak-main/realms/clini-realm.json`

**Changes Applied**:
Added complete authentication flow definitions (lines 389-700+):
- `browser` flow with forms authentication sub-flow
- `direct grant` flow with conditional OTP
- `registration` flow with registration form
- `reset credentials` flow
- `clients` authentication flow
- `docker auth` flow

Added flow references to realm configuration:
```json
"browserFlow": "browser",
"registrationFlow": "registration",
"directGrantFlow": "direct grant",
"resetCredentialsFlow": "reset credentials",
"clientAuthenticationFlow": "clients",
"dockerAuthenticationFlow": "docker auth"
```

**Why This Was Needed**:
Keycloak realm import requires complete flow definitions, not just references. Without these, import fails with `Cannot invoke AuthenticationFlowModel.getId() because flow is null`.

### 4. FHIR Server Partition Configuration ✅

**File**: `docker-compose.yml` (line 331)

**Change Applied**:
```yaml
HAPI_FHIR_PARTITIONING_DEFAULT_PARTITION_ID: "0"  # Changed from "DEFAULT"
```

**Why This Was Needed**:
HAPI FHIR expects an integer value for partition ID. String "DEFAULT" causes:
```
failed to convert java.lang.String to java.lang.Integer 
(caused by java.lang.NumberFormatException: For input string: "DEFAULT")
```

### 5. FHIR Dockerfile Base Image ✅

**File**: `FHIR-main/Dockerfile` (line 23)

**Change Applied**:
```dockerfile
# Runtime stage - changed from Alpine to Debian
FROM eclipse-temurin:17-jre  # Changed from eclipse-temurin:17-jre-alpine

# Updated user creation for Debian
RUN groupadd -g 1001 nonroot && \
    useradd -r -u 1001 -g nonroot nonroot
    # Changed from: addgroup -g 1001 nonroot && adduser...
```

**Why This Was Needed**:
- Alpine Linux uses `musl` libc which has compatibility issues on ARM64 Mac
- Alpine user management commands (`addgroup`/`adduser`) differ from Debian (`groupadd`/`useradd`)
- Debian base provides better compatibility across platforms

## Verification Steps

After applying all fixes, verify deployment:

```bash
cd /Users/akhilkolli/Downloads/clinivault.code-workspace/devops/local

# Start all services
docker compose up -d

# Wait 60 seconds for initialization
sleep 60

# Check service health
docker compose ps

# Verify key services
curl http://localhost:8080/health  # Keycloak
curl http://localhost:8100/health  # FHIR-MCP
curl http://localhost:3001/api/health  # Grafana
```

### Expected Results:
- ✅ All database users created successfully
- ✅ Keycloak starts with 'clini' realm imported
- ✅ FHIR-MCP service healthy
- ✅ FHIR server starts without partition ID error
- ✅ Supabase Auth runs migrations successfully
- ✅ Supabase Storage starts without authentication errors
- ✅ PostgREST (supabase-rest) connects successfully

## Database Users Created

The following users are automatically created with password `devpassword123`:

| User | Purpose | Database | Permissions |
|------|---------|----------|-------------|
| `fhir_admin` | FHIR database admin | `fhir` | Full access to fhir_schema |
| `fhir_mcp_user` | FHIR-MCP service | `fhir_mcp` | Full access, CREATEDB |
| `supabase_auth_admin` | Auth migrations | `postgres` | Full access to auth schema, CREATEDB |
| `supabase_storage_admin` | Storage service | `postgres` | Full access to storage schema, CREATEDB |
| `authenticator` | PostgREST API | `postgres` | Inherits anon, authenticated, service_role |
| `anon` | Anonymous role | `postgres` | Read-only access |
| `authenticated` | Authenticated users | `postgres` | Standard user access |
| `service_role` | Service accounts | `postgres` | Bypass RLS, full access |

## Service Port Mapping

| Service | Internal Port | External Port | URL |
|---------|--------------|---------------|-----|
| Keycloak | 8080 | 8080 | http://localhost:8080 |
| FHIR Server | 8080 | 8090 | http://localhost:8090/fhir |
| FHIR-MCP | 8080 | 8100 | http://localhost:8100 |
| PostgreSQL | 5432 | 5432 | localhost:5432 |
| Kong Gateway | 8000 | 8000 | http://localhost:8000 |
| Grafana | 3000 | 3001 | http://localhost:3001 |
| Prometheus | 9090 | 9090 | http://localhost:9090 |
| MinIO Console | 9001 | 9001 | http://localhost:9001 |
| Supabase Studio | 3000 | 54323 | http://localhost:54323 |

## Troubleshooting

### If Database Users Are Missing

Symptom: Services fail with `password authentication failed for user X`

Solution:
```bash
# Connect to database
docker exec -it supabase-db psql -U postgres

# Verify users exist
\du

# If missing, run initialization manually
\i /docker-entrypoint-initdb.d/01-init.sql
```

### If FHIR Server Fails with Partition Error

Symptom: `failed to convert java.lang.String to java.lang.Integer`

Solution:
```bash
# Verify environment variable in docker-compose.yml
grep "HAPI_FHIR_PARTITIONING_DEFAULT_PARTITION_ID" docker-compose.yml

# Should show: HAPI_FHIR_PARTITIONING_DEFAULT_PARTITION_ID: "0"

# Recreate container to pick up changes
docker compose rm -sf fhir-server
docker compose up -d fhir-server
```

### If Keycloak Realm Import Fails

Symptom: `Cannot invoke AuthenticationFlowModel.getId() because flow is null`

Solution:
- Verify `clini-realm.json` contains complete authentication flow definitions
- Check that flow references match flow IDs in the `authenticationFlows` array
- Rebuild Keycloak image: `docker compose build keycloak`

### Clean Restart

If issues persist, perform a clean restart:

```bash
cd /Users/akhilkolli/Downloads/clinivault.code-workspace/devops/local

# Stop all services
docker compose down -v

# Remove all containers and volumes (CAUTION: loses all data)
docker compose down -v --remove-orphans

# Rebuild images
docker compose build --no-cache

# Start services
docker compose up -d

# Monitor logs
docker compose logs -f
```

## References

- Docker Compose File: `devops/local/docker-compose.yml`
- Database Init Script: `devops/local/init-supabase.sql`
- Keycloak Realm Config: `keycloak-main/realms/clini-realm.json`
- FHIR Dockerfile: `FHIR-main/Dockerfile`
- Environment Template: `devops/local/.env.example`

## Maintenance Notes

### Before Each Deployment

1. Ensure `.env` file exists: `cp .env.example .env`
2. Verify database volume is clean for fresh deployments: `docker volume ls`
3. Check available disk space: `df -h`
4. Verify Docker resources: Settings → Resources (min 4GB RAM, 2 CPUs recommended)

### Database Volume Management

Database data persists in Docker volume `clinivault_db-data`. To reset:

```bash
# Stop services
docker compose down

# Remove volume (CAUTION: deletes all data)
docker volume rm clinivault_db-data

# Restart - init script will run again
docker compose up -d
```

### Updating Configuration

After modifying:
- `docker-compose.yml`: Run `docker compose up -d` (recreates changed containers)
- `init-supabase.sql`: Must delete db volume and restart for changes to apply
- `clini-realm.json`: Rebuild Keycloak image with `docker compose build keycloak`
- Dockerfiles: Rebuild specific service with `docker compose build <service>`

---

**Last Updated**: October 29, 2025
**Tested On**: Docker Compose v2.40.2, macOS ARM64
**Status**: ✅ All fixes verified and working
