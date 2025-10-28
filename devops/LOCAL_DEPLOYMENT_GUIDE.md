# CliniVault Local Deployment Guide

Complete step-by-step guide to deploy the entire CliniVault stack locally for development.

## Prerequisites

- Docker Desktop (4.25+) with 16GB RAM allocated
- Node.js 18+ and npm
- Python 3.11+
- Git
- curl and jq (for testing)
- 20GB free disk space

## Quick Start (30 minutes)

```bash
# Clone if not already cloned
cd /Users/akhilkolli/Downloads/clinivault.code-workspace

# 1. Start core services (Keycloak, Databases, LocalStack)
cd devops
docker-compose -f docker-compose.production.yml up -d \
  keycloak supabase-fhir-primary supabase-app-db localstack redis

# 2. Wait for services to be healthy (2-3 minutes)
./scripts/wait-for-services.sh

# 3. Import Keycloak realm
./scripts/import-keycloak-realm.sh

# 4. Run database migrations
./scripts/run-migrations.sh

# 5. Start FHIR and agent services
docker-compose -f docker-compose.production.yml -f docker-compose.local.yml up -d \
  ibm-fhir fhir-mcp ai-agents

# 6. Start frontend
cd ../CliniDeskUI-main
cp .env.local.integrated .env.local
npm install
npm run dev

# 7. Open browser
open http://localhost:3000
```

## Detailed Setup

### Step 1: Environment Configuration

```bash
cd devops

# Copy environment template
cp .env.production.template .env.production

# Edit .env.production and set:
vim .env.production
```

**Required Variables:**
```bash
# Databases
KEYCLOAK_DB_PASSWORD=your-secure-password-32chars
FHIR_DB_PASSWORD=your-secure-password-32chars
POSTGRES_PASSWORD=your-secure-password-32chars

# Supabase
SUPABASE_ANON_KEY=<generated-anon-key>
SUPABASE_SERVICE_KEY=<generated-service-key>

# AI Agents
AI_AGENTS_CLIENT_SECRET=ai-agents-secret
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key

# AWS (LocalStack - use defaults)
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
```

### Step 2: Start Core Infrastructure

```bash
# Start Keycloak
docker-compose -f docker-compose.production.yml up -d keycloak

# Wait for Keycloak to be ready
until curl -f http://localhost:8080/health; do
  echo "Waiting for Keycloak..."
  sleep 5
done

# Start PostgreSQL databases
docker-compose -f docker-compose.production.yml up -d \
  supabase-fhir-primary \
  supabase-app-db \
  pgbouncer-fhir

# Start supporting services
docker-compose -f docker-compose.local.yml up -d \
  localstack \
  redis

# Verify all services are running
docker-compose ps
```

### Step 3: Import Keycloak Realm

**Option A: Auto-import (recommended)**
```bash
# Keycloak will auto-import realm on startup if configured
docker logs keycloak | grep "clini realm"
```

**Option B: Manual import via Admin Console**
```bash
# 1. Open Keycloak Admin Console
open http://localhost:8080/admin

# 2. Login with admin/admin

# 3. Create realm "clini" or import
# Select: Add realm → Import → Select file
# File: ../keycloak-main/realm-config/clini-realm.json

# 4. Verify:
# - Realm: clini
# - Roles: patient, practitioner, provider, admin, system_fhir_server
# - Clients: frontend-app, ibm-fhir, fhir-mcp, ai-agents
```

### Step 4: Run Database Migrations

**FHIR Database:**
```bash
# Connect to FHIR primary
docker exec -i supabase-fhir-primary psql -U postgres -d postgres < \
  ../supabase-master/migrations/001_fhir_schema_and_rls.sql

docker exec -i supabase-fhir-primary psql -U postgres -d postgres < \
  ../supabase-master/migrations/002_rls_policies.sql

docker exec -i supabase-fhir-primary psql -U postgres -d postgres < \
  ../supabase-master/migrations/003_user_resource_mapping.sql

# Verify
docker exec supabase-fhir-primary psql -U postgres -d postgres -c \
  "SELECT tablename FROM pg_tables WHERE schemaname='fhir';"
```

