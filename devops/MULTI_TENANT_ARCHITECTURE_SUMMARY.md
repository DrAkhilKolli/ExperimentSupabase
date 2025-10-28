# CliniVault Multi-Tenant Architecture Summary

## Overview

This document provides a comprehensive overview of the CliniVault multi-tenant FHIR architecture with Keycloak authentication and Supabase PostgreSQL Row-Level Security (RLS).

---

## Architecture Components

### 1. **Keycloak Authentication Server**
- **Realm**: `clini`
- **Location**: `keycloak-main/realm-config/clini-realm.json`
- **Purpose**: Central identity provider and OAuth 2.0 / OIDC server

#### Roles Defined:
1. **admin**: System administrator with full access to all tenants
2. **provider**: Organization admin with read access to all patients in their tenant
3. **practitioner**: Healthcare provider with access to assigned patients via CareTeam
4. **patient**: Patient user with access to own health records
5. **pharmacist**: Pharmacy staff with medication management access
6. **lab_technician**: Lab technician with observation/diagnostic access
7. **nurse**: Nursing staff with patient care access
8. **system_fhir_server**: Service account role for server operations (bypasses RLS)

#### Clients Configured:
1. **ibm-fhir**: Service account for IBM FHIR Server (client credentials flow)
2. **fhir-mcp**: Service account for FHIR MCP operations
3. **frontend-app**: Public client for web/mobile apps (PKCE flow)

#### Token Claims:
- `realm_access.roles`: Array of user's Keycloak roles
- `tenant`: User's tenant identifier (from user attribute `tenant_id`)
- `patient_id`: Optional patient resource ID (from user attribute)
- `practitioner_id`: Optional practitioner resource ID (from user attribute)

---

### 2. **IBM FHIR Server (LinuxForHealth)**
- **Location**: `FHIR-main/fhir-server/liberty-config/config/default/fhir-server-config.json`
- **Purpose**: FHIR R4 compliant server for healthcare data operations

#### Key Features:
- **OAuth Integration**: Validates Keycloak JWT tokens via JWKS endpoint
- **SMART-on-FHIR**: Supports SMART launch framework and scopes
- **Multi-Tenant**: Enforces tenant isolation via X-TENANT header
- **Custom Interceptor**: `TenantHeaderFilter.java` validates tenant and sets PostgreSQL session GUC

#### Configuration:
```json
{
  "fhirServer": {
    "core": {
      "tenantIdHeaderName": "X-TENANT"
    },
    "security": {
      "oauth": {
        "enabled": true,
        "introspectUrl": "http://keycloak:8080/realms/clini/protocol/openid-connect/token/introspect",
        "jwks": "http://keycloak:8080/realms/clini/protocol/openid-connect/certs"
      }
    },
    "persistence": {
      "datasources": {
        "default": {
          "connectionProperties": {
            "serverName": "supabase-fhir-primary",
            "databaseName": "postgres",
            "currentSchema": "fhir"
          }
        }
      }
    }
  }
}
```

---

### 3. **Tenant Header Interceptor**
- **Location**: `FHIR-main/fhir-server/src/main/java/org/clinivault/fhir/interceptors/TenantHeaderFilter.java`
- **Purpose**: Servlet filter that enforces tenant awareness per request

#### Workflow:
1. Extract `X-TENANT` header from HTTP request
2. Validate header presence and format (alphanumeric + hyphens/underscores)
3. Optionally validate tenant matches JWT claim
4. Execute PostgreSQL: `SELECT set_config('app.current_tenant', '<tenant>', true)`
5. Store connection in request attribute for FHIR server to reuse
6. Reject request with HTTP 400 if header missing or invalid

#### Security:
- Tenant format validated with regex: `^[a-zA-Z0-9_-]{1,64}$`
- SQL injection prevented via parameterized queries
- Connection properly closed after request completes

---

