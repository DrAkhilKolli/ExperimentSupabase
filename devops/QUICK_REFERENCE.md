# Multi-Tenant FHIR Quick Reference Card

## 🚀 Quick Start

```bash
# 1. Set environment variables
cp devops/.env.production.template devops/.env.production
vim devops/.env.production

# 2. Start services
cd devops
docker-compose -f docker-compose.production.yml up -d

# 3. Wait for health checks (2-3 min)
docker-compose -f docker-compose.production.yml ps

# 4. Verify setup
curl http://localhost:8080/realms/clini | jq '.realm'  # Should return "clini"
curl -k https://localhost:9443/fhir-server/api/v4/metadata | jq '.resourceType'  # Should return "CapabilityStatement"
```

---

## 🔑 Key Endpoints

| Service | URL | Purpose |
|---------|-----|---------|
| Keycloak | http://localhost:8080 | Authentication & user management |
| FHIR Server | https://localhost:9443/fhir-server/api/v4 | FHIR R4 API |
| Grafana | http://localhost:3000 | Monitoring dashboards |
| Prometheus | http://localhost:9090 | Metrics collection |
| Alertmanager | http://localhost:9093 | Alert management |

---

## 👥 Roles & Permissions

| Role | Access | Use Case |
|------|--------|----------|
| `patient` | Own records only | Patient portal users |
| `practitioner` | Assigned patients (CareTeam) | Doctors, nurses treating patients |
| `provider` | All patients in tenant (read) | Org admins, office managers |
| `admin` | All tenants (full access) | System administrators |
| `system_fhir_server` | Bypass all RLS | Service accounts, bulk operations |

---

## 📝 Common cURL Commands

### Get Token (Patient)
```bash
export PATIENT_TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "client_id=frontend-app" \
  -d "username=john.doe" \
  -d "password=Patient123!" \
  -d "grant_type=password" | jq -r '.access_token')
```

### Read Patient (with tenant)
```bash
curl -k -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: tenant_a" \
  https://localhost:9443/fhir-server/api/v4/Patient/123
```

### Search Observations
```bash
curl -k -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "X-TENANT: tenant_a" \
  "https://localhost:9443/fhir-server/api/v4/Observation?patient=123&_count=10"
```

### Create Observation (Practitioner)
```bash
curl -k -X POST \
  -H "Authorization: Bearer $PRACTITIONER_TOKEN" \
  -H "X-TENANT: tenant_a" \
  -H "Content-Type: application/fhir+json" \
  https://localhost:9443/fhir-server/api/v4/Observation \
  -d '{
    "resourceType": "Observation",
    "status": "final",
    "code": {"coding": [{"system": "http://loinc.org", "code": "8867-4"}]},
    "subject": {"reference": "Patient/123"},
    "valueQuantity": {"value": 72, "unit": "beats/min"}
  }'
```

---

## �️ Troubleshooting

### Issue: "Missing X-TENANT header"
**Solution**: Always include `-H "X-TENANT: tenant_a"` in requests

### Issue: HTTP 403 Forbidden
**Check**:
1. Token is valid: `echo $TOKEN | cut -d. -f2 | base64 -D | jq`
2. User has correct role: Check `realm_access.roles` in token
3. User-resource mapping exists: Query `fhir.user_patient_map` table

### Issue: RLS denies access
**Check**:
1. Session GUC set: `SELECT current_setting('app.current_tenant', true);`
2. Policies active: `SELECT * FROM pg_policies WHERE schemaname='fhir' AND tablename='patient';`
3. Mapping exists: `SELECT * FROM fhir.user_patient_map WHERE user_sub='<keycloak-sub>';`

### Issue: FHIR server can't connect to DB
**Check**:
1. PgBouncer healthy: `docker exec pgbouncer-fhir psql -U postgres -p 6432 -d pgbouncer -c "SHOW POOLS;"`
2. PostgreSQL healthy: `docker exec supabase-fhir-primary pg_isready`
3. Password correct: Verify `FHIR_DB_PASSWORD` in `.env.production`