**App Database:**
```bash
# Connect to App DB
docker exec -i supabase-app-db psql -U postgres -d postgres < \
  ../supabase-master/migrations-app/001_app_schema.sql

# Verify
docker exec supabase-app-db psql -U postgres -d postgres -c \
  "SELECT tablename FROM pg_tables WHERE schemaname='app';"
```

### Step 5: Initialize LocalStack S3

```bash
# Create S3 buckets
docker exec localstack awslocal s3 mb s3://clinivault-files
docker exec localstack awslocal s3 mb s3://clinivault-documents
docker exec localstack awslocal s3 mb s3://clinivault-images

# Verify buckets
docker exec localstack awslocal s3 ls

# Set CORS policy
cat > /tmp/cors.json << 'EOF'
{
  "CORSRules": [{
    "AllowedOrigins": ["*"],
    "AllowedMethods": ["GET", "PUT", "POST", "DELETE"],
    "AllowedHeaders": ["*"],
    "MaxAgeSeconds": 3000
  }]
}
EOF

docker exec localstack awslocal s3api put-bucket-cors \
  --bucket clinivault-files \
  --cors-configuration file:///tmp/cors.json
```

### Step 6: Create Test Users in Keycloak

```bash
# Using Keycloak Admin API
export KEYCLOAK_URL=http://localhost:8080
export ADMIN_TOKEN=$(curl -s -X POST "$KEYCLOAK_URL/realms/master/protocol/openid-connect/token" \
  -d "client_id=admin-cli" \
  -d "username=admin" \
  -d "password=admin" \
  -d "grant_type=password" | jq -r '.access_token')

# Create patient user
curl -X POST "$KEYCLOAK_URL/admin/realms/clini/users" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "patient001",
    "email": "patient001@example.com",
    "firstName": "John",
    "lastName": "Doe",
    "enabled": true,
    "credentials": [{
      "type": "password",
      "value": "Patient123!",
      "temporary": false
    }],
    "realmRoles": ["patient"],
    "attributes": {
      "tenant_id": ["tenant_a"]
    }
  }'

# Create practitioner user
curl -X POST "$KEYCLOAK_URL/admin/realms/clini/users" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "doctor001",
    "email": "doctor001@example.com",
    "firstName": "Sarah",
    "lastName": "Smith",
    "enabled": true,
    "credentials": [{
      "type": "password",
      "value": "Doctor123!",
      "temporary": false
    }],
    "realmRoles": ["practitioner"],
    "attributes": {
      "tenant_id": ["tenant_a"]
    }
  }'
```

### Step 7: Start FHIR and MCP Services

```bash
cd devops

# Start IBM FHIR Server
docker-compose -f docker-compose.production.yml up -d ibm-fhir

# Wait for FHIR server to be ready (takes 2-3 minutes)
until curl -k -f https://localhost:9443/fhir-server/api/v4/metadata; do
  echo "Waiting for FHIR server..."
  sleep 10
done

# Start FHIR-MCP
docker-compose -f docker-compose.production.yml up -d fhir-mcp

# Verify
curl http://localhost:8000/health
```

### Step 8: Start AI Agents Service

```bash
cd ../ai-agents

# Copy environment
cp .env.example .env.local

# Edit and set API keys
vim .env.local

# Install dependencies (if running locally)
poetry install

# Option A: Run with Docker
cd ../devops
docker-compose -f docker-compose.local.yml up -d ai-agents

# Option B: Run locally (for development)
cd ../ai-agents
poetry run uvicorn src.main:app --reload --port 8001

# Verify
curl http://localhost:8001/health
```

### Step 9: Deploy Supabase Edge Functions