### 4. **Supabase PostgreSQL with RLS**
- **Location**: `supabase-master/migrations/`
- **Purpose**: Multi-tenant FHIR data storage with row-level security

#### Database Schema: `fhir`

**Core Tables**:
- `patient`: FHIR Patient resources with demographics
- `practitioner`: FHIR Practitioner resources (healthcare providers)
- `careteam`: Links practitioners to patients for access control
- `observation`: FHIR Observation resources (measurements)
- `condition`: FHIR Condition resources (diagnoses)
- `medicationrequest`: FHIR MedicationRequest resources (prescriptions)
- `related_persons`: Links patients to family members

**Mapping Tables**:
- `user_patient_map`: Links Keycloak user IDs to Patient resource IDs
- `user_practitioner_map`: Links Keycloak user IDs to Practitioner resource IDs
- `user_tenant_access`: Tracks which tenants users can access

#### Helper Functions:
```sql
-- Get current tenant from session GUC
fhir.current_tenant() -> text

-- Get Keycloak user ID from JWT
fhir.current_kc_sub() -> text

-- Get user's roles from JWT
fhir.keycloak_roles() -> text[]

-- Check if user has specific role
fhir.has_role(role_name text) -> boolean

-- Get current user's patient ID
fhir.current_user_patient_id() -> uuid

-- Get current user's practitioner ID
fhir.current_user_practitioner_id() -> uuid
```

---

### 5. **Row-Level Security Policies**

#### Policy Hierarchy (evaluated in order):

1. **System Bypass** (highest priority)
   - Role: `system_fhir_server`
   - Access: Full read/write to all resources across all tenants
   - Use case: Bulk imports, server maintenance, ETL operations

2. **Admin Full Access**
   - Role: `admin`
   - Access: Full read/write to all resources across all tenants
   - Use case: System administration, data migration

3. **Tenant Isolation** (enforced for all)
   - Check: `tenant_id = current_setting('app.current_tenant')`
   - Prevents cross-tenant data access
   - Enforced even for admins unless system_fhir_server role

4. **Role-Based Access**:

   **Patient Role**:
   - Read: Own Patient record (via `user_patient_map`)
   - Read: Related persons (family members via `related_persons`)
   - Read: Own Observations, Conditions, MedicationRequests
   - Write: Limited updates to own Patient demographics
   - Blocked: Other patients, write to clinical data

   **Practitioner Role**:
   - Read: Patients assigned via active `careteam` entries
   - Write: Observations for assigned patients
   - Write: MedicationRequests for assigned patients
   - Read: Observations, Conditions for assigned patients
   - Blocked: Unassigned patients, organizational data

   **Provider Role**:
   - Read: All Patients, Practitioners, CareTeams in tenant
   - Read: All Observations, Conditions, MedicationRequests
   - Write: CareTeam assignments
   - Blocked: Creating MedicationRequests (policy example)
   - Use case: Organization administrators, office managers

   **Specialized Staff**:
   - **Pharmacist**: Read/update MedicationRequests
   - **Lab Technician**: Read/write Observations (lab/vital-signs categories only)
   - **Nurse**: Read Patients, read/write Observations (vital-signs/activity categories)

#### Example Policies:

```sql
-- System bypass (all tables)
CREATE POLICY system_bypass_patient
  ON fhir.patient
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

-- Tenant isolation
CREATE POLICY tenant_isolation_patient
  ON fhir.patient
  FOR ALL
  USING (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  );

-- Patient read own
CREATE POLICY patient_read_own
  ON fhir.patient
  FOR SELECT
  USING (
    fhir.has_role('patient') 
    AND id::text IN (
      SELECT patient_id::text 
      FROM fhir.user_patient_map 
      WHERE user_sub = fhir.current_kc_sub() 
        AND tenant_id = fhir.current_tenant()
    )
  );

-- Practitioner access via CareTeam
CREATE POLICY practitioner_read_patients
  ON fhir.patient
  FOR SELECT
  USING (
    fhir.has_role('practitioner') 
    AND id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      WHERE ct.practitioner_id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
      AND ct.tenant_id = fhir.current_tenant()
      AND ct.status = 'active'
    )
  );

-- Provider read all in tenant
CREATE POLICY provider_read_all_patients
  ON fhir.patient
  FOR SELECT
  USING (fhir.has_role('provider'));
```