---

## �️ Database Quick Access

```bash
# Connect to FHIR database
docker exec -it supabase-fhir-primary psql -U postgres -d postgres

# Common queries
SELECT * FROM fhir.patient LIMIT 5;
SELECT * FROM fhir.user_patient_map;
SELECT * FROM fhir.careteam WHERE status='active';
SELECT * FROM pg_policies WHERE schemaname='fhir';

# Set session variables (test RLS)
SET app.current_tenant = 'tenant_a';
SET request.jwt.claim.sub = '11111111-1111-1111-1111-111111111111';
SET request.jwt.claim.realm_access = '{"roles": ["patient"]}';
SELECT * FROM fhir.patient;  -- Should only see patient's own record
```

---

## 📊 Monitoring Queries

```bash
# Check PgBouncer pools
docker exec pgbouncer-fhir psql -U postgres -p 6432 -d pgbouncer -c "SHOW POOLS;"

# Check PostgreSQL connections
docker exec supabase-fhir-primary psql -U postgres -d postgres -c \
  "SELECT count(*), state FROM pg_stat_activity GROUP BY state;"

# Cache hit ratio
docker exec supabase-fhir-primary psql -U postgres -d postgres -c \
  "SELECT sum(heap_blks_hit) / (sum(heap_blks_hit) + sum(heap_blks_read))::float * 100 AS cache_hit_ratio FROM pg_statio_user_tables;"

# Slow queries
docker exec supabase-fhir-primary psql -U postgres -d postgres -c \
  "SELECT pid, now() - query_start as duration, query FROM pg_stat_activity WHERE state = 'active' AND now() - query_start > interval '5 seconds';"
```

---

## 🔐 Security Checklist

- [ ] X-TENANT header required and validated
- [ ] JWT tokens expire (15 min default)
- [ ] RLS policies enforce tenant isolation
- [ ] User-resource mappings verified
- [ ] TLS/SSL enabled for all connections
- [ ] Passwords rotated from defaults
- [ ] Service account tokens secured
- [ ] Audit logging enabled

---

## 📁 Key Files

```
keycloak-main/realm-config/
  └── clini-realm.json                          # Keycloak realm with roles/clients

FHIR-main/
  └── fhir-server/
      ├── liberty-config/config/default/
      │   └── fhir-server-config.json           # FHIR OAuth config
      └── src/main/java/org/clinivault/fhir/interceptors/
          └── TenantHeaderFilter.java           # Tenant validation filter

supabase-master/migrations/
  ├── 001_fhir_schema_and_rls.sql               # Database schema
  ├── 002_rls_policies.sql                      # 40+ RLS policies
  └── 003_user_resource_mapping.sql             # User mapping tables

devops/
  ├── docker-compose.production.yml             # Multi-tenant orchestration
  ├── MULTI_TENANT_ARCHITECTURE_SUMMARY.md      # Complete architecture doc
  ├── MULTI_TENANT_TESTING.md                   # Testing guide with examples
  └── DEPLOYMENT_CHECKLIST.md                   # Step-by-step deployment
```

---

## 📚 Documentation

- **Architecture**: See `devops/MULTI_TENANT_ARCHITECTURE_SUMMARY.md`
- **Testing**: See `devops/MULTI_TENANT_TESTING.md` (600+ lines with test cases)
- **Deployment**: See `devops/DEPLOYMENT_CHECKLIST.md`
- **Operations**: See `devops/PRODUCTION_ARCHITECTURE.md`

---

## 📈 Performance Targets

| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| Request p50 | < 100ms | > 500ms |
| Request p95 | < 500ms | > 2s |
| Error rate | < 0.1% | > 1% |
| DB connections | < 180 | > 270 (90%) |
| Cache hit ratio | > 95% | < 90% |
| Replication lag | < 5s | > 60s |
| PgBouncer wait | 0 clients | > 10 clients |

---

**Multi-Tenant FHIR Version**: 2.0  
**Last Updated**: 2025-01-29  
**Print**: Letter size, double-sided recommended


