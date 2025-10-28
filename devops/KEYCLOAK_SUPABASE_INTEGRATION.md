# Keycloak-Supabase Full Integration Guide

## Overview

This guide explains how Keycloak completely replaces Supabase Auth while using Supabase Postgres for storage and user management.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     CLINIVAULT STACK                         │
└─────────────────────────────────────────────────────────────┘

┌───────────────┐     ┌──────────────────┐     ┌──────────────┐
│   Frontend    │────▶│    Keycloak      │────▶│  Supabase    │
│  (React/TS)   │     │  (Auth Provider) │     │  Postgres    │
└───────────────┘     └──────────────────┘     └──────────────┘
                              │                        │
                              │                        │
                              ▼                        ▼
                      ┌──────────────┐         ┌──────────────┐
                      │   keycloak   │         │    auth      │
                      │    schema    │         │   schema     │
                      │              │         │  (synced     │
                      │ • Users      │◀────────│   users)     │
                      │ • Roles      │         │              │
                      │ • Sessions   │         │ • auth.users │
                      │ • Realms     │         │ • identities │
                      └──────────────┘         │ • sessions   │
                                               └──────────────┘
```

## Key Components

### 1. Keycloak (Source of Truth)
- **Role**: Primary authentication and authorization provider
- **Storage**: Uses Supabase Postgres (`keycloak` schema)
- **Responsibilities**:
  - User authentication (login/logout)
  - JWT token issuance
  - Role and permission management
  - OAuth2/OIDC flows
  - User registration and updates

### 2. Supabase Postgres
- **Role**: Unified data store
- **Schemas**:
  - `keycloak`: Keycloak's internal tables
  - `auth`: Mirrored user data for application use
  - `public`: Application data with RLS policies
  - `fhir`: FHIR resources
  - `mcp`: FHIR-MCP data

### 3. Keycloak-Sync Service
- **Role**: Synchronizes Keycloak users to Supabase `auth.users`
- **Type**: FastAPI microservice
- **Endpoints**:
  - `POST /webhook/keycloak/user-register`
  - `POST /webhook/keycloak/user-update`
  - `POST /webhook/keycloak/user-delete`
  - `POST /sync/user/{keycloak_user_id}`

### 4. PostgREST
- **Role**: REST API for database with RLS enforcement
- **JWT Validation**: Verifies Keycloak tokens
- **RLS**: Enforces policies based on JWT claims

## Data Flow

### User Registration

```
1. User registers → Keycloak
2. Keycloak stores user → keycloak schema
3. Keycloak triggers webhook → Keycloak-Sync Service
4. Sync Service calls → auth.handle_keycloak_register()
5. User created in → auth.users table
6. Identity record created → auth.identities table
```

### User Authentication

```
1. User logs in → Keycloak
2. Keycloak validates credentials → keycloak schema
3. Keycloak issues JWT → Contains user_id, email, roles
4. Frontend receives token → Stores in memory
5. Frontend makes API call → Includes Bearer token
6. PostgREST validates JWT → Checks signature via JWKS
7. PostgREST sets claims → request.jwt.claim.*
8. RLS policies evaluate → Based on auth.user_roles()
9. Data returned → Filtered by RLS
```

### User Update

```
1. Admin updates user → Keycloak Admin UI
2. Keycloak updates data → keycloak schema
3. Keycloak triggers webhook → Keycloak-Sync Service
4. Sync Service calls → auth.handle_keycloak_update()
5. User updated in → auth.users table
6. Roles synchronized → keycloak_roles array updated
```

## Database Schema Integration

### Keycloak Tables (in `keycloak` schema)
Managed by Keycloak automatically:
- `user_entity`
- `credential`
- `user_role_mapping`
- `keycloak_role`
- `realm`
- And 80+ other Keycloak tables

### Supabase Auth Tables (in `auth` schema)

#### `auth.users`
Mirror of Keycloak users for application use:

```sql
CREATE TABLE auth.users (
  id uuid PRIMARY KEY,                    -- UUID generated for each user
  email text UNIQUE,                      -- User email
  email_confirmed_at timestamptz,         -- Email verification timestamp
  last_sign_in_at timestamptz,            -- Last login time
  raw_user_meta_data jsonb,               -- User profile data
  raw_app_meta_data jsonb,                -- Application metadata
  keycloak_user_id text UNIQUE NOT NULL,  -- Keycloak user ID (source of truth)
  keycloak_username text,                 -- Keycloak username
  keycloak_roles text[],                  -- Array of roles from Keycloak
  keycloak_attributes jsonb,              -- Custom attributes
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);
```

#### `auth.identities`
Tracks external identity providers (Keycloak):

```sql
CREATE TABLE auth.identities (
  id text NOT NULL,                    -- Keycloak user ID
  user_id uuid NOT NULL REFERENCES auth.users(id),
  identity_data jsonb NOT NULL,        -- JWT claims and user data
  provider text NOT NULL,              -- Always 'keycloak'
  created_at timestamptz DEFAULT now()
);
```

#### `auth.sessions`
Tracks user sessions for audit:

```sql
CREATE TABLE auth.sessions (
  id uuid PRIMARY KEY,
  user_id uuid REFERENCES auth.users(id),
  not_after timestamptz,               -- Token expiration
  user_agent text,
  ip inet,
  keycloak_session_id text
);
```

## Synchronization Functions

### 1. `auth.sync_keycloak_user()`
Syncs a Keycloak user to `auth.users`:

```sql
SELECT auth.sync_keycloak_user(
  'keycloak-user-id-123',
  'user@example.com',
  'username',
  'John',
  'Doe',
  true,                              -- email_verified
  ARRAY['doctor', 'admin'],          -- roles
  '{"department": "cardiology"}'::jsonb
);
```

### 2. `auth.sync_user_from_jwt()`
Automatically syncs user from JWT claims (called by PostgREST):

```sql
-- Called automatically when JWT is present
SELECT auth.sync_user_from_jwt();
```

### 3. `auth.current_user()`
Get current authenticated user:

```sql
-- In RLS policy or query
SELECT * FROM auth.current_user();
```

## RLS Integration

RLS policies use JWT claims via helper functions:

```sql
-- Example: Doctors can view all patients
CREATE POLICY "doctors_view_patients" 
ON public.patients
FOR SELECT
USING (
  'doctor' = ANY(auth.user_roles())
);