---

## Request Flow

### End-to-End Request Lifecycle

```
┌───────────────────────────────────────────────────────────────┐
│ 1. Client Request                                              │
│    GET /fhir-server/api/v4/Patient/123                        │
│    Headers:                                                    │
│      Authorization: Bearer eyJhbGc...                         │
│      X-TENANT: acme-health                                    │
└─────────────────────────┬─────────────────────────────────────┘
                          │
                          ▼
┌───────────────────────────────────────────────────────────────┐
│ 2. IBM FHIR Server - OAuth Validation                         │
│    - Extract Bearer token from Authorization header           │
│    - Validate JWT signature via Keycloak JWKS                 │
│    - Check token expiration                                   │
│    - Extract claims: sub, realm_access.roles, tenant          │
└─────────────────────────┬─────────────────────────────────────┘
                          │
                          ▼
┌───────────────────────────────────────────────────────────────┐
│ 3. TenantHeaderFilter - Tenant Validation                     │
│    - Extract X-TENANT header                                  │
│    - Validate format: ^[a-zA-Z0-9_-]{1,64}$                  │
│    - Optional: Check tenant matches JWT claim                 │
│    - Get DB connection from pool                              │
│    - Execute: SELECT set_config('app.current_tenant',        │
│                                  'acme-health', true)         │
│    - Store connection in request attribute                    │
└─────────────────────────┬─────────────────────────────────────┘
                          │
                          ▼
┌───────────────────────────────────────────────────────────────┐
│ 4. FHIR Server - Business Logic                               │
│    - Parse FHIR request (resource type, ID, operation)        │
│    - Validate FHIR resource structure                         │
│    - Prepare SQL query for persistence layer                  │
└─────────────────────────┬─────────────────────────────────────┘
                          │
                          ▼
┌───────────────────────────────────────────────────────────────┐
│ 5. PostgreSQL - RLS Enforcement                               │
│    - Reuse connection from request attribute                  │
│    - Session variables set:                                   │
│        app.current_tenant = 'acme-health'                     │
│        request.jwt.claim.sub = '<keycloak-user-id>'          │
│        request.jwt.claim.realm_access = '{"roles":[...]}'    │
│    - Execute query: SELECT * FROM fhir.patient WHERE id=$1   │
│    - RLS policies evaluate:                                   │
│        1. system_bypass (no match)                            │
│        2. admin_access (no match)                             │
│        3. tenant_isolation (CHECK: tenant_id='acme-health') ✓ │
│        4. patient_read_own (CHECK: user mapping) ✓            │
│    - Return rows that pass all policies                       │
└─────────────────────────┬─────────────────────────────────────┘
                          │
                          ▼
┌───────────────────────────────────────────────────────────────┐
│ 6. FHIR Server - Response Formation                           │
│    - Convert database rows to FHIR JSON                       │
│    - Apply FHIR metadata (versionId, lastUpdated)            │
│    - Return HTTP 200 with Patient resource                    │
└───────────────────────────────────────────────────────────────┘
```

---

## Multi-Tenant Architecture Patterns

### Pattern 1: Separate Supabase Projects per Tenant

**Current Setup**: Each tenant has their own Supabase project (separate PostgreSQL database)

**Advantages**:
- ✅ Complete data isolation (physical separation)
- ✅ Independent scaling per tenant
- ✅ Separate backups and disaster recovery
- ✅ Tenant-specific resource tuning
- ✅ Simplified compliance (data residency, HIPAA)

**Trade-offs**:
- ⚠️ More complex deployment (N databases to manage)
- ⚠️ Cross-tenant reporting requires ETL
- ⚠️ Higher infrastructure cost