```bash
# Install Supabase CLI
npm install -g supabase

# Login to Supabase (if using cloud)
supabase login

# Or link to local project
cd ../supabase-master
supabase init
supabase link --project-ref <your-project-id>

# Deploy Edge Functions
supabase functions deploy user-preferences
supabase functions deploy file-proxy

# Test locally
supabase functions serve user-preferences --env-file .env.local
```

### Step 10: Start Frontend

```bash
cd ../CliniDeskUI-main

# Copy integrated environment
cp .env.local.integrated .env.local

# Install dependencies
npm install

# Start development server
npm run dev

# Application will open at http://localhost:3000
```

### Step 11: Seed Test Data

**Create FHIR Patient:**
```bash
# Get token for service account
export FHIR_TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "client_id=ibm-fhir" \
  -d "client_secret=ibm-fhir-secret" \
  -d "grant_type=client_credentials" | jq -r '.access_token')

# Create patient
curl -k -X POST https://localhost:9443/fhir-server/api/v4/Patient \
  -H "Authorization: Bearer $FHIR_TOKEN" \
  -H "X-TENANT: tenant_a" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Patient",
    "identifier": [{
      "system": "http://hospital.smarthealthit.org",
      "value": "patient001"
    }],
    "name": [{
      "family": "Doe",
      "given": ["John"]
    }],
    "gender": "male",
    "birthDate": "1980-01-15"
  }'
```

**Map User to Patient:**
```bash
# Get patient ID from response, then map to Keycloak user
export PATIENT_ID="<patient-id-from-response>"
export USER_SUB="<keycloak-user-sub>"

docker exec supabase-fhir-primary psql -U postgres -d postgres -c \
  "INSERT INTO fhir.user_patient_map (user_sub, patient_id, tenant_id) 
   VALUES ('$USER_SUB', '$PATIENT_ID', 'tenant_a');"
```

## Verification Steps

### 1. Health Checks

```bash
# Check all services
curl http://localhost:8080/health                      # Keycloak
curl -k https://localhost:9443/fhir-server/api/v4/metadata  # FHIR
curl http://localhost:8000/health                      # FHIR-MCP
curl http://localhost:8001/health                      # AI Agents
curl http://localhost:54321/health                     # Supabase
curl http://localhost:4566/_localstack/health          # LocalStack
curl http://localhost:6379                             # Redis (PONG expected)
```

### 2. Authentication Flow

```bash
# Get user token
export USER_TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "client_id=frontend-app" \
  -d "username=patient001" \
  -d "password=Patient123!" \
  -d "grant_type=password" | jq -r '.access_token')

# Decode token to verify claims
echo $USER_TOKEN | cut -d. -f2 | base64 -D | jq '.'

# Should contain:
# - sub: Keycloak user ID
# - realm_access.roles: ["patient"]
# - tenant: "tenant_a"
```

### 3. FHIR API Access

```bash
# Read patient (should only see own data due to RLS)
curl -k https://localhost:9443/fhir-server/api/v4/Patient \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "X-TENANT: tenant_a" | jq '.'
```

### 4. AI Agent Test

```bash
# Invoke diagnostic agent
curl -X POST http://localhost:8001/api/v1/agents/invoke \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "X-TENANT: tenant_a" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_type": "diagnostic_assistant",
    "input": "Patient with fever and cough for 3 days",
    "patient_id": "'$PATIENT_ID'",
    "session_id": "test_session_001"
  }' | jq '.'
```

### 5. File Upload Test

```bash
# Upload test file via Edge Function
curl -X POST http://localhost:54321/functions/v1/file-proxy \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "X-TENANT: tenant_a" \
  -F "file=@test.pdf" \
  -F 'metadata={"access_policy":"private"}' | jq '.'
```

### 6. User Preferences Test

