# Supabase Studio Access Guide

## 🚀 Quick Start

Your Supabase stack is running successfully! Here's how to access everything:

### Studio Dashboard
**URL:** http://localhost:54323

### Admin Credentials
```
Email:    admin@clinivault.local
Password: admin123
```

⚠️ **IMPORTANT:** Change this password before production deployment!

---

## 📍 Service Endpoints

| Service | URL | Purpose |
|---------|-----|---------|
| **Studio** | http://localhost:54323 | Admin Dashboard |
| **API Gateway** | http://localhost:8000 | Kong Gateway |
| **Database** | localhost:5432 | PostgreSQL |
| **Analytics** | http://localhost:4000 | Logflare |
| **Pooler** | localhost:6543 | Connection Pooler |
| **InBucket (Mail)** | http://localhost:8025 | Email Testing |

---

## 🔑 Authentication

### Using the Admin User
1. Open http://localhost:54323 in your browser
2. Click on "Sign in" or navigate to the auth page
3. Enter:
   - Email: `admin@clinivault.local`
   - Password: `admin123`

### Using Service Role Key (API Access)
For programmatic access, use the service role key:
```bash
SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImV4cCI6MTk4MzgxMjk5Nn0.EGIM96RAZx35lJzdJsyH-qQwv8Hdp7fsn3W0YpN81IU
```

### Using Anon Key (Public API Access)
```bash
ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0
```

---

## 🔧 Database Access

### Using psql
```bash
# Direct connection
docker exec -it supabase-db psql -U supabase_admin -d postgres

# Via pooler
psql "postgresql://supabase_admin:devpassword123@localhost:6543/postgres"
```

### Connection String
```
postgresql://supabase_admin:devpassword123@localhost:5432/postgres
```

---

## 🐛 Troubleshooting

### Issue: CORS Errors in Browser Console
**Status:** Expected behavior in self-hosted mode

Platform API CORS errors are normal and harmless. Studio is configured for self-hosted mode (`IS_PLATFORM=false`) and doesn't require platform API access.

### Issue: "Failed to load resource: 500 Internal Server Error"
**Solution:** 
1. Check Meta service logs:
   ```bash
   docker logs supabase-meta --tail 50
   ```
2. Verify database connectivity:
   ```bash
   docker exec supabase-meta env | grep PG_META_DB_HOST
   ```

### Issue: Cannot Access Studio
**Check:**
1. Studio is running: `docker ps | grep supabase-studio`
2. Port is accessible: `curl http://localhost:54323`
3. Check logs: `docker logs supabase-studio --tail 50`

### Issue: Authentication Not Working
**Solutions:**
1. Verify admin user exists:
   ```bash
   docker exec supabase-db psql -U supabase_admin -d postgres -c \
     "SELECT email, is_super_admin FROM auth.users WHERE email='admin@clinivault.local';"
   ```
2. Reset password if needed:
   ```bash
   docker exec -i supabase-db psql -U supabase_admin -d postgres <<EOF
   UPDATE auth.users 
   SET encrypted_password = crypt('admin123', gen_salt('bf'))
   WHERE email = 'admin@clinivault.local';
   EOF
   ```

---

## 📊 Service Status Check

Run this command to check all services:
```bash
docker compose -f docker-compose.supabase.yml ps
```

Expected status: Most services should show "healthy" or "running"

---

## 🔄 Common Operations

### Restart All Services
```bash
docker compose -f docker-compose.supabase.yml restart
```

### Restart Specific Service
```bash
docker compose -f docker-compose.supabase.yml restart supabase-studio
```

### View Logs
```bash
# All services
docker compose -f docker-compose.supabase.yml logs -f

# Specific service
docker logs -f supabase-studio
```

### Stop All Services
```bash
docker compose -f docker-compose.supabase.yml down
```

### Start All Services
```bash
docker compose -f docker-compose.supabase.yml up -d
```

---

## 🎯 Next Steps

1. **Access Studio:** Open http://localhost:54323 and login with admin credentials
2. **Create Your First Table:** Use the Table Editor in Studio
3. **Test APIs:** Use the API docs in Studio or tools like Postman
4. **Configure Storage:** Set up buckets in the Storage section
5. **Set Up Auth:** Configure authentication providers in the Auth section

---

## 🔐 Security Notes

### Before Production:
1. ✅ Change default passwords (especially admin password)
2. ✅ Update JWT secrets in `.env` file
3. ✅ Generate new API keys (ANON_KEY and SERVICE_ROLE_KEY)
4. ✅ Configure proper CORS origins
5. ✅ Enable SSL/TLS for all connections
6. ✅ Review and update database roles and permissions
7. ✅ Set up proper backup procedures

### Rotate Keys:
To generate new JWT keys, use:
```bash
# Generate JWT secret (32+ characters)
openssl rand -base64 32

# Then regenerate keys with proper secrets
```

---

## 📚 Resources

- [Supabase Documentation](https://supabase.com/docs)
- [Self-Hosting Guide](https://supabase.com/docs/guides/self-hosting)
- [API Reference](https://supabase.com/docs/reference)
- [Database Guide](https://supabase.com/docs/guides/database)

---

## 🆘 Support

If you encounter issues:
1. Check service logs: `docker compose -f docker-compose.supabase.yml logs <service-name>`
2. Verify `.env` configuration
3. Ensure all services are healthy
4. Review this guide's troubleshooting section

---

**Last Updated:** October 29, 2025
**Stack Version:** Supabase Self-Hosted (Latest)
**Platform:** CliniVault