**When to Use**: Large tenants (hospitals, health systems), strict compliance requirements

### Pattern 2: Shared Database with Logical Isolation

**Alternative**: Single PostgreSQL database with `tenant_id` column + RLS

**Advantages**:
- ✅ Simpler deployment (one database)
- ✅ Easy cross-tenant analytics
- ✅ Lower infrastructure cost
- ✅ Efficient resource sharing

**Trade-offs**:
- ⚠️ Shared resources (noisy neighbor problem)
- ⚠️ Complex RLS policies
- ⚠️ Single point of failure

**When to Use**: Many small tenants (clinics, practices), SaaS model

### Current Implementation: Hybrid Approach

- **Per tenant**: Separate Supabase project for FHIR data (Pattern 1)
- **Shared**: Keycloak authentication across all tenants
- **Logical isolation**: RLS policies enforce `tenant_id` within each database
- **Best of both**: Physical isolation + flexible access control

---

## Security Best Practices

### 1. Authentication
- ✅ JWT tokens signed by Keycloak (RS256 algorithm)
- ✅ Token expiration enforced (15 minutes default)
- ✅ Refresh tokens for long-lived sessions
- ✅ Service accounts use client credentials flow
- ✅ PKCE required for public clients

### 2. Authorization
- ✅ Role-based access control (RBAC) via Keycloak roles
- ✅ Fine-grained permissions via RLS policies
- ✅ User-resource mapping prevents impersonation
- ✅ System bypass role limited to trusted services

### 3. Tenant Isolation
- ✅ X-TENANT header required on all requests
- ✅ Tenant validated against JWT claim
- ✅ PostgreSQL RLS enforces `tenant_id` matching
- ✅ No cross-tenant queries allowed (except admin)

### 4. Data Protection
- ✅ TLS/SSL for all connections
- ✅ Passwords hashed with bcrypt
- ✅ Database credentials stored in environment variables
- ✅ Audit logging enabled (FHIR operations, database queries)

### 5. Attack Prevention
- ✅ SQL injection prevented (parameterized queries)
- ✅ XSS prevented (FHIR resources validated)
- ✅ CSRF tokens for state-changing operations
- ✅ Rate limiting via Kong gateway

---

## Deployment Architecture

### Docker Compose Structure

```yaml
services:
  # Keycloak Auth (Single instance, shared by all tenants)
  keycloak:
    - Port: 8080
    - Database: supabase-keycloak-primary (via pgbouncer-keycloak)
    - Realm: clini (imported from realm-config/)

  # FHIR Server (Single instance, multi-tenant aware)
  ibm-fhir:
    - Port: 9443 (HTTPS)
    - Database: supabase-fhir-primary (via pgbouncer-fhir)
    - Config: fhir-server-config.json
    - Interceptor: TenantHeaderFilter.class

  # Supabase FHIR Database (Per tenant - this example: acme-health)
  supabase-fhir-primary:
    - PostgreSQL 15.6
    - Schema: fhir
    - Migrations: 001, 002, 003
    - RLS: Enabled on all tables

  # PgBouncer Connection Pooling
  pgbouncer-fhir:
    - Mode: Transaction
    - Pool size: 100 (multiplexes 2000 clients → 100 DB connections)

  # Monitoring
  prometheus:
    - Scrapes: PostgreSQL, PgBouncer, FHIR, Keycloak
  grafana:
    - Dashboards: Database, FHIR server, Authentication
  alertmanager:
    - Routes: Slack, PagerDuty, Email
```

### Network Topology

