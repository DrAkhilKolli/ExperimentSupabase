# Environment Variables Reference

This document describes all environment variables used in the CliniVault stack.

## Database Configuration

### Supabase DB (PostgreSQL)
```bash
POSTGRES_DB=postgres              # Database name
POSTGRES_USER=postgres            # Superuser name
POSTGRES_PASSWORD=postgres        # Superuser password
POSTGRES_HOST_AUTH_METHOD=trust   # Authentication method
```

## Keycloak Configuration (.env.keycloak)

### Admin Credentials
```bash
KEYCLOAK_ADMIN=admin              # Admin username
KEYCLOAK_ADMIN_PASSWORD=admin     # Admin password
```

### Database Connection
```bash
KC_DB=postgres                    # Database type
KC_DB_URL=jdbc:postgresql://supabase-db:5432/postgres?currentSchema=keycloak
KC_DB_USERNAME=keycloak_user      # Database user
KC_DB_PASSWORD=secret             # Database password
```

### Server Configuration
```bash
KC_HTTP_ENABLED=true              # Enable HTTP (dev only)
KC_HOSTNAME_STRICT=false          # Disable hostname validation (dev only)
KC_HOSTNAME_STRICT_HTTPS=false    # Disable HTTPS hostname validation (dev only)
KC_LOG_LEVEL=INFO                 # Logging level
```

## IBM FHIR Server Configuration (.env.fhir-main)

### Database Configuration
```bash
FHIR_DB_TYPE=postgres             # Database type
FHIR_DB_HOST=supabase-db          # Database host
FHIR_DB_PORT=5432                 # Database port
FHIR_DB_NAME=postgres             # Database name
FHIR_DB_USER=fhir_user            # Database user
FHIR_DB_PASSWORD=secret           # Database password
```

### Keycloak Integration
```bash
FHIR_KC_URL=http://keycloak:8080  # Keycloak server URL
FHIR_KC_REALM=clini               # Keycloak realm
FHIR_KC_CLIENT_ID=ibm-fhir        # Keycloak client ID
```

### Server Configuration
```bash
FHIR_SERVER_BASE_URL=https://ibm-fhir:9443/fhir-server/api/v4
```

## FHIR-MCP Configuration (.env.fhir-mcp)

### Server Configuration
```bash
PORT=8000                         # Server port
LOG_LEVEL=INFO                    # Logging level
```

### Database Connection
```bash
DATABASE_URL=postgresql://postgres:postgres@supabase-db:5432/postgres
FHIR_SCHEMA=fhir                  # FHIR schema name
```

### External Services
```bash
KEYCLOAK_URL=http://keycloak:8080 # Keycloak server URL
IBM_FHIR_URL=https://ibm-fhir:9443/fhir-server/api/v4  # IBM FHIR server URL
```

## Frontend Configuration

### API Endpoints
```bash
REACT_APP_API_URL=http://localhost:8000        # FHIR-MCP API URL
REACT_APP_KEYCLOAK_URL=http://localhost:8080   # Keycloak URL
REACT_APP_FHIR_URL=https://localhost:9443      # IBM FHIR URL
```

## Database Users and Schemas

### Schemas
- `keycloak`: Isolated schema for Keycloak data
- `fhir`: Isolated schema for FHIR resources
- `public`: Default schema (restricted access for service users)

### Users
- `postgres`: Superuser with full access
- `keycloak_user`: Limited to keycloak schema
- `fhir_user`: Limited to fhir schema

### Privileges
```sql
-- Keycloak user privileges
GRANT USAGE, CREATE ON SCHEMA keycloak TO keycloak_user;
ALTER ROLE keycloak_user SET search_path TO keycloak;

-- FHIR user privileges
GRANT USAGE, CREATE ON SCHEMA fhir TO fhir_user;
ALTER ROLE fhir_user SET search_path TO fhir;

-- Restrict public schema access
REVOKE ALL ON SCHEMA public FROM keycloak_user, fhir_user;
GRANT USAGE ON SCHEMA public TO keycloak_user, fhir_user;
```

## Production Considerations

### Security
- Use strong passwords
- Enable TLS/HTTPS
- Use Docker secrets for sensitive data
- Implement proper network policies

### Performance
- Tune database parameters
- Configure connection pooling
- Implement caching strategies
- Monitor resource usage

### Backup
- Regular database backups
- Volume snapshots
- Configuration backups
- Disaster recovery planning