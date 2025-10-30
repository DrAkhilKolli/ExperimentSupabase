# Supabase Complete Stack for CliniVault

This directory contains the official Supabase self-hosted stack configuration integrated with CliniVault platform.

## 🏗️ Architecture

### Core Services (14 containers)

1. **supabase-db** - PostgreSQL 15.8.1 database with all Supabase extensions
2. **supabase-pooler** - Supavisor connection pooler for efficient database connections
3. **supabase-kong** - Kong API Gateway routing all Supabase APIs
4. **supabase-auth** - GoTrue authentication server (JWT, OAuth, email/phone)
5. **supabase-rest** - PostgREST auto-generated REST API
6. **supabase-realtime** - WebSocket server for database change events
7. **supabase-storage** - File storage API with S3 compatibility
8. **supabase-imgproxy** - Image transformation service
9. **supabase-meta** - Database metadata API (for Studio)
10. **supabase-edge-functions** - Deno-based serverless functions runtime
11. **supabase-analytics** - Logflare for logs and analytics
12. **supabase-vector** - Log collection and routing
13. **supabase-studio** - Web-based admin dashboard
14. **supabase-mail** - MailHog SMTP server (development only)

## 🚀 Quick Start

### 1. Start All Services

```bash
cd /Users/akhilkolli/Downloads/clinivault.code-workspace/devops/local
docker compose -f docker-compose.supabase.yml up -d
```

### 2. Access the Services

| Service | URL | Credentials |
|---------|-----|-------------|
| Studio Dashboard | http://localhost:54323 | Username: `supabase`<br>Password: `this_password_is_insecure_and_should_be_updated` |
| Kong API Gateway | http://localhost:8000 | API Keys in `.env` |
| Analytics/Logs | http://localhost:4000 | - |
| Mail UI (MailHog) | http://localhost:8025 | - |
| Database (Direct) | postgresql://postgres:devpassword123@localhost:5432/postgres | - |
| Database (Pooled) | postgresql://postgres.clinivault-tenant-id:devpassword123@localhost:6543/postgres | - |

### 3. API Endpoints

All APIs are exposed through Kong on port 8000:

- **REST API**: http://localhost:8000/rest/v1/
- **Auth API**: http://localhost:8000/auth/v1/
- **Storage API**: http://localhost:8000/storage/v1/
- **Realtime**: ws://localhost:8000/realtime/v1/
- **Edge Functions**: http://localhost:8000/functions/v1/

### 4. API Keys

From `.env` file:

```bash
# Anonymous key (for client-side)
ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0

# Service role key (for server-side, bypasses RLS)
SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImV4cCI6MTk4MzgxMjk5Nn0.EGIM96RAZx35lJzdJsyH-qQwv8Hdp7fsn3W0YpN81IU
```

## 🔧 Configuration

### Environment Variables

All configuration is in `.env` file. Key variables:

```bash
# Database
POSTGRES_PASSWORD=devpassword123
POSTGRES_PORT=5432

# JWT & API Keys
JWT_SECRET=super-secret-jwt-token-with-at-least-32-characters-long
ANON_KEY=<your-anon-key>
SERVICE_ROLE_KEY=<your-service-role-key>

# Connection Pooler
POOLER_PROXY_PORT_TRANSACTION=6543
POOLER_TENANT_ID=clinivault-tenant-id

# Studio Dashboard
DASHBOARD_USERNAME=supabase
DASHBOARD_PASSWORD=this_password_is_insecure_and_should_be_updated
```

### Generating New API Keys

1. Visit https://supabase.com/docs/guides/self-hosting/docker#generate-api-keys
2. Use your JWT_SECRET to generate new anon and service_role keys
3. Update `.env` file with new keys
4. Restart services: `docker compose -f docker-compose.supabase.yml restart`

## 📦 Database Access

### Option 1: Direct Connection (Session Mode)

```bash
psql 'postgresql://postgres:devpassword123@localhost:5432/postgres'
```

### Option 2: Pooled Connection (Transaction Mode)

```bash
psql 'postgresql://postgres.clinivault-tenant-id:devpassword123@localhost:6543/postgres'
```

**Note**: The pooled connection requires tenant ID prefix (`postgres.clinivault-tenant-id`).

### Option 3: Via Studio UI

1. Open http://localhost:54323
2. Navigate to SQL Editor or Table Editor

## 🔌 Using Edge Functions

Edge Functions are stored in `volumes/functions/`. Example structure:

```
volumes/functions/
├── hello/
│   └── index.ts
└── main/
    └── index.ts
```

### Example Function (`volumes/functions/hello/index.ts`):

```typescript
import { serve } from "https://deno.land/std@0.168.0/http/server.ts"

serve(async (req) => {
  const { name } = await req.json()
  const data = {
    message: `Hello ${name}!`,
  }

  return new Response(
    JSON.stringify(data),
    { headers: { "Content-Type": "application/json" } },
  )
})
```

### Invoke Function:

```bash
curl -i --location --request POST 'http://localhost:8000/functions/v1/hello' \
  --header 'Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0' \
  --header 'Content-Type: application/json' \
  --data '{"name":"CliniVault"}'
```

### Reload Functions:

```bash
docker compose -f docker-compose.supabase.yml restart supabase-edge-functions --no-deps
```

## 🗄️ Storage

### Local File Storage

Files are stored in `volumes/storage/` by default.

### Upload File:

```bash
curl -X POST \
  'http://localhost:8000/storage/v1/object/bucket-name/file.txt' \
  -H 'Authorization: Bearer YOUR_SERVICE_ROLE_KEY' \
  -H 'Content-Type: text/plain' \
  --data-binary '@/path/to/file.txt'
```