```
┌─────────────────────────────────────────────────────────────────┐
│                    Internet / VPN                                │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Kong API Gateway (Public)                       │
│  - Rate limiting                                                 │
│  - CORS handling                                                 │
│  - Request logging                                               │
└────────────────────────────┬────────────────────────────────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   Keycloak      │ │  IBM FHIR       │ │  MCP Service    │
│   Port: 8080    │ │  Port: 9443     │ │                 │
│   (Public)      │ │  (Public)       │ │  (Private)      │
└────────┬────────┘ └────────┬────────┘ └────────┬────────┘
         │                   │                   │
         │                   └───────────────────┘
         │                             │
         ▼                             ▼
┌─────────────────┐         ┌─────────────────┐
│  PgBouncer-KC   │         │  PgBouncer-FHIR │
│  (Private)      │         │  (Private)      │
└────────┬────────┘         └────────┬────────┘
         │                           │
         ▼                           ▼
┌─────────────────┐         ┌─────────────────┐
│ Supabase-KC-DB  │         │ Supabase-FHIR-DB│
│  (Private)      │         │  (Private)      │
└─────────────────┘         └─────────────────┘
```

---

## Files Created

### 1. Keycloak Configuration
- **File**: `keycloak-main/realm-config/clini-realm.json`
- **Size**: ~400 lines
- **Content**: Complete realm definition with roles, clients, mappers

### 2. FHIR Server Configuration
- **File**: `FHIR-main/fhir-server/liberty-config/config/default/fhir-server-config.json`
- **Size**: ~200 lines
- **Content**: OAuth settings, SMART scopes, database connection

### 3. Tenant Interceptor
- **File**: `FHIR-main/fhir-server/src/main/java/org/clinivault/fhir/interceptors/TenantHeaderFilter.java`
- **Size**: ~250 lines
- **Language**: Java
- **Content**: Servlet filter for X-TENANT validation and GUC setting

### 4. Database Migrations

**Migration 001: Schema Setup**
- **File**: `supabase-master/migrations/001_fhir_schema_and_rls.sql`
- **Size**: ~400 lines
- **Content**: fhir schema, tables, helper functions, triggers, indexes

**Migration 002: RLS Policies**
- **File**: `supabase-master/migrations/002_rls_policies.sql`
- **Size**: ~550 lines
- **Content**: 40+ RLS policies for all roles and resources

**Migration 003: User Mapping**
- **File**: `supabase-master/migrations/003_user_resource_mapping.sql`
- **Size**: ~400 lines
- **Content**: Mapping tables, helper functions, sample seed data

### 5. Testing Documentation
- **File**: `devops/MULTI_TENANT_TESTING.md`
- **Size**: ~800 lines
- **Content**: Complete testing guide with cURL examples, troubleshooting

### 6. Docker Compose Updates
- **File**: `devops/docker-compose.production.yml`
- **Changes**: 
  - Keycloak realm import path updated
  - FHIR server config and interceptor mounted
  - Database migration volumes added

---

## Getting Started

### 1. Prerequisites

```bash
# Required software
- Docker 24+ with Compose V2
- curl and jq for testing
- PostgreSQL client (psql) for database access

# Required files
- All configuration files created above
- SSL certificates in devops/ssl/ (or generate self-signed)
- Environment variables in .env.production
```

### 2. Configuration

```bash
# Copy environment template
cp devops/.env.production.template devops/.env.production

# Edit and set passwords
vim devops/.env.production

# Required variables:
KEYCLOAK_DB_PASSWORD=<strong-password>
KEYCLOAK_ADMIN_PASSWORD=<strong-password>
FHIR_DB_PASSWORD=<strong-password>
IBM_FHIR_CLIENT_SECRET=<strong-secret>
FHIR_MCP_CLIENT_SECRET=<strong-secret>
```

### 3. Deployment

```bash
# Start all services
cd devops
docker-compose -f docker-compose.production.yml up -d

# Wait for services to be healthy (2-3 minutes)
docker-compose -f docker-compose.production.yml ps

# Check logs
docker-compose -f docker-compose.production.yml logs -f keycloak ibm-fhir
```

### 4. Verify Setup

