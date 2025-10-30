# Studio UI Access Guide

## ⚠️ CORS Errors in Browser Console (Expected Behavior)

When accessing Studio at `http://localhost:54323`, you may see these CORS errors in the browser console:

```
Fetch API cannot load http://localhost:54323/api/platform/organizations
Fetch API cannot load http://localhost:54323/api/platform/projects/default
```

**These errors are EXPECTED and can be safely ignored.** They occur because:

1. Studio's frontend code is designed for both platform (multi-tenant) and local (single-tenant) modes
2. The frontend initially tries to fetch platform data (organizations, projects)
3. In self-hosted/local mode, these endpoints don't exist (and shouldn't)
4. The app gracefully falls back to local mode when these requests fail

## ✅ Studio is Working Correctly If:

- The page loads and you see the Studio interface
- You can navigate to different sections (Tables, Auth, Storage, SQL Editor, etc.)
- The database connection works (you can see your tables/schemas)
- You can execute SQL queries in the SQL Editor
- Auth users can be viewed/managed

## Accessing Studio

### Direct Access
```
http://localhost:54323
```

This will redirect to:
```
http://localhost:54323/project/default
```

### First Time Access

1. **Open Studio**: Navigate to `http://localhost:54323` in your browser

2. **Ignore Console Errors**: Browser console will show platform API errors (this is normal)

3. **Navigate the Interface**: Use the left sidebar to access:
   - 📊 **Table Editor**: View and edit database tables
   - 👤 **Authentication**: Manage auth users
   - 🗄️ **Database**: Browse schemas, tables, functions, triggers
   - 📝 **SQL Editor**: Execute SQL queries directly
   - 🔌 **API Docs**: Auto-generated API documentation
   - 📦 **Storage**: Manage file buckets
   - ⚡ **Edge Functions**: Deploy serverless functions
   - 📊 **Logs**: View API logs via Analytics

## Using Studio Features

### SQL Editor
```sql
-- Connect to database and run queries
SELECT * FROM pg_tables WHERE schemaname = 'public';

-- Create a test table
CREATE TABLE test_table (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Insert data
INSERT INTO test_table (name) VALUES ('Test Entry');

-- Query data
SELECT * FROM test_table;
```

### API Configuration

Studio automatically connects to your local Supabase backend:

- **API URL**: `http://localhost:8000`
- **Anon Key**: Set in `.env` (ANON_KEY)
- **Service Role Key**: Set in `.env` (SERVICE_ROLE_KEY)

### Auth Management

1. Go to **Authentication** → **Users**
2. Click **Add User** to create test users
3. Configure **Settings** → **Auth Providers** for external auth

## Troubleshooting

### Issue: Page Won't Load

**Check Container Status:**
```bash
docker ps --filter "name=supabase-studio"
```

**Check Logs:**
```bash
docker logs supabase-studio --tail 50
```

**Restart Studio:**
```bash
docker compose -f docker-compose.supabase.yml restart supabase-studio
```

### Issue: Database Connection Fails

**Verify PostgreSQL is healthy:**
```bash
docker ps --filter "name=supabase-db"
```

**Check database:**
```bash
docker exec supabase-db psql -U postgres -c "SELECT 1"
```

### Issue: API Requests Fail

**Verify Kong is running:**
```bash
curl http://localhost:8000
```

**Check all services:**
```bash
docker compose -f docker-compose.supabase.yml ps
```

## Known Limitations in Local Mode

1. **No Multi-Project Support**: Local Studio manages a single project (ref: `default`)
2. **No Organization Management**: Organizations are a platform feature
3. **No Billing/Subscription UI**: Billing is disabled in local mode
4. **Platform API Errors**: Console shows harmless platform API 404s (expected)

## API Access Without Studio

You can interact with Supabase APIs directly without Studio:

### PostgREST (REST API)
```bash
# List tables
curl -H "apikey: YOUR_ANON_KEY" http://localhost:8000/rest/v1/

# Query table
curl -H "apikey: YOUR_ANON_KEY" \
     -H "Authorization: Bearer YOUR_ANON_KEY" \
     http://localhost:8000/rest/v1/your_table
```

### Auth API
```bash
# Health check
curl http://localhost:8000/auth/v1/health

# Sign up
curl -X POST http://localhost:8000/auth/v1/signup \
  -H "apikey: YOUR_ANON_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}'
```

### Storage API
```bash
# List buckets
curl -H "apikey: YOUR_ANON_KEY" \
     -H "Authorization: Bearer YOUR_SERVICE_ROLE_KEY" \
     http://localhost:8000/storage/v1/bucket
```

## Summary

✅ **Studio UI works perfectly in local mode despite CORS console errors**  
✅ **All features (SQL Editor, Auth, Storage, etc.) are fully functional**  
✅ **Platform API errors can be safely ignored**  
✅ **Direct database access via Studio is the recommended workflow**

---

**For more information:**
- Supabase Documentation: https://supabase.com/docs
- Self-Hosting Guide: https://supabase.com/docs/guides/self-hosting
- Studio Source: https://github.com/supabase/supabase/tree/master/apps/studio
