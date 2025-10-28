# CliniVault Multi-Tenant FHIR Testing Guide

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Prerequisites](#prerequisites)
3. [Token Acquisition](#token-acquisition)
4. [Testing Scenarios by Role](#testing-scenarios-by-role)
5. [Security Validation](#security-validation)
6. [Performance Testing](#performance-testing)
7. [Troubleshooting](#troubleshooting)
8. [Monitoring & Observability](#monitoring--observability)

---

## Architecture Overview

### Multi-Tenant Security Model

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Request                            │
│  Headers: Authorization: Bearer <JWT>, X-TENANT: tenant_a       │
└──────────────────┬──────────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                    IBM FHIR Server                               │
│  1. Validates JWT via Keycloak JWKS                             │
│  2. TenantHeaderFilter validates X-TENANT                       │
│  3. Sets PostgreSQL GUC: app.current_tenant = 'tenant_a'       │
│  4. Extracts realm_access.roles from JWT                        │
└──────────────────┬──────────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────────┐
│              Supabase PostgreSQL (FHIR Project)                 │
│  Row-Level Security (RLS) Policies:                             │
│    - Check: tenant_id = current_setting('app.current_tenant')  │
│    - Check: roles match from keycloak_roles()                   │
│    - Allow/Deny based on user role and resource ownership       │
└─────────────────────────────────────────────────────────────────┘
```

### Key Security Principles

1. **Tenant Isolation**: Each tenant's data is logically partitioned by `tenant_id`
2. **Role-Based Access**: Keycloak realm roles control resource-level permissions
3. **User-Resource Mapping**: `user_patient_map` and `user_practitioner_map` link Keycloak users to FHIR resources
4. **System Bypass**: Service accounts with `system_fhir_server` role bypass RLS for server operations

---

## Prerequisites

### 1. Start Production Stack

```bash
cd /Users/akhilkolli/Downloads/clinivault.code-workspace/devops
docker-compose -f docker-compose.production.yml up -d
```

### 2. Wait for Services to Start

```bash
# Check all services are healthy
docker-compose -f docker-compose.production.yml ps

# Monitor logs
docker-compose -f docker-compose.production.yml logs -f keycloak ibm-fhir supabase-fhir-primary
```

### 3. Verify Keycloak Realm Import

```bash
# Check realm was imported
curl -s http://localhost:8080/realms/clini | jq '.realm'
# Expected: "clini"
```

### 4. Verify Database Migrations

```bash
# Connect to FHIR database
docker exec -it supabase-fhir-primary psql -U postgres -d postgres

# Check schema exists
\dn fhir

# Check tables
\dt fhir.*

# Check RLS policies
SELECT schemaname, tablename, policyname FROM pg_policies WHERE schemaname = 'fhir';

# Exit
\q
```

---

## Token Acquisition

### 1. Admin Access Token (for setup)

```bash
# Get admin token from Keycloak
export ADMIN_TOKEN=$(curl -s -X POST http://localhost:8080/realms/master/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=admin-cli" \
  -d "username=admin" \
  -d "password=${KEYCLOAK_ADMIN_PASSWORD}" \
  -d "grant_type=password" | jq -r '.access_token')

echo "Admin Token: $ADMIN_TOKEN"
```

### 2. Create Test Users in Keycloak

```bash
# Create patient user: john.doe@acme.com
curl -X POST http://localhost:8080/admin/realms/clini/users \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john.doe",
    "email": "john.doe@acme.com",
    "emailVerified": true,
    "enabled": true,
    "firstName": "John",
    "lastName": "Doe",
    "attributes": {
      "tenant_id": ["acme-health"],
      "patient_id": ["22222222-2222-2222-2222-222222222222"]
    },
    "credentials": [{
      "type": "password",
      "value": "Patient123!",
      "temporary": false
    }]
  }'

# Get user ID
export PATIENT_USER_ID=$(curl -s http://localhost:8080/admin/realms/clini/users?username=john.doe \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.[0].id')

# Assign patient role
curl -X POST http://localhost:8080/admin/realms/clini/users/$PATIENT_USER_ID/role-mappings/realm \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '[{"id":"patient","name":"patient"}]'

# Create practitioner user: dr.smith@acme.com
curl -X POST http://localhost:8080/admin/realms/clini/users \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "dr.smith",
    "email": "dr.smith@acme.com",
    "emailVerified": true,
    "enabled": true,
    "firstName": "Jane",
    "lastName": "Smith",
    "attributes": {
      "tenant_id": ["acme-health"],
      "practitioner_id": ["44444444-4444-4444-4444-444444444444"]
    },
    "credentials": [{
      "type": "password",
      "value": "Doctor123!",
      "temporary": false
    }]
  }'

export PRACTITIONER_USER_ID=$(curl -s http://localhost:8080/admin/realms/clini/users?username=dr.smith \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.[0].id')

curl -X POST http://localhost:8080/admin/realms/clini/users/$PRACTITIONER_USER_ID/role-mappings/realm \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '[{"id":"practitioner","name":"practitioner"}]'

# Create provider user: admin@acme.com
curl -X POST http://localhost:8080/admin/realms/clini/users \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin.acme",
    "email": "admin@acme.com",
    "emailVerified": true,
    "enabled": true,
    "firstName": "Admin",
    "lastName": "User",
    "attributes": {
      "tenant_id": ["acme-health"]
    },
    "credentials": [{
      "type": "password",
      "value": "Provider123!",
      "temporary": false
    }]
  }'

export PROVIDER_USER_ID=$(curl -s http://localhost:8080/admin/realms/clini/users?username=admin.acme \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.[0].id')

curl -X POST http://localhost:8080/admin/realms/clini/users/$PROVIDER_USER_ID/role-mappings/realm \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '[{"id":"provider","name":"provider"}]'
```

### 3. Get User Access Tokens

```bash
# Patient token
export PATIENT_TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=frontend-app" \
  -d "username=john.doe" \
  -d "password=Patient123!" \
  -d "grant_type=password" | jq -r '.access_token')

# Practitioner token
export PRACTITIONER_TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=frontend-app" \
  -d "username=dr.smith" \
  -d "password=Doctor123!" \
  -d "grant_type=password" | jq -r '.access_token')

# Provider token
export PROVIDER_TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=frontend-app" \
  -d "username=admin.acme" \
  -d "password=Provider123!" \
  -d "grant_type=password" | jq -r '.access_token')

# Service account token (system_fhir_server role)
export SYSTEM_TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=ibm-fhir" \
  -d "client_secret=${IBM_FHIR_CLIENT_SECRET}" \
  -d "grant_type=client_credentials" | jq -r '.access_token')
```

### 4. Verify Token Contents

```bash
# Decode patient token
echo $PATIENT_TOKEN | cut -d. -f2 | base64 -D 2>/dev/null | jq '.'
# Expected: realm_access.roles includes "patient", tenant claim = "acme-health"

# Decode system token
echo $SYSTEM_TOKEN | cut -d. -f2 | base64 -D 2>/dev/null | jq '.realm_access.roles'
# Expected: ["system_fhir_server"]
```

---

## Testing Scenarios by Role

### Scenario 1: Patient Access - Read Own Records

**Expected Behavior**: Patient can read their own Patient resource and related resources (Observations, Conditions, MedicationRequests)

```bash
# Test 1.1: Patient reads own record (SHOULD SUCCEED)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient/22222222-2222-2222-2222-222222222222" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 200, Patient resource returned
# Response should include: "resourceType": "Patient", "id": "22222222-2222-2222-2222-222222222222"

# Test 1.2: Patient reads own observations (SHOULD SUCCEED)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Observation?patient=22222222-2222-2222-2222-222222222222" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 200, Bundle with observations for patient

# Test 1.3: Patient tries to read another patient's record (SHOULD FAIL)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient/99999999-9999-9999-9999-999999999999" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 404 or 403 (RLS blocks access)

# Test 1.4: Patient tries to update another patient (SHOULD FAIL)
curl -k -X PUT "https://localhost:9443/fhir-server/api/v4/Patient/99999999-9999-9999-9999-999999999999" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Patient",
    "id": "99999999-9999-9999-9999-999999999999",
    "name": [{"family": "Hacker"}]
  }'

# Expected: HTTP 403 Forbidden

# Test 1.5: Patient missing X-TENANT header (SHOULD FAIL)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient/22222222-2222-2222-2222-222222222222" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 400 Bad Request, "Missing required header: X-TENANT"
```

### Scenario 2: Practitioner Access - CareTeam-Based Access

**Expected Behavior**: Practitioner can read/write resources for patients in their CareTeam

```bash
# Test 2.1: Practitioner reads assigned patient (SHOULD SUCCEED)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient/22222222-2222-2222-2222-222222222222" \
  -H "Authorization: Bearer $PRACTITIONER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 200 (patient is in Dr. Smith's CareTeam)

# Test 2.2: Practitioner creates observation for assigned patient (SHOULD SUCCEED)
curl -k -X POST "https://localhost:9443/fhir-server/api/v4/Observation" \
  -H "Authorization: Bearer $PRACTITIONER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Observation",
    "status": "final",
    "category": [{
      "coding": [{
        "system": "http://terminology.hl7.org/CodeSystem/observation-category",
        "code": "vital-signs"
      }]
    }],
    "code": {
      "coding": [{
        "system": "http://loinc.org",
        "code": "8480-6",
        "display": "Systolic blood pressure"
      }]
    },
    "subject": {
      "reference": "Patient/22222222-2222-2222-2222-222222222222"
    },
    "effectiveDateTime": "2025-10-29T10:30:00Z",
    "valueQuantity": {
      "value": 120,
      "unit": "mmHg",
      "system": "http://unitsofmeasure.org",
      "code": "mm[Hg]"
    }
  }'

# Expected: HTTP 201 Created

# Test 2.3: Practitioner tries to access unassigned patient (SHOULD FAIL)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient/99999999-9999-9999-9999-999999999999" \
  -H "Authorization: Bearer $PRACTITIONER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 404 or 403 (not in CareTeam)

# Test 2.4: Practitioner writes MedicationRequest for assigned patient (SHOULD SUCCEED)
curl -k -X POST "https://localhost:9443/fhir-server/api/v4/MedicationRequest" \
  -H "Authorization: Bearer $PRACTITIONER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "MedicationRequest",
    "status": "active",
    "intent": "order",
    "medicationCodeableConcept": {
      "coding": [{
        "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
        "code": "197805",
        "display": "Lisinopril 10 MG Oral Tablet"
      }]
    },
    "subject": {
      "reference": "Patient/22222222-2222-2222-2222-222222222222"
    },
    "requester": {
      "reference": "Practitioner/44444444-4444-4444-4444-444444444444"
    },
    "dosageInstruction": [{
      "text": "Take 1 tablet daily"
    }]
  }'

# Expected: HTTP 201 Created
```

### Scenario 3: Provider Access - Organization-Wide Read Access

**Expected Behavior**: Provider can read all resources in tenant but has limited write access

```bash
# Test 3.1: Provider reads all patients in tenant (SHOULD SUCCEED)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient" \
  -H "Authorization: Bearer $PROVIDER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 200, Bundle with all patients in acme-health

# Test 3.2: Provider reads all practitioners (SHOULD SUCCEED)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Practitioner" \
  -H "Authorization: Bearer $PROVIDER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 200, Bundle with all practitioners

# Test 3.3: Provider creates CareTeam (SHOULD SUCCEED)
curl -k -X POST "https://localhost:9443/fhir-server/api/v4/CareTeam" \
  -H "Authorization: Bearer $PROVIDER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "CareTeam",
    "status": "active",
    "name": "John Doe Primary Care Team",
    "subject": {
      "reference": "Patient/22222222-2222-2222-2222-222222222222"
    },
    "participant": [{
      "role": [{
        "coding": [{
          "system": "http://snomed.info/sct",
          "code": "446050000",
          "display": "Primary care physician"
        }]
      }],
      "member": {
        "reference": "Practitioner/44444444-4444-4444-4444-444444444444"
      }
    }]
  }'

# Expected: HTTP 201 Created

# Test 3.4: Provider tries to create MedicationRequest (SHOULD FAIL per policy)
curl -k -X POST "https://localhost:9443/fhir-server/api/v4/MedicationRequest" \
  -H "Authorization: Bearer $PROVIDER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "MedicationRequest",
    "status": "active",
    "intent": "order",
    "medicationCodeableConcept": {
      "coding": [{"code": "test"}]
    },
    "subject": {
      "reference": "Patient/22222222-2222-2222-2222-222222222222"
    }
  }'

# Expected: HTTP 403 Forbidden (provider_no_prescribe policy)
```

### Scenario 4: System Service Account - Bypass RLS

**Expected Behavior**: Service account with system_fhir_server role bypasses all RLS

```bash
# Test 4.1: System reads any patient (SHOULD SUCCEED)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient/22222222-2222-2222-2222-222222222222" \
  -H "Authorization: Bearer $SYSTEM_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 200

# Test 4.2: System bulk import (SHOULD SUCCEED)
curl -k -X POST "https://localhost:9443/fhir-server/api/v4/" \
  -H "Authorization: Bearer $SYSTEM_TOKEN" \
  -H "X-TENANT: acme-health" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Bundle",
    "type": "transaction",
    "entry": [
      {
        "resource": {
          "resourceType": "Patient",
          "name": [{"family": "Test", "given": ["Bulk"]}],
          "gender": "unknown"
        },
        "request": {
          "method": "POST",
          "url": "Patient"
        }
      }
    ]
  }'

# Expected: HTTP 200, transaction bundle processed
```

### Scenario 5: Tenant Isolation

**Expected Behavior**: Users cannot access resources from other tenants

```bash
# Create second tenant: beta-clinic
# (Assume similar user setup for beta-clinic tenant)

# Test 5.1: acme-health user tries to access beta-clinic tenant (SHOULD FAIL)
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: beta-clinic" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 403 Forbidden (tenant claim mismatch or RLS blocks access)

# Test 5.2: Verify JWT tenant claim matches header
# TenantHeaderFilter should reject if JWT has tenant_id = acme-health but header says beta-clinic
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: different-tenant" \
  -H "Accept: application/fhir+json"

# Expected: HTTP 403 "Tenant header does not match authenticated tenant"
```

---

## Security Validation

### 1. RLS Policy Verification

```bash
# Connect to database
docker exec -it supabase-fhir-primary psql -U postgres -d postgres

-- Test 1: Verify system bypass works
SET request.jwt.claim.sub = 'system-service';
SET request.jwt.claim.realm_access = '{"roles": ["system_fhir_server"]}';
SET app.current_tenant = 'acme-health';

SELECT COUNT(*) FROM fhir.patient;
-- Should return all patients

-- Test 2: Verify patient can only see own records
SET request.jwt.claim.sub = '11111111-1111-1111-1111-111111111111';
SET request.jwt.claim.realm_access = '{"roles": ["patient"]}';
SET app.current_tenant = 'acme-health';

SELECT id, family_name, given_name FROM fhir.patient;
-- Should only return patient with mapping to user_sub = 11111111...

-- Test 3: Verify tenant isolation
SET app.current_tenant = 'different-tenant';
SELECT COUNT(*) FROM fhir.patient WHERE tenant_id = 'acme-health';
-- Should return 0 (tenant_isolation policy blocks)

\q
```

### 2. Token Validation

```bash
# Test expired token (wait for token expiration or use short-lived token)
sleep 901  # Wait 15+ minutes
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient/22222222-2222-2222-2222-222222222222" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: acme-health"

# Expected: HTTP 401 Unauthorized

# Test invalid token
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient/22222222-2222-2222-2222-222222222222" \
  -H "Authorization: Bearer invalid.token.here" \
  -H "X-TENANT: acme-health"

# Expected: HTTP 401 Unauthorized
```

### 3. SQL Injection Prevention

```bash
# Attempt SQL injection via X-TENANT header
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: acme-health'; DROP TABLE fhir.patient; --"

# Expected: HTTP 400 Bad Request (TenantHeaderFilter validates format)

# Attempt injection via search parameter
curl -k -X GET "https://localhost:9443/fhir-server/api/v4/Patient?name=Test' OR '1'='1" \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: acme-health"

# Expected: HTTP 200 with safe parameterized query (no injection)
```

---

## Performance Testing

### 1. Connection Pool Monitoring

```bash
# Monitor PgBouncer stats
docker exec -it pgbouncer-fhir psql -U postgres -p 6432 -d pgbouncer

SHOW POOLS;
-- Check: cl_active, cl_waiting, sv_active, sv_idle, sv_used, maxwait
-- Healthy: cl_waiting = 0, maxwait < 1s, sv_idle > 0

SHOW STATS;
-- Check: total_xact_count, total_query_count, avg_xact_time, avg_query_time

\q
```

### 2. Load Testing with Apache Bench

```bash
# Test 1: Patient read load (100 concurrent, 1000 requests)
ab -n 1000 -c 100 -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: acme-health" \
  -k "https://localhost:9443/fhir-server/api/v4/Patient/22222222-2222-2222-2222-222222222222"

# Expected: 
#   - Time per request: < 100ms (p50), < 500ms (p95)
#   - Failed requests: 0
#   - Connection pool: no waiting clients

# Test 2: Search query load
ab -n 500 -c 50 -H "Authorization: Bearer $PRACTITIONER_TOKEN" \
  -H "X-TENANT: acme-health" \
  -k "https://localhost:9443/fhir-server/api/v4/Patient?_count=10"

# Expected:
#   - Time per request: < 200ms (p50), < 1s (p95)
#   - Database cache hit ratio: > 95%
```

### 3. Database Performance

```bash
# Connect to database
docker exec -it supabase-fhir-primary psql -U postgres -d postgres

-- Check RLS policy overhead
EXPLAIN ANALYZE SELECT * FROM fhir.patient WHERE id = '22222222-2222-2222-2222-222222222222'::uuid;
-- Expected: Index Scan, execution time < 5ms

-- Check cache hit ratio
SELECT 
  sum(heap_blks_read) as heap_read,
  sum(heap_blks_hit) as heap_hit,
  sum(heap_blks_hit) / (sum(heap_blks_hit) + sum(heap_blks_read))::float * 100 as cache_hit_ratio
FROM pg_statio_user_tables;
-- Expected: cache_hit_ratio > 95%

-- Check connection count
SELECT count(*) FROM pg_stat_activity WHERE datname = 'postgres';
-- Expected: < 100 (PgBouncer multiplexing working)

-- Check slow queries
SELECT pid, now() - query_start as duration, query 
FROM pg_stat_activity 
WHERE state = 'active' AND now() - query_start > interval '5 seconds';
-- Expected: Empty (no slow queries)

\q
```

---

## Troubleshooting

### Problem 1: HTTP 400 "Missing X-TENANT header"

**Cause**: Client didn't include X-TENANT header or it's empty

**Solution**:
```bash
# Always include X-TENANT header
curl -H "X-TENANT: your-tenant-id" ...
```

### Problem 2: HTTP 403 "Tenant header does not match authenticated tenant"

**Cause**: X-TENANT header value doesn't match tenant claim in JWT

**Solution**:
```bash
# Verify JWT contains correct tenant claim
echo $TOKEN | cut -d. -f2 | base64 -D | jq '.tenant'

# Ensure X-TENANT matches JWT tenant claim
curl -H "X-TENANT: <value-from-jwt>" ...
```

### Problem 3: HTTP 404 when accessing own patient record

**Cause**: User-to-patient mapping missing in `fhir.user_patient_map`

**Solution**:
```bash
# Check mapping exists
docker exec -it supabase-fhir-primary psql -U postgres -d postgres -c \
  "SELECT * FROM fhir.user_patient_map WHERE user_sub = '<keycloak-sub>';"

# If missing, insert mapping
docker exec -it supabase-fhir-primary psql -U postgres -d postgres -c \
  "INSERT INTO fhir.user_patient_map (user_sub, patient_id, tenant_id, is_primary, active) 
   VALUES ('<keycloak-sub>', '<patient-uuid>', 'acme-health', true, true);"
```

### Problem 4: RLS denies access even with correct role

**Cause**: Session GUC not set or RLS policy misconfigured

**Solution**:
```bash
# Verify GUC is set correctly
docker exec -it supabase-fhir-primary psql -U postgres -d postgres -c \
  "SET app.current_tenant = 'acme-health'; 
   SELECT current_setting('app.current_tenant', true);"

# Check RLS policies are active
docker exec -it supabase-fhir-primary psql -U postgres -d postgres -c \
  "SELECT tablename, policyname, permissive, roles, cmd 
   FROM pg_policies WHERE schemaname = 'fhir' AND tablename = 'patient';"
```

### Problem 5: Keycloak realm not imported

**Cause**: Realm file not mounted or Keycloak failed to import

**Solution**:
```bash
# Check realm file exists
ls -la ../keycloak-main/realm-config/clini-realm.json

# Check Keycloak logs for import errors
docker logs keycloak 2>&1 | grep -i import

# Manually import realm
docker cp ../keycloak-main/realm-config/clini-realm.json keycloak:/tmp/
docker exec keycloak /opt/keycloak/bin/kc.sh import --file /tmp/clini-realm.json
```

### Problem 6: FHIR server can't connect to database

**Cause**: Database not ready, wrong credentials, or PgBouncer down

**Solution**:
```bash
# Check database is healthy
docker exec supabase-fhir-primary pg_isready -U postgres

# Check PgBouncer is running
docker exec pgbouncer-fhir psql -U postgres -p 6432 -d pgbouncer -c "SHOW POOLS;"

# Verify credentials match
docker exec ibm-fhir env | grep FHIR_DATASOURCE

# Check FHIR server logs
docker logs ibm-fhir 2>&1 | tail -100
```

---

## Monitoring & Observability

### 1. Prometheus Metrics

```bash
# Check FHIR server metrics
curl http://localhost:9443/metrics | grep fhir

# Check PgBouncer metrics
curl http://pgbouncer-fhir:9127/metrics

# Check PostgreSQL metrics
curl http://localhost:9187/metrics | grep pg_stat
```

### 2. Grafana Dashboards

Access Grafana at http://localhost:3000

**Dashboards to Monitor**:
1. **PostgreSQL Overview**: Connection count, cache hit ratio, query time
2. **PgBouncer**: Pool usage, waiting clients, transaction rate
3. **FHIR Server**: Request rate, response time, error rate
4. **Keycloak**: Token issuance, authentication failures

### 3. Alert Examples

**Critical Alerts** (should trigger immediately):
- `DatabaseConnectionExhaustion`: > 90% connections used
- `ReplicationLag`: > 60 seconds
- `FHIRHighErrorRate`: > 5% error rate
- `PgBouncerPoolSaturation`: > 90% pool used

**Warning Alerts** (investigate within 30 minutes):
- `HighDatabaseConnections`: > 180 connections
- `LowCacheHitRatio`: < 95%
- `FHIRHighResponseTime`: p95 > 5s

### 4. Audit Log Analysis

```bash
# View FHIR audit events (if Kafka enabled)
docker exec -it kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic FHIR_AUDIT \
  --from-beginning

# PostgreSQL query log
docker exec supabase-fhir-primary tail -f /var/lib/postgresql/data/log/postgresql-*.log

# Keycloak events
curl -H "Authorization: Bearer $ADMIN_TOKEN" \
  http://localhost:8080/admin/realms/clini/events?type=LOGIN&type=LOGIN_ERROR
```

---

## Performance Tuning Tips

### 1. Database Optimization

```sql
-- Add indexes for common queries
CREATE INDEX CONCURRENTLY idx_patient_tenant_active 
  ON fhir.patient(tenant_id, active) WHERE active = true;

CREATE INDEX CONCURRENTLY idx_observation_patient_date 
  ON fhir.observation(subject_patient_id, effective_datetime DESC);

-- Analyze tables after bulk import
ANALYZE fhir.patient;
ANALYZE fhir.observation;

-- Vacuum regularly
VACUUM ANALYZE fhir.patient;
```

### 2. PgBouncer Tuning

```ini
# Increase pool size if seeing waits
max_client_conn = 2000
default_pool_size = 150

# Adjust timeouts
query_timeout = 120
idle_transaction_timeout = 60
```

### 3. FHIR Server Tuning

```json
{
  "fhirServer": {
    "core": {
      "maxPageSize": 1000,
      "defaultPageSize": 50
    },
    "persistence": {
      "jdbc": {
        "enableCodeSystemsCache": true,
        "enableParameterNamesCache": true
      }
    }
  }
}
```

---

## Testing Checklist

### Initial Setup
- [ ] All services started and healthy
- [ ] Keycloak realm imported successfully
- [ ] Database migrations applied (001, 002, 003)
- [ ] Sample users created (patient, practitioner, provider)
- [ ] User-to-resource mappings exist
- [ ] CareTeam linking practitioner to patient

### Security Testing
- [ ] Patient can read own records
- [ ] Patient cannot read other patients
- [ ] Practitioner can access assigned patients only
- [ ] Provider can read all in tenant
- [ ] Provider write restrictions work
- [ ] System service account bypasses RLS
- [ ] Tenant isolation enforced
- [ ] Missing X-TENANT rejected
- [ ] Invalid tokens rejected
- [ ] Expired tokens rejected

### Performance Testing
- [ ] Connection pool < 90% utilization
- [ ] No waiting clients in PgBouncer
- [ ] Database cache hit > 95%
- [ ] Query response time < 100ms (p50)
- [ ] Search response time < 500ms (p95)
- [ ] Load test: 1000 req sustained

### Monitoring
- [ ] Prometheus scraping all targets
- [ ] Grafana dashboards showing data
- [ ] Alerts configured and tested
- [ ] Audit logs captured

---

## Next Steps

1. **Production Hardening**:
   - Enable TLS/SSL for all connections
   - Rotate secrets and credentials
   - Set up automated backups
   - Configure alerting channels (Slack, PagerDuty)

2. **Scale Testing**:
   - Test with 10,000+ patients per tenant
   - Simulate 100+ concurrent users
   - Measure performance degradation thresholds

3. **Security Audit**:
   - Penetration testing
   - OWASP Top 10 validation
   - HIPAA compliance review
   - Vulnerability scanning

4. **Operational Readiness**:
   - Disaster recovery procedures
   - Runbook for common issues
   - On-call rotation setup
   - SLA definitions

---

**Document Version**: 1.0  
**Last Updated**: 2025-10-29  
**Maintained By**: CliniVault DevOps Team
