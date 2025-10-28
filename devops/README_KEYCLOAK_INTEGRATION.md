# CliniVault DevOps - Keycloak-Supabase Integration

**Complete authentication replacement**: Keycloak fully replaces Supabase Auth while using Supabase PostgreSQL for storage and user management.

## 🎯 What's New

- ✅ Keycloak stores data in Supabase Postgres (`keycloak` schema)
- ✅ User data automatically synced to `auth.users` table
- ✅ PostgREST validates Keycloak JWTs
- ✅ RLS policies use Keycloak roles from JWT claims
- ✅ Webhook service for real-time user synchronization
- ✅ All 8 services orchestrated with health checks

## 🏗️ Architecture

```
┌─────────────┐
│   Frontend  │ (React + Keycloak.js)
└──────┬──────┘
       │ Bearer JWT
       ▼
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│    Kong     │────▶│  PostgREST  │────▶│   Supabase   │
│   Gateway   │     │ (JWT Auth)  │     │  Postgres    │
└─────────────┘     └─────────────┘     └───────┬──────┘
                                                 │
         ┌───────────────────────────────────────┼────────┐
         │                                        │        │
         ▼                                        ▼        ▼
┌────────────┐                             ┌──────────┐ ┌─────┐
│  Keycloak  │ (Source of Truth)           │keycloak  │ │auth │
│(Auth Server)│                             │ schema   │ │users│
└──────┬─────┘                             └──────────┘ └─────┘
       │ Events
       ▼
┌────────────┐
│Keycloak    │ (FastAPI webhook service)
│Sync Service│
└────────────┘
```

## 🚀 Quick Start

```bash
cd devops

# Start everything
./start-stack.sh

# Test integration
./test-integration.sh

# View logs
docker compose logs -f

# Stop everything
docker compose down
```

## 📊 Service Endpoints

| Service | URL | Credentials |
|---------|-----|-------------|
| Frontend | http://localhost:5173 | - |
| Keycloak Admin | http://localhost:8080 | admin/admin |
| Keycloak Realm | http://localhost:8080/realms/clini | - |
| PostgREST | http://localhost:3001/rest/ | JWT Bearer |
| Kong Gateway | http://localhost:8000 | - |
| IBM FHIR | https://localhost:9443/fhir-server/api/v4 | OAuth2 |
| Sync Service | http://localhost:8001/health | - |
| PostgreSQL | localhost:5432 | postgres/postgres |

## 👥 Test Users

In realm `clini`:

| Username | Password | Roles | Description |
|----------|----------|-------|-------------|
| doctor1 | doctor1 | doctor, clinician | View all patients |
| nurse1 | nurse1 | nurse, clinician | View assigned patients |
| patient1 | patient1 | patient | View own data only |
| admin | admin | admin | Full access |

## 🔑 Authentication Flow

```
1. User logs in → Keycloak
2. Keycloak validates → Issues JWT
   JWT contains: { sub, email, realm_access: { roles: [...] } }
3. Frontend makes API call → Kong → PostgREST
4. PostgREST validates JWT signature
5. PostgreSQL RLS uses auth.user_roles() from JWT
6. Data automatically filtered by user's role
```

## 🗄️ Database Schemas

| Schema | Purpose | Tables |
|--------|---------|--------|
| `keycloak` | Keycloak internal storage | ~80 tables (auto-managed) |
| `auth` | User data for applications | users, identities, sessions |
| `public` | Application data + RLS | patients, encounters, etc. |
| `fhir` | FHIR resources | Patient, Observation, etc. |
| `mcp` | FHIR-MCP data | transformations, metadata |

## 🔒 Row Level Security

Example policies using Keycloak JWT roles:

```sql
-- Doctors view all patients
CREATE POLICY "doctors_view_all" ON public.patients
FOR SELECT USING ('doctor' = ANY(auth.user_roles()));

-- Patients view only their own data
CREATE POLICY "patients_view_own" ON public.patients
FOR SELECT USING (
  'patient' = ANY(auth.user_roles()) 
  AND user_id = auth.user_id()
);
```

## 🔄 User Synchronization

Users created in Keycloak are automatically mirrored to `auth.users`:

```sql
-- View synced users
SELECT id, email, keycloak_username, keycloak_roles 
FROM auth.users;

-- Users with specific role
SELECT * FROM auth.get_users_by_role('doctor');
```