### List Files:

```bash
curl 'http://localhost:8000/storage/v1/object/list/bucket-name' \
  -H 'Authorization: Bearer YOUR_ANON_KEY'
```

## 📧 Email (Development)

MailHog captures all emails sent by Supabase Auth:

- **SMTP**: localhost:2500
- **Web UI**: http://localhost:8025

View signup confirmations, password resets, etc. in the MailHog UI.

## 🔐 Security Checklist

### ⚠️ BEFORE PRODUCTION:

1. **Change Database Password**:
   ```bash
   POSTGRES_PASSWORD=<strong-random-password>
   ```

2. **Generate New JWT Secret** (40+ characters):
   ```bash
   JWT_SECRET=<new-secret>
   ```

3. **Generate New API Keys** using new JWT_SECRET:
   - ANON_KEY
   - SERVICE_ROLE_KEY

4. **Change Dashboard Credentials**:
   ```bash
   DASHBOARD_USERNAME=admin
   DASHBOARD_PASSWORD=<strong-password>
   ```

5. **Update Crypto Keys**:
   ```bash
   PG_META_CRYPTO_KEY=<32-char-key>
   VAULT_ENC_KEY=<32-char-key>
   SECRET_KEY_BASE=<64-char-key>
   ```

6. **Configure SMTP** (replace MailHog):
   ```bash
   SMTP_HOST=smtp.sendgrid.net
   SMTP_PORT=587
   SMTP_USER=apikey
   SMTP_PASS=<your-sendgrid-api-key>
   ```

7. **Set Production Site URL**:
   ```bash
   SITE_URL=https://your-domain.com
   SUPABASE_PUBLIC_URL=https://api.your-domain.com
   ```

## 🔄 Maintenance

### View Logs

```bash
# All services
docker compose -f docker-compose.supabase.yml logs -f

# Specific service
docker compose -f docker-compose.supabase.yml logs -f supabase-db
docker compose -f docker-compose.supabase.yml logs -f supabase-auth
```

### Check Service Health

```bash
docker compose -f docker-compose.supabase.yml ps
```

### Restart Services

```bash
# All services
docker compose -f docker-compose.supabase.yml restart

# Specific service
docker compose -f docker-compose.supabase.yml restart supabase-studio --no-deps
```

### Stop All Services

```bash
docker compose -f docker-compose.supabase.yml down
```

### Destroy All Data (⚠️ CAUTION)

```bash
docker compose -f docker-compose.supabase.yml down -v
```

### Update Services

1. Check for new versions: https://github.com/supabase/supabase/releases
2. Update image tags in `docker-compose.supabase.yml`
3. Pull new images:
   ```bash
   docker compose -f docker-compose.supabase.yml pull
   ```
4. Restart with new images:
   ```bash
   docker compose -f docker-compose.supabase.yml up -d
   ```

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check database is running
docker compose -f docker-compose.supabase.yml ps supabase-db

# Check database logs
docker compose -f docker-compose.supabase.yml logs supabase-db

# Test connection
docker exec supabase-db pg_isready -U postgres
```

### Studio Not Loading

```bash
# Check Studio logs
docker compose -f docker-compose.supabase.yml logs supabase-studio

# Check Meta service (required by Studio)
docker compose -f docker-compose.supabase.yml logs supabase-meta

# Check Analytics service (required by Studio)
docker compose -f docker-compose.supabase.yml logs supabase-analytics
```

### API Gateway Issues

```bash
# Check Kong logs
docker compose -f docker-compose.supabase.yml logs supabase-kong

# Test Kong health
curl -i http://localhost:8000/
```

### Storage Not Working

```bash
# Check Storage API logs
docker compose -f docker-compose.supabase.yml logs supabase-storage

# Check ImgProxy logs
docker compose -f docker-compose.supabase.yml logs supabase-imgproxy

# Verify storage directory permissions
ls -la volumes/storage/
```

## 📚 Documentation

- **Supabase Docs**: https://supabase.com/docs
- **Self-Hosting Guide**: https://supabase.com/docs/guides/self-hosting/docker
- **API Reference**: https://supabase.com/docs/reference
- **PostgREST Docs**: https://postgrest.org/
- **Kong Docs**: https://docs.konghq.com/

## 🔗 Integration with CliniVault

This Supabase stack integrates with CliniVault components:

- **Keycloak**: Use Supabase Auth + Keycloak for federated identity
- **FHIR Server**: Store FHIR metadata in Supabase
- **FHIR-MCP**: Use Supabase Storage for bulk exports
- **CliniDeskUI**: Connect frontend to Supabase APIs

### Example: Connect CliniDeskUI to Supabase

```typescript
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(
  'http://localhost:8000',
  'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0'
)

// Use Supabase for patient portal data
const { data, error } = await supabase
  .from('patients')
  .select('*')
  .eq('user_id', userId)
```

## 🎯 Next Steps

1. ✅ Start all services
2. ✅ Access Studio dashboard
3. ✅ Test REST API endpoints
4. ✅ Create your first table via Studio
5. ✅ Test authentication flow
6. ✅ Upload a file to Storage
7. ✅ Deploy an Edge Function
8. ✅ Configure RLS policies
9. ✅ Set up Realtime subscriptions
10. ✅ Integrate with CliniVault components

---

**Last Updated**: October 29, 2025
**Supabase Version**: Latest stable (2025.10.27)
**Documentation**: https://github.com/supabase/supabase/tree/master/docker