-- Example: Patients can view their own data
CREATE POLICY "patients_view_own_data" 
ON public.patients
FOR SELECT
USING (
  'patient' = ANY(auth.user_roles()) 
  AND user_id = auth.user_id()
);
```

## Configuration

### 1. Keycloak Configuration

**Database Connection** (`.env.keycloak`):
```bash
KC_DB=postgres
KC_DB_URL=jdbc:postgresql://supabase-db:5432/postgres?currentSchema=keycloak
KC_DB_USERNAME=keycloak_user
KC_DB_PASSWORD=secret
KC_DB_SCHEMA=keycloak
```

**Realm Configuration**:
- Must include `roles` client scope with `realm_access.roles` mapper
- JWT must include `realm_access.roles` claim
- Token lifetime configured appropriately

### 2. PostgREST Configuration

```bash
PGRST_DB_URI=postgresql://authenticator:authenticator_password@supabase-db:5432/postgres
PGRST_JWT_SECRET=<keycloak-realm-public-key>
PGRST_DB_ANON_ROLE=anon
```

**Get Keycloak Public Key**:
```bash
curl http://localhost:8080/realms/clini | jq -r '.public_key'
```

### 3. Keycloak-Sync Service Configuration

```bash
DATABASE_URL=postgresql://postgres:postgres@supabase-db:5432/postgres
KEYCLOAK_WEBHOOK_SECRET=your-webhook-secret
PORT=8001
```

## Setting Up Webhooks

### Option 1: Keycloak Event Listener SPI (Recommended)

Create a custom Keycloak event listener that calls the sync service:

```java
// Custom Keycloak Event Listener
@Override
public void onEvent(Event event) {
    if (event.getType() == EventType.REGISTER) {
        httpClient.post("http://keycloak-sync:8001/webhook/keycloak/user-register")
            .header("Authorization", "Bearer " + webhookSecret)
            .body(buildUserPayload(event))
            .send();
    }
}
```

### Option 2: Manual Sync API

Use the sync service API directly:

```bash
# Sync individual user
curl -X POST http://localhost:8001/sync/user/keycloak-user-id \
  -H "Authorization: Bearer your-webhook-secret" \
  -H "Content-Type: application/json" \
  -d '{
    "userId": "keycloak-user-id",
    "email": "user@example.com",
    "username": "username",
    "firstName": "John",
    "lastName": "Doe",
    "emailVerified": true,
    "roles": ["doctor", "admin"]
  }'
```

### Option 3: Periodic Sync Job

Schedule a cron job to sync all users:

```bash
# Add to crontab
0 */4 * * * /app/scripts/sync-keycloak-users.sh
```

## API Usage Examples

### Frontend: Get User Data

```typescript
// Using PostgREST with Keycloak token
const token = keycloak.token;