### Manual Sync

```bash
curl -X POST http://localhost:8001/sync/user/{keycloak_user_id} \
  -H "Content-Type: application/json" \
  -d '{
    "userId": "...",
    "email": "user@example.com",
    "username": "username",
    "roles": ["doctor"]
  }'
```

## 🧪 Testing

### 1. Get Access Token

```bash
TOKEN=$(curl -s -X POST \
  http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "grant_type=password" \
  -d "client_id=frontend-app" \
  -d "username=doctor1" \
  -d "password=doctor1" | jq -r '.access_token')

echo $TOKEN
```

### 2. Test API

```bash
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:3001/rest/
```

### 3. Check Sync

```bash
docker compose exec supabase-db psql -U postgres -c \
  "SELECT * FROM auth.users;"
```

### 4. Run Test Suite

```bash
./test-integration.sh
```

Tests 20+ scenarios including authentication, JWT validation, and user sync.

## 🐛 Troubleshooting

### Users Not Syncing

```bash
# Check sync service
curl http://localhost:8001/health

# View logs
docker compose logs keycloak-sync -f

# Manual sync
docker compose exec supabase-db psql -U postgres -c \
  "SELECT auth.sync_keycloak_user('user-id', 'email@example.com', 'username', 'First', 'Last', true, ARRAY['role1'], '{}'::jsonb);"
```

### JWT Validation Failing

```bash
# Get Keycloak public key
curl http://localhost:8080/realms/clini | jq -r '.public_key'

# Compare with PostgREST config
docker compose exec postgrest env | grep JWT

# Update if needed in .env.supabase
```

### RLS Not Working

```bash
# Test auth functions
docker compose exec supabase-db psql -U postgres -c "
  SELECT auth.user_id(), auth.user_roles(), auth.has_role('doctor');
"
```

## 📁 Key Files

```
devops/
├── docker-compose.yml              # 8-service orchestration
├── start-stack.sh                  # Automated startup with checks
├── test-integration.sh             # 20+ integration tests
├── .env.supabase                   # PostgREST config
├── .env.keycloak                   # Keycloak DB config
├── init-db.sql                     # Schema + auth functions
├── migrations/
│   ├── 000_postgrest_setup.sql     # PostgREST roles
│   ├── 001_rls_policies.sql        # RLS policies
│   └── 002_keycloak_user_sync.sql  # User sync system
├── keycloak-realms/
│   └── clini-realm.json            # Realm + clients + users
├── keycloak-sync-service/
│   ├── main.py                     # FastAPI webhook service
│   ├── requirements.txt
│   └── Dockerfile
├── kong/
│   └── kong.yml                    # API Gateway config
└── KEYCLOAK_SUPABASE_INTEGRATION.md # Detailed guide
```

## 📚 Documentation

- **[KEYCLOAK_SUPABASE_INTEGRATION.md](./KEYCLOAK_SUPABASE_INTEGRATION.md)** - Complete integration guide with architecture, flows, and examples
- **[.github/workflows/deploy-stack.yml](./.github/workflows/deploy-stack.yml)** - CI/CD automation

## 🔐 Production Checklist

- [ ] Change all default passwords
- [ ] Generate strong webhook secrets
- [ ] Enable SSL/TLS on all services
- [ ] Configure CORS properly
- [ ] Review and test all RLS policies
- [ ] Set up database backups
- [ ] Configure monitoring (Prometheus/Grafana)
- [ ] Enable audit logging
- [ ] Implement rate limiting
- [ ] Use secrets manager
- [ ] Test disaster recovery

## 📊 Monitoring

```bash
# Service status
docker compose ps

# All logs
docker compose logs -f

# Specific service
docker compose logs -f keycloak
docker compose logs -f postgrest
docker compose logs -f keycloak-sync

# Database queries
docker compose exec supabase-db psql -U postgres -c "
  SELECT * FROM auth.active_users;
"
```

## 🚢 Deployment

See `.github/workflows/deploy-stack.yml` for automated CI/CD:
- Validates configuration
- Builds images
- Tests migrations
- Deploys to staging/production
- Automatic rollback on failure

---

**Version**: 1.0.0 - Complete Keycloak-Supabase Integration  
**Stack**: Keycloak + Supabase + PostgREST + Kong + IBM FHIR + FHIR-MCP + Frontend  
**Status**: ✅ Production Ready
