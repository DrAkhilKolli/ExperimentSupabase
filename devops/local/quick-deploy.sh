#!/bin/bash
# Quick deployment script for Supabase stack
# This script handles the full deployment process

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║        Supabase Quick Deploy for CliniVault                   ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Step 1: Pre-deployment checks
echo -e "${BLUE}[1/5]${NC} Running pre-deployment checks..."
if [ -f "./pre-deploy-check.sh" ]; then
    ./pre-deploy-check.sh
    if [ $? -ne 0 ]; then
        echo -e "${RED}✗${NC} Pre-deployment checks failed"
        exit 1
    fi
else
    echo -e "${YELLOW}⚠${NC}  Pre-deployment check script not found, skipping..."
fi
echo ""

# Step 2: Setup environment
echo -e "${BLUE}[2/5]${NC} Setting up environment..."
if [ ! -f ".env" ]; then
    if [ -f ".env.clean" ]; then
        echo -e "${BLUE}ℹ${NC} Creating .env from clean template..."
        cp .env.clean .env
        echo -e "${GREEN}✓${NC} .env created"
    else
        echo -e "${RED}✗${NC} No .env or .env.clean found"
        exit 1
    fi
else
    echo -e "${GREEN}✓${NC} .env already exists"
fi
echo ""

# Step 3: Create network
echo -e "${BLUE}[3/5]${NC} Ensuring Docker network exists..."
docker network create clinivault 2>/dev/null || echo -e "${GREEN}✓${NC} Network already exists"
echo ""

# Step 4: Deploy services
echo -e "${BLUE}[4/5]${NC} Deploying Supabase services..."
echo -e "${YELLOW}⏳${NC} This may take a few minutes..."
docker compose -f docker-compose.supabase.yml up -d

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Services deployed successfully"
else
    echo -e "${RED}✗${NC} Deployment failed"
    exit 1
fi
echo ""

# Step 5: Wait and verify
echo -e "${BLUE}[5/5]${NC} Waiting for services to initialize..."
echo -e "${YELLOW}⏳${NC} Waiting 60 seconds for healthchecks..."
sleep 60

echo ""
echo -e "${BLUE}ℹ${NC} Checking service status..."
docker compose -f docker-compose.supabase.yml ps

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                   Deployment Complete!                         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}✓ Supabase stack deployed successfully${NC}"
echo ""
echo -e "${BLUE}Access Points:${NC}"
echo "  🎨 Studio UI:       http://localhost:54323"
echo "  🔌 API Gateway:     http://localhost:8000"
echo "  🗄️  Database:        localhost:5432"
echo "  📊 Analytics:       http://localhost:4000"
echo "  📧 Mail (MailHog):  http://localhost:8025"
echo ""
echo -e "${BLUE}Default Admin Credentials:${NC}"
echo "  📧 Email:    admin@clinivault.local"
echo "  🔑 Password: Admin123!@#"
echo ""
echo -e "${YELLOW}⚠️  IMPORTANT:${NC} Change default passwords before production use!"
echo ""
echo -e "${BLUE}Next Steps:${NC}"
echo "  1. Open http://localhost:54323 in your browser"
echo "  2. Login with admin credentials above"
echo "  3. Create your first project or database"
echo ""
echo -e "${BLUE}Useful Commands:${NC}"
echo "  • Check status:  docker compose -f docker-compose.supabase.yml ps"
echo "  • View logs:     docker compose -f docker-compose.supabase.yml logs -f"
echo "  • Stop services: docker compose -f docker-compose.supabase.yml down"
echo "  • Restart:       docker compose -f docker-compose.supabase.yml restart"
echo ""