const response = await fetch('http://localhost:3001/rest/patients', {
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  }
});

// RLS automatically filters data based on user role
const patients = await response.json();
```

### Backend: Query with User Context

```sql
-- PostgREST will automatically set JWT claims
-- RLS policies will filter based on claims

SELECT * FROM public.patients;
-- Doctors see all patients
-- Patients see only their own record
-- Enforced by RLS policies
```

### Direct Database: Check User Info

```sql
-- View current JWT claims
SELECT * FROM auth.current_jwt_claims;

-- Get current user
SELECT * FROM auth.current_user();

-- Check if user has role
SELECT auth.has_role('doctor');

-- Get all users with specific role
SELECT * FROM auth.get_users_by_role('doctor');
```

## Migration Steps

### 1. Initial Setup

```bash
# Start services
cd devops
./start-stack.sh

# Wait for all services to be healthy
docker compose ps
```

### 2. Verify Database Schemas

```bash
# Connect to database
docker compose exec supabase-db psql -U postgres

# List schemas
\dn

# Should see:
# - keycloak (Keycloak tables)
# - auth (User sync tables)
# - public (Application tables)
# - fhir (FHIR resources)
```

### 3. Configure Keycloak Public Key

```bash
# Get public key from Keycloak
curl http://localhost:8080/realms/clini | jq -r '.public_key'

# Update PostgREST configuration
# Edit .env.supabase and set JWT_SECRET
```

### 4. Test User Registration

```bash
# Register user via Keycloak
# Check if user appears in auth.users

docker compose exec supabase-db psql -U postgres -c \
  "SELECT id, email, keycloak_username, keycloak_roles FROM auth.users;"
```

### 5. Test RLS Policies

```bash
# Login as doctor and query patients
# Login as patient and query patients
# Verify data filtering works correctly
```

## Troubleshooting

### Users Not Syncing

**Check sync service logs**:
```bash
docker compose logs keycloak-sync -f
```

**Manually trigger sync**:
```bash
curl -X POST http://localhost:8001/sync/user/USER_ID \
  -H "Authorization: Bearer your-webhook-secret" \
  -d '{ "userId": "...", "email": "...", ... }'
```

### JWT Validation Failing

**Check PostgREST logs**:
```bash
docker compose logs postgrest -f
```

**Verify JWT secret matches Keycloak public key**:
```bash
# Get Keycloak public key
curl http://localhost:8080/realms/clini | jq -r '.public_key'

# Check PostgREST config
docker compose exec postgrest env | grep JWT
```

### RLS Not Working

**Check JWT claims are set**:
```sql
SELECT current_setting('request.jwt.claim.sub', true);
SELECT current_setting('request.jwt.claim.realm_access', true);
```

**Test auth functions**:
```sql
SELECT auth.user_id();
SELECT auth.user_roles();
SELECT auth.has_role('doctor');
```

## Security Considerations

### Production Checklist

- [ ] Change all default passwords
- [ ] Use strong webhook secrets
- [ ] Enable SSL/TLS everywhere
- [ ] Rotate JWT signing keys regularly
- [ ] Implement rate limiting
- [ ] Enable audit logging
- [ ] Set up monitoring and alerts
- [ ] Use connection pooling (PgBouncer)
- [ ] Implement backup strategy
- [ ] Review and test all RLS policies
- [ ] Implement proper secret management
- [ ] Enable Keycloak brute force protection
- [ ] Configure proper CORS policies
- [ ] Set up WAF (Web Application Firewall)
- [ ] Implement DDoS protection

## Performance Optimization

### Database

- Use connection pooling (PgBouncer)
- Index frequently queried columns
- Partition large tables
- Regular VACUUM and ANALYZE

### Keycloak

- Enable caching
- Use database connection pooling
- Configure session limits
- Optimize token lifetimes

### PostgREST

- Use prepared statements
- Enable response caching
- Configure max connections
- Use connection pooler

## Monitoring

### Key Metrics

- User sync lag time
- JWT validation success rate
- RLS policy evaluation time
- Database connection pool usage
- API response times
- Error rates by service

### Dashboards

Create dashboards for:
- User registration/login trends
- Active sessions
- Failed authentication attempts
- API usage by endpoint
- Database query performance

## References

- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [PostgREST Documentation](https://postgrest.org/en/stable/)
- [PostgreSQL RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [JWT](https://jwt.io/)
- [OAuth 2.0](https://oauth.net/2/)
- [SMART on FHIR](https://docs.smarthealthit.org/)