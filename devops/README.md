# CliniVault Docker Compose Setup

This directory contains the Docker Compose configuration for the complete CliniVault stack with SMART-on-FHIR integration, proper database schemas, user isolation, and service orchestration.

## Services

- **supabase-db**: PostgreSQL database with separate schemas (port 5432)
- **keycloak**: Identity and access management with SMART-on-FHIR support (port 8080)
- **ibm-fhir**: IBM FHIR Server for healthcare interoperability (port 9443)
- **fhir-mcp**: FHIR Model Context Protocol server (port 8000)
- **frontend**: React TypeScript UI (port 3000)

## Quick Start

### Option 1: Automated Startup (Recommended)
```bash
./start-stack.sh
```

### Option 2: Manual Startup
```bash
# 1. Start Supabase DB
docker compose up -d supabase-db

# 2. Start Keycloak (with auto-import of clini realm)
docker compose up -d keycloak

# 3. Start IBM FHIR Server
docker compose up -d ibm-fhir

# 4. Start FHIR-MCP
docker compose up -d fhir-mcp

# 5. Start Frontend
docker compose up -d frontend
```

### Stop Services
```bash
./stop-stack.sh
# or
docker compose down
```

## SMART-on-FHIR Integration

CliniVault implements full SMART-on-FHIR standards for secure healthcare data access.

### Keycloak Realm: `clini`

The realm is **automatically imported** on startup with:
- **Clients**: frontend-app, fhir-mcp, ibm-fhir
- **Roles**: doctor, nurse, patient, admin
- **SMART scopes**: launch, patient/*.read, user/*.read, fhirUser
- **Test users**: doctor1, nurse1, patient1, admin

### Test Credentials

| Username  | Password   | Role    |
|-----------|------------|---------|
| doctor1   | doctor123  | doctor  |
| nurse1    | nurse123   | nurse   |
| patient1  | patient123 | patient |
| admin     | admin123   | admin   |

📖 **See [SMART_ON_FHIR_INTEGRATION.md](./SMART_ON_FHIR_INTEGRATION.md) for complete integration guide**

## Database Setup

The system automatically creates:
- **keycloak schema**: Isolated schema for Keycloak data
- **fhir schema**: Isolated schema for FHIR resources
- **keycloak_user**: Database user with access only to keycloak schema
- **fhir_user**: Database user with access only to fhir schema

### Manual Database Access
```bash
# Connect as postgres superuser
docker compose exec supabase-db psql -U postgres

# Connect as keycloak user
docker compose exec supabase-db psql -U keycloak_user -d postgres

# Connect as fhir user
docker compose exec supabase-db psql -U fhir_user -d postgres
```

## Configuration Files

- `.env.keycloak` - Keycloak configuration
- `.env.fhir-main` - IBM FHIR Server configuration
- `.env.fhir-mcp` - FHIR-MCP service configuration
- `init-db.sql` - Database initialization script

## Access Points

- **Frontend**: http://localhost:3000
- **Keycloak Admin**: http://localhost:8080 (admin/admin)
- **IBM FHIR Server**: https://localhost:9443/fhir-server/api/v4
- **FHIR-MCP API**: http://localhost:8000
- **Database**: localhost:5432 (postgres/postgres)

## Health Checks

All services include health checks for proper startup sequencing:
- Database readiness check
- Keycloak availability check
- IBM FHIR Server metadata endpoint check

## Volumes

- `supabase_data`: Persistent PostgreSQL data storage
- `fhir_data`: IBM FHIR Server data and configuration

## Network

All services communicate through the `internal` bridge network with proper service dependencies.

## Security Features

- **Schema Isolation**: Separate schemas for different services
- **User Privilege Separation**: Each service has its own database user
- **Restricted Access**: Users cannot access public schema or other schemas
- **Health Monitoring**: Comprehensive health checks for all services

## Development

### Rebuild Services
```bash
docker compose up --build
```

### View Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f keycloak
```

### Service Status
```bash
docker compose ps
```

## Production Deployment

For production, consider:
1. Using external managed databases
2. Implementing proper TLS certificates
3. Setting up proper backup strategies
4. Using Docker secrets for sensitive data
5. Implementing monitoring and alerting