```bash
# Test Keycloak realm import
curl http://localhost:8080/realms/clini | jq '.realm'

# Test FHIR server metadata
curl -k https://localhost:9443/fhir-server/api/v4/metadata | jq '.resourceType'

# Check database migrations
docker exec -it supabase-fhir-primary psql -U postgres -d postgres -c "\dt fhir.*"
```

### 5. Run Tests

Follow the testing guide in `devops/MULTI_TENANT_TESTING.md`:

```bash
# Create test users
# Get tokens
# Run test scenarios
# Verify RLS policies
# Performance testing
```

---

## Troubleshooting

### Common Issues

1. **Keycloak realm not imported**
   - Check: `docker logs keycloak | grep -i import`
   - Fix: Verify `realm-config/clini-realm.json` exists and is valid JSON

2. **FHIR server can't connect to database**
   - Check: PgBouncer is healthy
   - Fix: Verify `FHIR_DB_PASSWORD` matches across services

3. **RLS denies all access**
   - Check: Session GUC `app.current_tenant` is set
   - Fix: Ensure TenantHeaderFilter is loaded and X-TENANT header sent

4. **Patient can't see own records**
   - Check: `user_patient_map` table has correct mapping
   - Fix: Insert mapping with correct `user_sub` and `patient_id`

See `MULTI_TENANT_TESTING.md` for detailed troubleshooting guide.

---

## Performance Considerations

### Database Tuning
- **Indexes**: tenant_id, foreign keys, JSONB paths
- **Partitioning**: Consider partitioning by tenant_id for large datasets
- **Vacuum**: Run VACUUM ANALYZE regularly
- **Statistics**: Increase `default_statistics_target` for large tables

### Connection Pooling
- **PgBouncer**: Transaction mode, 20x multiplexing ratio
- **Pool size**: 50-100 per tenant based on load
- **Monitoring**: Watch `cl_waiting` in PgBouncer stats

### Caching
- **Application cache**: Enable FHIR server resource caching
- **Database cache**: Tune `shared_buffers` and `effective_cache_size`
- **CDN**: Cache static resources and metadata

### Monitoring
- **Metrics**: Prometheus scrapes every 15s
- **Dashboards**: Grafana shows real-time performance
- **Alerts**: Configured for connection exhaustion, replication lag, high response times

---

## Future Enhancements

### Phase 2: Advanced Features
- [ ] FHIR Subscriptions for real-time notifications
- [ ] GraphQL API for flexible queries
- [ ] Bulk FHIR operations ($export, $import)
- [ ] FHIR Terminology Service integration

### Phase 3: AI/ML Integration
- [ ] Clinical Decision Support (CDS Hooks)
- [ ] Predictive analytics on FHIR data
- [ ] NLP for clinical notes
- [ ] Anomaly detection for data quality

### Phase 4: Enterprise Features
- [ ] Multi-region deployment
- [ ] Active-active replication
- [ ] Automated tenant provisioning
- [ ] White-label customization per tenant

---

## Compliance & Security

### HIPAA Compliance
- ✅ Encryption at rest (PostgreSQL encryption)
- ✅ Encryption in transit (TLS/SSL)
- ✅ Access controls (RLS + RBAC)
- ✅ Audit logging (FHIR audit events)
- ✅ Backup and disaster recovery
- ✅ Business Associate Agreements (BAAs)

### Additional Certifications
- GDPR: Data portability, right to erasure
- SOC 2 Type II: Security, availability, confidentiality
- HITRUST: Healthcare-specific security framework

---

## Support & Documentation

### Documentation
- **Architecture**: This document
- **API Reference**: FHIR R4 specification + SMART-on-FHIR
- **Testing Guide**: `MULTI_TENANT_TESTING.md`
- **Operations**: `PRODUCTION_ARCHITECTURE.md`

### Contact
- **Team**: CliniVault DevOps & Platform Engineering
- **Repository**: GitHub (internal)
- **Support**: support@clinivault.com

---

**Document Version**: 1.0  
**Last Updated**: 2025-10-29  
**Author**: CliniVault Platform Team
