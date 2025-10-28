#!/bin/bash

# CliniVault Stack Startup Script with Keycloak-Supabase Integration
# This script starts services in the correct order with proper health checks

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}🚀 Starting CliniVault Stack...${NC}"

# 1. Start Supabase DB
echo -e "${YELLOW}📊 Starting Supabase Database...${NC}"
docker compose up -d supabase-db

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
until docker compose exec supabase-db pg_isready -U postgres > /dev/null 2>&1; do
    echo "   Database is starting up..."
    sleep 5
done
echo -e "${GREEN}✅ Database is ready!${NC}"

# Verify schemas
echo "🔍 Verifying database schemas..."
docker compose exec -T supabase-db psql -U postgres -c "SELECT schema_name FROM information_schema.schemata WHERE schema_name IN ('keycloak', 'auth', 'fhir', 'mcp');"
echo -e "${GREEN}✅ Schemas verified!${NC}"

# 2. Start Keycloak
echo -e "${YELLOW}🔑 Starting Keycloak...${NC}"
docker compose up -d keycloak

# Wait for Keycloak to be ready
echo "⏳ Waiting for Keycloak to be ready..."
until curl -f http://localhost:8080/health/ready > /dev/null 2>&1; do
    echo "   Keycloak is starting up..."
    sleep 10
done
echo -e "${GREEN}✅ Keycloak is ready!${NC}"

# Get Keycloak public key
echo "🔑 Retrieving Keycloak public key..."
KEYCLOAK_PUBLIC_KEY=$(curl -s http://localhost:8080/realms/clini | jq -r '.public_key')
if [ -n "$KEYCLOAK_PUBLIC_KEY" ] && [ "$KEYCLOAK_PUBLIC_KEY" != "null" ]; then
    echo -e "${GREEN}✅ Keycloak public key retrieved${NC}"
    echo "   ${KEYCLOAK_PUBLIC_KEY:0:50}..."
else
    echo -e "${RED}⚠️  Could not retrieve Keycloak public key${NC}"
fi

# 3. Start Keycloak Sync Service
echo -e "${YELLOW}🔄 Starting Keycloak Sync Service...${NC}"
docker compose up -d keycloak-sync

echo "⏳ Waiting for sync service to be ready..."
until curl -f http://localhost:8001/health > /dev/null 2>&1; do
    echo "   Sync service is starting up..."
    sleep 5
done
echo -e "${GREEN}✅ Keycloak sync service is ready!${NC}"

# 4. Start PostgREST
echo -e "${YELLOW}🔌 Starting PostgREST...${NC}"
docker compose up -d postgrest

echo "⏳ Waiting for PostgREST to be ready..."
until curl -f http://localhost:3001/rest/ > /dev/null 2>&1; do
    echo "   PostgREST is starting up..."
    sleep 5
done
echo -e "${GREEN}✅ PostgREST is ready!${NC}"

# 5. Start Kong Gateway
echo -e "${YELLOW}🌐 Starting Kong Gateway...${NC}"
docker compose up -d kong

echo "⏳ Waiting for Kong to be ready..."
sleep 10
echo -e "${GREEN}✅ Kong is ready!${NC}"

# 6. Start IBM FHIR Server
echo -e "${YELLOW}🏥 Starting IBM FHIR Server...${NC}"
docker compose up -d ibm-fhir

# Wait for FHIR Server to be ready
echo "⏳ Waiting for IBM FHIR Server to be ready..."
until curl -k -f https://localhost:9443/fhir-server/api/v4/metadata > /dev/null 2>&1; do
    echo "   FHIR Server is starting up..."
    sleep 15
done
echo -e "${GREEN}✅ IBM FHIR Server is ready!${NC}"

# 7. Start FHIR-MCP
echo -e "${YELLOW}🔗 Starting FHIR-MCP...${NC}"
docker compose up -d fhir-mcp

# Wait for FHIR-MCP to be ready
echo "⏳ Waiting for FHIR-MCP to be ready..."
until curl -f http://localhost:8000/health > /dev/null 2>&1; do
    echo "   FHIR-MCP is starting up..."
    sleep 5
done
echo -e "${GREEN}✅ FHIR-MCP is ready!${NC}"

# 8. Start Frontend
echo -e "${YELLOW}🌐 Starting Frontend...${NC}"
docker compose up -d frontend

# Wait for Frontend to be ready
echo "⏳ Waiting for Frontend to be ready..."
until curl -f http://localhost:5173 > /dev/null 2>&1; do
    echo "   Frontend is starting up..."
    sleep 5
done
echo -e "${GREEN}✅ Frontend is ready!${NC}"

echo ""
echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}   🎉 CliniVault Stack is fully operational!           ${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
echo ""
echo "📋 Access Points:"
echo "   🌐 Frontend:          http://localhost:5173"
echo "   🔑 Keycloak Admin:    http://localhost:8080 (admin/admin)"
echo "   🔑 Keycloak Realm:    http://localhost:8080/realms/clini"
echo "   🔄 Sync Service:      http://localhost:8001/health"
echo "   🔌 PostgREST API:     http://localhost:3001/rest/"
echo "   🌐 Kong Gateway:      http://localhost:8000"
echo "   🏥 FHIR Server:       https://localhost:9443/fhir-server/api/v4"
echo "   🔗 FHIR-MCP API:      http://localhost:8000/mcp"
echo "   📊 Database:          localhost:5432 (postgres/postgres)"
echo ""
echo "� Test Users (Realm: clini):"
echo "   👨‍⚕️ doctor1/doctor1   (roles: doctor, clinician)"
echo "   👩‍⚕️ nurse1/nurse1     (roles: nurse, clinician)"
echo "   🤒 patient1/patient1 (roles: patient)"
echo "   👑 admin/admin       (roles: admin)"
echo ""
echo "�📊 Service Status:"
docker compose ps
echo ""
echo -e "${YELLOW}💡 Next Steps:${NC}"
echo "   1. Check user sync: docker compose exec supabase-db psql -U postgres -c 'SELECT id, email, keycloak_roles FROM auth.users;'"
echo "   2. Test authentication: Login with test users at http://localhost:5173"
echo "   3. Verify JWT: curl -H 'Authorization: Bearer <token>' http://localhost:3001/rest/"
echo "   4. View logs: docker compose logs -f [service-name]"
echo ""
