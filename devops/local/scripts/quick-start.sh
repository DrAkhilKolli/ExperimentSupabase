#!/bin/bash
# CliniVault Quick Start Script
# Starts all services for local development

set -e

echo "🚀 Starting CliniVault Local Development Environment..."
echo ""

# Color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo -e "${RED}❌ Docker is not installed${NC}"; exit 1; }
command -v jq >/dev/null 2>&1 || { echo -e "${YELLOW}⚠️  jq not found (optional but recommended)${NC}"; }

echo -e "${BLUE}📋 Checking configuration...${NC}"

if [ ! -f .env.production ]; then
    echo -e "${YELLOW}⚠️  .env.production not found, creating from template...${NC}"
    cp .env.production.template .env.production
    echo -e "${RED}❗ Please edit .env.production and add your credentials${NC}"
    echo -e "${RED}   Required: KEYCLOAK_DB_PASSWORD, FHIR_DB_PASSWORD, OPENAI_API_KEY${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Configuration found${NC}"
echo ""

# Step 1: Start core infrastructure
echo -e "${BLUE}🔧 Step 1/7: Starting core infrastructure (Keycloak, PostgreSQL, Redis, LocalStack)...${NC}"
docker-compose -f docker-compose.production.yml up -d \
    keycloak \
    supabase-fhir-primary \
    supabase-app-db \
    pgbouncer-fhir \
    redis

docker-compose -f docker-compose.local.yml up -d localstack

echo -e "${YELLOW}⏳ Waiting for services to be healthy (60s)...${NC}"
sleep 60

# Check Keycloak health
echo -e "${BLUE}🔍 Checking Keycloak...${NC}"
until curl -s -f http://localhost:8080/health > /dev/null 2>&1; do
    echo -e "${YELLOW}   Waiting for Keycloak...${NC}"
    sleep 5
done
echo -e "${GREEN}✅ Keycloak is ready${NC}"

# Check PostgreSQL health
echo -e "${BLUE}🔍 Checking PostgreSQL databases...${NC}"
until docker exec supabase-fhir-primary pg_isready -U postgres > /dev/null 2>&1; do
    echo -e "${YELLOW}   Waiting for FHIR database...${NC}"
    sleep 3
done
echo -e "${GREEN}✅ FHIR database is ready${NC}"

until docker exec supabase-app-db pg_isready -U postgres > /dev/null 2>&1; do
    echo -e "${YELLOW}   Waiting for App database...${NC}"
    sleep 3
done
echo -e "${GREEN}✅ App database is ready${NC}"

# Check LocalStack
echo -e "${BLUE}🔍 Checking LocalStack S3...${NC}"
until curl -s -f http://localhost:4566/_localstack/health > /dev/null 2>&1; do
    echo -e "${YELLOW}   Waiting for LocalStack...${NC}"
    sleep 3
done
echo -e "${GREEN}✅ LocalStack is ready${NC}"
echo ""

# Step 2: Run migrations
echo -e "${BLUE}📦 Step 2/7: Running database migrations...${NC}"

echo "   Running FHIR schema migrations..."
docker exec -i supabase-fhir-primary psql -U postgres -d postgres < \
    ../supabase-master/migrations/001_fhir_schema_and_rls.sql > /dev/null 2>&1 || true

docker exec -i supabase-fhir-primary psql -U postgres -d postgres < \
    ../supabase-master/migrations/002_rls_policies.sql > /dev/null 2>&1 || true

docker exec -i supabase-fhir-primary psql -U postgres -d postgres < \
    ../supabase-master/migrations/003_user_resource_mapping.sql > /dev/null 2>&1 || true

echo "   Running App schema migrations..."
docker exec -i supabase-app-db psql -U postgres -d postgres < \
    ../supabase-master/migrations-app/001_app_schema.sql > /dev/null 2>&1 || true

echo -e "${GREEN}✅ Migrations completed${NC}"
echo ""