## 🗄️ Database Access

### Connect to Database

```bash
# As superuser
docker compose exec supabase-db psql -U postgres

# As keycloak user
docker compose exec supabase-db psql -U keycloak_user -d postgres

# As fhir user
docker compose exec supabase-db psql -U fhir_user -d postgres
```

### Check Schemas

```sql
-- List all schemas
\dn

-- Set search path
SET search_path TO fhir;

-- List tables in current schema
\dt

-- Check user permissions
\du
```

## 🐛 Troubleshooting

### Check Service Health

```bash
# All services status
docker compose ps

# Check specific service logs
docker compose logs keycloak -f
docker compose logs ibm-fhir --tail=100

# Check database connectivity
docker compose exec supabase-db pg_isready -U postgres

# Verify Keycloak realm
curl http://localhost:8080/realms/clini/.well-known/openid-configuration | jq
```

### Common Issues

**Keycloak realm not imported:**
```bash
# Check volume mount
docker compose exec keycloak ls -la /opt/keycloak/data/import

# Manually import
docker compose exec keycloak /opt/keycloak/bin/kc.sh import \
  --file /opt/keycloak/data/import/clini-realm.json
```

**Token validation fails:**
```bash
# Verify JWKS is accessible
curl http://localhost:8080/realms/clini/protocol/openid-connect/certs | jq

# Check IBM FHIR config
docker compose exec ibm-fhir cat /opt/ol/wlp/usr/servers/fhir-server/config/default/fhir-server-config.json
```

**Database connection issues:**
```bash
# Check database logs
docker compose logs supabase-db --tail=50

# Verify schemas exist
docker compose exec supabase-db psql -U postgres -c "\dn"

# Check user access
docker compose exec supabase-db psql -U fhir_user -d postgres -c "SELECT current_schema();"
```

## 📁 Important Files

```
devops/
├── docker-compose.yml                      # Main orchestration
├── init-db.sql                             # Database initialization
├── start-stack.sh                          # Automated startup
├── stop-stack.sh                           # Graceful shutdown
├── .env.keycloak                           # Keycloak configuration
├── .env.fhir-main                          # IBM FHIR configuration
├── .env.fhir-mcp                           # FHIR-MCP configuration
├── keycloak-realms/
│   └── clini-realm.json                    # Realm definition (auto-imported)
├── ibm-fhir-config/
│   ├── fhir-server-config.json             # IBM FHIR server config
│   └── smart-on-fhir-capability.json       # Capability statement
├── README.md                               # Full documentation
├── SMART_ON_FHIR_INTEGRATION.md            # Integration guide
└── ENVIRONMENT_VARIABLES.md                # Configuration reference
```

## 🔄 Common Workflows

### Add New User

1. Login to Keycloak Admin Console: http://localhost:8080/admin
2. Select realm: `clini`
3. Navigate to Users → Add User
4. Set credentials and roles

### Add New Role

1. Keycloak Admin → Roles → Create Role
2. Update `clini-realm.json` for persistence
3. Assign to users or clients

### Test FHIR Resource Creation

```bash
# Get token
TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "client_id=fhir-mcp" \
  -d "client_secret=fhir-mcp-secret" \
  -d "grant_type=password" \
  -d "username=doctor1" \
  -d "password=doctor123" | jq -r '.access_token')

# Create Patient
curl -k -X POST https://localhost:9443/fhir-server/api/v4/Patient \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Patient",
    "name": [{"family": "Doe", "given": ["John"]}],
    "gender": "male",
    "birthDate": "1980-01-01"
  }'
```

## 📚 Documentation Links

- [Full README](./README.md)
- [SMART-on-FHIR Integration Guide](./SMART_ON_FHIR_INTEGRATION.md)
- [Environment Variables Reference](./ENVIRONMENT_VARIABLES.md)
- [Copilot Context](../.copilot-start-context.md)

---

**Quick Help**: Run `./start-stack.sh` to get started!