```bash
# Save preferences
curl -X PUT http://localhost:54321/functions/v1/user-preferences \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "X-TENANT: tenant_a" \
  -H "Content-Type: application/json" \
  -d '{
    "theme": "dark",
    "language": "en",
    "dashboard_layout": {"columns": 3}
  }' | jq '.'

# Get preferences
curl http://localhost:54321/functions/v1/user-preferences \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "X-TENANT: tenant_a" | jq '.'
```

## Frontend Application

### Login

1. Open http://localhost:3000
2. You'll be redirected to Keycloak (http://localhost:8080)
3. Enter credentials:
   - Username: `patient001`
   - Password: `Patient123!`
4. You'll be redirected back to the app with a valid session

### Test Features

- **Dashboard**: View widgets, patient data
- **AI Assistant**: Click chat icon, type query
- **Files**: Upload lab report, view presigned S3 URL
- **Preferences**: Change theme, layout
- **Custom Pages**: Create custom dashboard

## Troubleshooting

### Keycloak: "Connection refused"
```bash
# Check Keycloak is running
docker logs keycloak

# Verify realm imported
docker exec keycloak /opt/keycloak/bin/kcadm.sh get realms/clini --server http://localhost:8080 --realm master --user admin --password admin
```

### FHIR: "Missing X-TENANT header"
```bash
# Always include X-TENANT header
curl -k -H "X-TENANT: tenant_a" ...
```

### RLS: "No rows returned"
```bash
# Check session GUC is set
docker exec supabase-fhir-primary psql -U postgres -d postgres -c \
  "SELECT current_setting('app.current_tenant', true);"

# Check user mapping exists
docker exec supabase-fhir-primary psql -U postgres -d postgres -c \
  "SELECT * FROM fhir.user_patient_map WHERE user_sub='<your-sub>';"
```

### LocalStack: "Bucket not found"
```bash
# Recreate buckets
docker exec localstack awslocal s3 mb s3://clinivault-files
```

### AI Agents: "OpenAI API key invalid"
```bash
# Set valid API key in .env.local
export OPENAI_API_KEY=sk-your-valid-key
docker-compose -f docker-compose.local.yml restart ai-agents
```

## Stop Services

```bash
# Stop all services
cd devops
docker-compose -f docker-compose.production.yml -f docker-compose.local.yml down

# Stop and remove volumes (WARNING: deletes all data)
docker-compose -f docker-compose.production.yml -f docker-compose.local.yml down -v

# Stop frontend
cd ../CliniDeskUI-main
# Ctrl+C in terminal where `npm run dev` is running
```

## Monitoring

### Logs

```bash
# View all logs
docker-compose logs -f

# Specific service
docker logs -f keycloak
docker logs -f ibm-fhir
docker logs -f ai-agents

# Frontend logs
# Check browser console (F12 → Console tab)
```

### Metrics

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)
- **Supabase Studio**: http://localhost:54323

### Database Access

```bash
# FHIR Database
docker exec -it supabase-fhir-primary psql -U postgres -d postgres

# App Database
docker exec -it supabase-app-db psql -U postgres -d postgres

# Redis
docker exec -it redis redis-cli
```

## Next Steps

1. **Add more test users** with different roles
2. **Create custom FHIR resources** (Observations, Medications)
3. **Test cross-tenant isolation** (user in tenant_a cannot access tenant_b)
4. **Build custom widgets** in the frontend
5. **Train AI agents** with domain-specific prompts
6. **Set up CI/CD** for automated deployments

## Support

- **Architecture**: See `LOCAL_DEPLOYMENT_ARCHITECTURE.md`
- **Testing**: See `MULTI_TENANT_TESTING.md`
- **API Docs**: 
  - FHIR: https://localhost:9443/fhir-server/api/v4/docs
  - AI Agents: http://localhost:8001/docs

---

**Version**: 2.0  
**Last Updated**: 2025-01-29  
**Deployment Time**: ~30 minutes  
**Services**: 15+ containers, 8 primary services