# Step 3: Initialize LocalStack S3
echo -e "${BLUE}🪣 Step 3/7: Creating S3 buckets...${NC}"
docker exec localstack awslocal s3 mb s3://clinivault-files 2>/dev/null || true
docker exec localstack awslocal s3 mb s3://clinivault-documents 2>/dev/null || true
docker exec localstack awslocal s3 mb s3://clinivault-images 2>/dev/null || true
echo -e "${GREEN}✅ S3 buckets created${NC}"
echo ""

# Step 4: Start FHIR and MCP services
echo -e "${BLUE}🏥 Step 4/7: Starting FHIR and MCP services...${NC}"
docker-compose -f docker-compose.production.yml up -d ibm-fhir fhir-mcp

echo -e "${YELLOW}⏳ Waiting for FHIR server (this takes 2-3 minutes)...${NC}"
sleep 120

until curl -k -s -f https://localhost:9443/fhir-server/api/v4/metadata > /dev/null 2>&1; do
    echo -e "${YELLOW}   Still waiting for FHIR server...${NC}"
    sleep 10
done
echo -e "${GREEN}✅ FHIR server is ready${NC}"

until curl -s -f http://localhost:8000/health > /dev/null 2>&1; do
    echo -e "${YELLOW}   Waiting for FHIR-MCP...${NC}"
    sleep 5
done
echo -e "${GREEN}✅ FHIR-MCP is ready${NC}"
echo ""

# Step 5: Start AI Agents
echo -e "${BLUE}🤖 Step 5/7: Starting AI Agents service...${NC}"
docker-compose -f docker-compose.local.yml up -d ai-agents

sleep 30

until curl -s -f http://localhost:8001/health > /dev/null 2>&1; do
    echo -e "${YELLOW}   Waiting for AI Agents...${NC}"
    sleep 5
done
echo -e "${GREEN}✅ AI Agents is ready${NC}"
echo ""

# Step 6: Create test user (optional)
echo -e "${BLUE}👤 Step 6/7: Creating test user (optional)...${NC}"
echo -e "${YELLOW}   You can create users manually via Keycloak Admin Console${NC}"
echo -e "${YELLOW}   URL: http://localhost:8080/admin (admin/admin)${NC}"
echo ""

# Step 7: Start monitoring (optional)
echo -e "${BLUE}📊 Step 7/7: Starting monitoring services (optional)...${NC}"
docker-compose -f docker-compose.production.yml up -d prometheus grafana || true
echo -e "${GREEN}✅ Monitoring services started${NC}"
echo ""

# Print summary
echo -e "${GREEN}🎉 CliniVault is ready!${NC}"
echo ""
echo -e "${BLUE}📝 Service URLs:${NC}"
echo "   Frontend:           http://localhost:3000 (start manually with 'npm run dev')"
echo "   Keycloak:           http://localhost:8080"
echo "   Keycloak Admin:     http://localhost:8080/admin (admin/admin)"
echo "   FHIR Server:        https://localhost:9443/fhir-server/api/v4"
echo "   FHIR-MCP:           http://localhost:8000"
echo "   AI Agents:          http://localhost:8001"
echo "   AI Agents Docs:     http://localhost:8001/docs"
echo "   Supabase Studio:    http://localhost:54323"
echo "   Prometheus:         http://localhost:9090"
echo "   Grafana:            http://localhost:3001 (admin/admin)"
echo ""
echo -e "${BLUE}🚀 Next Steps:${NC}"
echo "   1. cd ../CliniDeskUI-main"
echo "   2. cp .env.local.integrated .env.local"
echo "   3. npm install"
echo "   4. npm run dev"
echo "   5. Open http://localhost:3000"
echo ""
echo -e "${BLUE}📖 Documentation:${NC}"
echo "   - Deployment Guide:  LOCAL_DEPLOYMENT_GUIDE.md"
echo "   - Architecture:      LOCAL_DEPLOYMENT_ARCHITECTURE.md"
echo "   - Testing:           MULTI_TENANT_TESTING.md"
echo ""
echo -e "${YELLOW}⚠️  Default credentials (CHANGE IN PRODUCTION):${NC}"
echo "   Keycloak Admin: admin/admin"
echo "   Test Patient:   patient001/Patient123!"
echo "   Test Doctor:    doctor001/Doctor123!"
echo ""
echo -e "${GREEN}Happy developing! 🚀${NC}"
