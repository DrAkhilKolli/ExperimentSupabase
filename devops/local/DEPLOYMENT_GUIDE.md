# Supabase Deployment Guide for CliniVault

## Quick Start

```bash
# 1. Set up environment
cd /Users/akhilkolli/Downloads/clinivault.code-workspace/devops/local
cp .env.clean .env  # Use clean template

# 2. Create Docker network (if not exists)
docker network create clinivault 2>/dev/null || true

# 3. Deploy all services
docker compose -f docker-compose.supabase.yml up -d

# 4. Wait for services to initialize (about 2-3 minutes)
sleep 120

# 5. Check service health
docker compose -f docker-compose.supabase.yml ps
```

## Default Admin Credentials

After deployment, an admin user is automatically created:

- **Email**: `admin@clinivault.local`
- **Password**: `Admin123!@#`
- **Studio URL**: http://localhost:54323

⚠️ **IMPORTANT**: Change these credentials in production!

## Service Endpoints

| Service | URL | Description |
|---------|-----|-------------|
| Studio UI | http://localhost:54323 | Admin Dashboard |
| API Gateway (Kong) | http://localhost:8000 | REST API |
| Database | localhost:5432 | PostgreSQL |
| Analytics | http://localhost:4000 | Logflare |
| Mail (MailHog) | http://localhost:8025 | Email Testing |

## Configuration Files

### Key Files Modified for Reliability:

1. **docker-compose.supabase.yml**
   - ✅ Added database connection environment variables to Studio
   - ✅ Configured healthchecks with proper timeouts and start_period
   - ✅ Set IS_PLATFORM=false for self-hosted mode
   - ✅ Added init-admin-user.sql to database initialization

2. **.env.clean**
   - ✅ Clean environment variable template without corruption
   - ✅ All secrets properly separated on individual lines
   - ✅ No inline comments in values

3. **volumes/db/init-admin-user.sql**
   - ✅ Auto-creates admin user on first deployment
   - ✅ Idempotent (safe to run multiple times)
   - ✅ Creates auth identity for proper authentication
   - ✅ Error handling for graceful failures

4. **volumes/logs/vector.yml**
   - ✅ Fixed DNS hostnames (supabase-analytics, supabase-kong)
   - ✅ Correct YAML indentation for all sinks

## Common Issues Fixed

### Issue 1: Studio 500 Errors
**Cause**: Studio couldn't connect to database or Meta service
**Fix**: Added DATABASE_URL and POSTGRES_* environment variables to Studio service

### Issue 2: Meta Service "db" DNS Errors
**Cause**: Meta receiving requests with wrong hostname
**Fix**: Added proper database connection configuration to Studio

### Issue 3: Admin Access
**Cause**: No initial admin user created
**Fix**: Added init-admin-user.sql script that auto-runs on first deployment

### Issue 4: CORS Errors in Browser Console
**Status**: Expected behavior in self-hosted mode
**Impact**: Harmless - Studio works correctly despite console warnings

### Issue 5: Healthcheck Failures
**Cause**: Services marked unhealthy during startup
**Fix**: Added start_period grace periods (20-60s) to all healthchecks

### Issue 6: Vector Service Unhealthy
**Cause**: Wrong DNS hostnames in vector.yml
**Fix**: Changed analytics:4000 → supabase-analytics:4000, kong:8000 → supabase-kong:8000

## Environment Variables

### Required Variables (in .env):

```bash
# Database
POSTGRES_HOST=supabase-db
POSTGRES_DB=postgres
POSTGRES_PORT=5432
POSTGRES_PASSWORD=devpassword123

# JWT Secrets
JWT_SECRET=super-secret-jwt-token-with-at-least-32-characters-long
ANON_KEY=<your-anon-key>
SERVICE_ROLE_KEY=<your-service-role-key>

# Admin User (auto-created)
ADMIN_EMAIL=admin@clinivault.local
ADMIN_PASSWORD=Admin123!@#
ADMIN_FULL_NAME=CliniVault Administrator
```

## Deployment Checklist

- [ ] Docker and Docker Compose installed
- [ ] Docker network `clinivault` created
- [ ] .env file created from .env.clean template
- [ ] Changed default passwords (production only)
- [ ] All services started: `docker compose -f docker-compose.supabase.yml up -d`
- [ ] Services healthy: `docker compose -f docker-compose.supabase.yml ps`
- [ ] Studio accessible at http://localhost:54323
- [ ] Can login with admin@clinivault.local / Admin123!@#

## Troubleshooting

### Services Not Starting

```bash
# Check logs
docker logs supabase-studio
docker logs supabase-db
docker logs supabase-meta

# Restart specific service
docker compose -f docker-compose.supabase.yml restart <service-name>

# Full reset (removes data)
docker compose -f docker-compose.supabase.yml down -v
docker compose -f docker-compose.supabase.yml up -d
```

### Can't Login to Studio

```bash
# Verify admin user exists
docker exec supabase-db psql -U supabase_admin -d postgres -c \
  "SELECT email, is_super_admin FROM auth.users WHERE email='admin@clinivault.local';"

# Recreate admin user
docker exec supabase-db psql -U supabase_admin -d postgres -f \
  /docker-entrypoint-initdb.d/migrations/99-init-admin-user.sql
```

### Database Connection Issues

```bash
# Test database connectivity
docker exec supabase-db pg_isready -U postgres

# Check database logs
docker logs supabase-db --tail 50

# Verify password
docker exec supabase-db psql -U supabase_admin -d postgres -c "SELECT current_user;"
```

## Clean Redeployment

If you need to start fresh:

```bash
# 1. Stop all services
docker compose -f docker-compose.supabase.yml down

# 2. Remove volumes (WARNING: deletes all data)
docker compose -f docker-compose.supabase.yml down -v

# 3. Use clean .env
cp .env.clean .env

# 4. Deploy fresh
docker compose -f docker-compose.supabase.yml up -d

# 5. Wait for initialization
sleep 120

# 6. Verify admin user
docker logs supabase-db | grep "Admin user created"
```

## Production Considerations

Before deploying to production:

1. **Change All Default Passwords**
   - POSTGRES_PASSWORD
   - ADMIN_PASSWORD
   - JWT_SECRET
   - Dashboard credentials

2. **Update JWT Keys**
   - Generate new ANON_KEY
   - Generate new SERVICE_ROLE_KEY
   - Update JWT_SECRET (32+ characters)

3. **Configure SMTP**
   - Set real SMTP server details
   - Update SMTP_ADMIN_EMAIL

4. **Enable SSL/TLS**
   - Configure Kong for HTTPS
   - Update SUPABASE_PUBLIC_URL

5. **Set Resource Limits**
   - Add memory/CPU limits to docker-compose.yml
   - Configure connection pool sizes

6. **Backup Strategy**
   - Set up automated database backups
   - Configure volume backup retention

## Support

For issues or questions:
- Check service logs: `docker logs <service-name>`
- Review this guide's troubleshooting section
- Verify .env file has no corrupted lines
- Ensure all required ports are available

## Version Information

- Supabase Studio: 2025.10.27
- PostgreSQL: 15.8.1.085
- Kong: 2.8.1
- GoTrue: v2.180.0
- PostgREST: v13.0.7
- Realtime: v2.57.2
- Storage: v1.28.2
- Analytics (Logflare): 1.22.6
- Supavisor: 2.7.3

Last Updated: 2025-10-29
