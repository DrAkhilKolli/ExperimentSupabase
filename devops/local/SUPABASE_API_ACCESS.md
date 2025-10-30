# Supabase API Access Guide

## Status: ✅ All Backend Services Operational

Your Supabase stack is **fully functional** for backend operations. The Studio UI has limited functionality in local-only mode, but all APIs work correctly.

## Working Services & Access Points

### 1. Database Access
**PostgreSQL Database** - Fully operational
```bash
# Direct connection
psql -h localhost -p 5432 -U postgres -d postgres
Password: devpassword123

# Check schemas
\dn

# Available schemas:
# - public (tables)
# - auth (authentication)
# - storage (file storage)
# - realtime (websockets)
```

### 2. REST API (PostgREST)
**Direct table access via REST**
```bash
# List all tables in public schema
curl http://localhost:8000/rest/v1/

# Query data (example if you have a 'users' table)
curl http://localhost:8000/rest/v1/users \
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0"

# Insert data
curl -X POST http://localhost:8000/rest/v1/users \
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0" \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "name": "Test User"}'
```

### 3. Authentication API (GoTrue)
**User signup, login, token management**
```bash
# Sign up a new user
curl -X POST http://localhost:8000/auth/v1/signup \
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secure-password"}'

# Login
curl -X POST http://localhost:8000/auth/v1/token?grant_type=password \
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secure-password"}'
```

### 4. Storage API
**File upload and management**
```bash
# Create a bucket (admin operation)
curl -X POST http://localhost:8000/storage/v1/bucket \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImV4cCI6MTk4MzgxMjk5Nn0.EGIM96RAZx35lJzdJsyH-qQwv8Hdp7fsn3W0YpN81IU" \
  -H "Content-Type: application/json" \
  -d '{"id": "documents", "name": "documents", "public": false}'

# Upload a file
curl -X POST http://localhost:8000/storage/v1/object/documents/test.txt \
  -H "Authorization: Bearer YOUR_USER_TOKEN" \
  -F "file=@/path/to/local/file.txt"

# List files in bucket
curl http://localhost:8000/storage/v1/object/list/documents \
  -H "Authorization: Bearer YOUR_USER_TOKEN"
```

### 5. Database Schema API (pg-meta)
**Inspect database structure**
```bash
# List all schemas
curl http://localhost:8000/pg/schemas | jq

# List tables
curl http://localhost:8000/pg/tables | jq

# List columns for a table
curl "http://localhost:8000/pg/columns?table=users" | jq

# Get table relationships
curl http://localhost:8000/pg/relationships | jq
```

## API Keys & Tokens

### Anonymous Key (Public)
For client-side applications:
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0
```

### Service Role Key (Admin)
For server-side/admin operations:
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImV4cCI6MTk4MzgxMjk5Nn0.EGIM96RAZx35lJzdJsyH-qQwv8Hdp7fsn3W0YpN81IU
```

## Database Management Tools

### pgAdmin
```bash
# Install pgAdmin (if not already installed)
# Then connect with:
Host: localhost
Port: 5432
Database: postgres
Username: postgres
Password: devpassword123
```

### DBeaver
Download from https://dbeaver.io/
Connection settings same as above.

### TablePlus (Mac)
Popular GUI client for Mac users.

## Using Supabase Client Libraries

### JavaScript/TypeScript
```typescript
import { createClient } from '@supabase/supabase-js'

const supabaseUrl = 'http://localhost:8000'
const supabaseAnonKey = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0'

const supabase = createClient(supabaseUrl, supabaseAnonKey)

// Query data
const { data, error } = await supabase
  .from('users')
  .select('*')

// Insert data
const { data, error } = await supabase
  .from('users')
  .insert([{ email: 'test@example.com', name: 'Test User' }])

// Auth
const { data, error } = await supabase.auth.signUp({
  email: 'user@example.com',
  password: 'secure-password'
})

// Storage
const { data, error } = await supabase.storage
  .from('documents')
  .upload('file.pdf', file)
```

### Python
```python
from supabase import create_client, Client

url = "http://localhost:8000"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0"

supabase: Client = create_client(url, key)

# Query data
response = supabase.table('users').select('*').execute()

# Insert data
response = supabase.table('users').insert({"email": "test@example.com"}).execute()
```

## Studio UI Limitations

Supabase Studio (http://localhost:54323) has **limited functionality** in local-only mode because:

1. Studio is designed for Supabase Cloud with full platform API
2. Some internal API routes expect cloud-specific services
3. The standalone deployment uses individual services instead

**What works in Studio:**
- ✅ Authentication (viewing users via direct SQL queries)
- ✅ Database browsing through SQL editor

**What doesn't work:**
- ❌ Some schema inspection UI features (use pg-meta API instead)
- ❌ Some visual editors (use direct SQL or APIs)

**Recommended:** Use database GUI tools (pgAdmin, DBeaver) for visual database management, and use Kong APIs for data operations.

## Kong Gateway Routes

All services are accessible through Kong at `http://localhost:8000`:

| Service | Kong Route | Direct Access |
|---------|-----------|---------------|
| REST API | `/rest/v1/` | PostgREST on internal port 3000 |
| Auth | `/auth/v1/` | GoTrue on internal port 9999 |
| Storage | `/storage/v1/` | Storage on internal port 5000 |
| Realtime | `/realtime/v1/` | Realtime on internal port 4000 |
| Functions | `/functions/v1/` | Functions on port 54321 |
| pg-meta | `/pg/` | Meta service on internal port 8080 |

## Quick Verification

Test that everything is working:

```bash
# Test database connection
docker exec supabase-db psql -U postgres -c "SELECT version();"

# Test REST API
curl http://localhost:8000/rest/v1/

# Test Auth API
curl http://localhost:8000/auth/v1/health

# Test Storage
curl http://localhost:8000/storage/v1/version

# Test pg-meta
curl http://localhost:8000/pg/schemas | jq

# Check all service health
docker ps --format "table {{.Names}}\t{{.Status}}"
```

## Troubleshooting

### Can't connect to database
```bash
# Check if database is running
docker logs supabase-db

# Verify port is exposed
docker ps | grep 5432
```

### API returns 401 Unauthorized
- Make sure you're including the `apikey` header with anon key
- For authenticated endpoints, include `Authorization: Bearer TOKEN`

### Storage bucket not found
Buckets must be created first:
```bash
curl -X POST http://localhost:8000/storage/v1/bucket \
  -H "Authorization: Bearer SERVICE_ROLE_KEY" \
  -H "Content-Type: application/json" \
  -d '{"id": "bucket-name", "name": "bucket-name", "public": false}'
```

## Next Steps

1. **Create your tables** using pgAdmin, DBeaver, or SQL Editor in Studio
2. **Set up Row Level Security (RLS)** policies for your tables
3. **Use Supabase client libraries** in your application
4. **Configure storage buckets** for file uploads
5. **Set up authentication flows** with GoTrue

---

**Note:** All backend services are fully functional. Studio UI issues don't affect the actual API functionality. Your applications can use Supabase normally through the client libraries or direct API calls.
