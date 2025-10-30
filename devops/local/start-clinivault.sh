#!/bin/bash
set -e

# CliniVault Local Deployment Quick Start
# This script incorporates all fixes discovered during initial deployment

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 CliniVault Platform - Local Deployment"
echo "=========================================="
echo ""

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running. Please start Docker Desktop and try again.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker is running${NC}"

# Check Docker Compose version
COMPOSE_VERSION=$(docker compose version --short 2>/dev/null || echo "0.0.0")
echo "📦 Docker Compose version: $COMPOSE_VERSION"

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Creating from template...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✅ Created .env file${NC}"
    echo -e "${YELLOW}⚠️  Please review .env and update any necessary values${NC}"
    echo ""
fi

# Verify docker-compose.yml exists
if [ ! -f docker-compose.yml ]; then
    echo -e "${RED}❌ docker-compose.yml not found in $SCRIPT_DIR${NC}"
    exit 1
fi

echo ""
echo "🔍 Checking for previous deployment..."

# Check if containers are already running
RUNNING_CONTAINERS=$(docker compose ps -q 2>/dev/null | wc -l)
if [ "$RUNNING_CONTAINERS" -gt 0 ]; then
    echo -e "${YELLOW}⚠️  Found $RUNNING_CONTAINERS running containers${NC}"
    read -p "Do you want to stop and remove them? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🛑 Stopping existing containers..."
        docker compose down
        echo -e "${GREEN}✅ Containers stopped${NC}"
    fi
fi

echo ""
echo "🏗️  Building custom images..."
echo "This may take several minutes on first run..."
echo ""

# Build only the custom images (others pull from registry)
docker compose build keycloak fhir-mcp

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Build failed. Check the output above for errors.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Images built successfully${NC}"
echo ""

echo "🚀 Starting services..."
echo "This will start 20+ services. Initial startup takes 2-3 minutes..."
echo ""

# Start all services
docker compose up -d

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to start services. Check the output above.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Services started${NC}"
echo ""

echo "⏳ Waiting for services to initialize (60 seconds)..."
echo "   Database initialization, Keycloak realm import, and FHIR server startup..."
sleep 60

echo ""
echo "🔍 Checking service health..."
echo ""

# Function to check service health
check_service() {
    local service_name=$1
    local url=$2
    local timeout=5
    
    if curl -sf --max-time $timeout "$url" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ $service_name${NC} - $url"
        return 0
    else
        echo -e "${YELLOW}⚠️  $service_name${NC} - $url (may still be starting)"
        return 1
    fi
}

# Check key services
check_service "Keycloak     " "http://localhost:8080/health"
check_service "FHIR-MCP     " "http://localhost:8100/health"
check_service "Grafana      " "http://localhost:3001/api/health"
check_service "Prometheus   " "http://localhost:9090/-/healthy"
check_service "MinIO        " "http://localhost:9000/minio/health/live"

echo ""
echo "📊 Service Status:"
docker compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}" | head -20

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}🎉 CliniVault Platform Started Successfully!${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📍 Access URLs:"
echo "   Keycloak Admin:    http://localhost:8080"
echo "   FHIR Server:       http://localhost:8090/fhir"
echo "   FHIR-MCP API:      http://localhost:8100"
echo "   Grafana:           http://localhost:3001 (admin/admin)"
echo "   Prometheus:        http://localhost:9090"
echo "   MinIO Console:     http://localhost:9001"
echo "   Supabase Studio:   http://localhost:54323"
echo ""
echo "📝 Default Credentials:"
echo "   Keycloak Admin:    admin / admin"
echo "   Grafana:           admin / admin"
echo "   Database:          postgres / postgres"
echo "   MinIO:             minioadmin / minioadmin"
echo ""
echo "📚 Documentation:"
echo "   Deployment Guide:  ./DEPLOYMENT_FIXES.md"
echo "   Environment Setup: ./.env"
echo ""
echo "🔧 Useful Commands:"
echo "   View logs:         docker compose logs -f [service]"
echo "   Stop all:          docker compose down"
echo "   Restart service:   docker compose restart [service]"
echo "   Clean restart:     docker compose down -v && docker compose up -d"
echo ""
echo "⚠️  Note: FHIR Server may take an additional 30-60 seconds to fully initialize"
echo "   Check with: curl http://localhost:8090/fhir/metadata"
echo ""
