#!/bin/bash
# Pre-deployment validation script for Supabase
# Checks for common configuration issues before deployment

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Supabase Pre-Deployment Validation for CliniVault         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

ERRORS=0
WARNINGS=0

# Function to check file exists
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $2"
    else
        echo -e "${RED}✗${NC} $2"
        ERRORS=$((ERRORS + 1))
    fi
}

# Function to check .env file quality
check_env_quality() {
    echo ""
    echo -e "${BLUE}ℹ${NC} Checking .env file quality..."
    
    # Check for merged lines (text before variable name)
    if grep -q '^[^#].*[A-Z_]*=' .env 2>/dev/null; then
        merged_lines=$(grep -n '^[^#].*[A-Z_]*=' .env | grep -v '^[A-Z_]*=' || true)
        if [ ! -z "$merged_lines" ]; then
            echo -e "${RED}✗${NC} Found potentially merged lines in .env:"
            echo "$merged_lines"
            echo -e "${YELLOW}⚠${NC}  Consider using .env.clean as template"
            ERRORS=$((ERRORS + 1))
        else
            echo -e "${GREEN}✓${NC} No merged lines detected"
        fi
    fi
    
    # Check for inline comments in values
    if grep -q '=.*#' .env 2>/dev/null; then
        echo -e "${YELLOW}⚠${NC}  Found inline comments in .env values"
        echo -e "${YELLOW}⚠${NC}  This may cause parsing issues"
        WARNINGS=$((WARNINGS + 1))
    else
        echo -e "${GREEN}✓${NC} No inline comments in values"
    fi
    
    # Check required variables
    required_vars=(
        "POSTGRES_PASSWORD"
        "JWT_SECRET"
        "ANON_KEY"
        "SERVICE_ROLE_KEY"
    )
    
    for var in "${required_vars[@]}"; do
        if grep -q "^${var}=" .env 2>/dev/null; then
            echo -e "${GREEN}✓${NC} $var is set"
        else
            echo -e "${RED}✗${NC} $var is missing"
            ERRORS=$((ERRORS + 1))
        fi
    done
}

# Check Docker
echo -e "${BLUE}ℹ${NC} Checking Docker installation..."
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✓${NC} Docker installed"
    docker --version
else
    echo -e "${RED}✗${NC} Docker not found"
    ERRORS=$((ERRORS + 1))
fi

if command -v docker compose &> /dev/null; then
    echo -e "${GREEN}✓${NC} Docker Compose V2 installed"
else
    echo -e "${YELLOW}⚠${NC}  Docker Compose V2 not found, checking V1..."
    if command -v docker-compose &> /dev/null; then
        echo -e "${GREEN}✓${NC} Docker Compose V1 installed"
    else
        echo -e "${RED}✗${NC} Docker Compose not found"
        ERRORS=$((ERRORS + 1))
    fi
fi

# Check network
echo ""
echo -e "${BLUE}ℹ${NC} Checking Docker network..."
if docker network inspect clinivault &> /dev/null; then
    echo -e "${GREEN}✓${NC} clinivault network exists"
else
    echo -e "${YELLOW}⚠${NC}  clinivault network does not exist"
    echo -e "${BLUE}ℹ${NC} Creating network..."
    docker network create clinivault
    echo -e "${GREEN}✓${NC} Network created"
fi

# Check files
echo ""
echo -e "${BLUE}ℹ${NC} Checking required files..."
check_file "docker-compose.supabase.yml" "docker-compose.supabase.yml"
check_file ".env" ".env file"
check_file "volumes/db/init-admin-user.sql" "init-admin-user.sql"
check_file "volumes/logs/vector.yml" "vector.yml"

# Check .env quality
check_env_quality

# Check vector.yml DNS hostnames
echo ""
echo -e "${BLUE}ℹ${NC} Checking vector.yml configuration..."
if [ -f "volumes/logs/vector.yml" ]; then
    if grep -q "supabase-analytics:4000" volumes/logs/vector.yml && grep -q "supabase-kong:8000" volumes/logs/vector.yml; then
        echo -e "${GREEN}✓${NC} Vector DNS hostnames correct"
    else
        echo -e "${RED}✗${NC} Vector DNS hostnames incorrect"
        echo -e "${YELLOW}⚠${NC}  Expected: supabase-analytics:4000 and supabase-kong:8000"
        ERRORS=$((ERRORS + 1))
    fi
fi

# Check ports availability
echo ""
echo -e "${BLUE}ℹ${NC} Checking port availability..."
PORTS=(5432 8000 8443 54323 4000 8025 2500 6543)
for port in "${PORTS[@]}"; do
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}⚠${NC}  Port $port is in use"
        WARNINGS=$((WARNINGS + 1))
    else
        echo -e "${GREEN}✓${NC} Port $port available"
    fi
done

# Check init-admin-user.sql in docker-compose
echo ""
echo -e "${BLUE}ℹ${NC} Checking database initialization..."
if grep -q "init-admin-user.sql" docker-compose.supabase.yml; then
    echo -e "${GREEN}✓${NC} Admin user initialization configured"
else
    echo -e "${YELLOW}⚠${NC}  Admin user initialization not configured"
    echo -e "${YELLOW}⚠${NC}  You may need to create admin user manually"
    WARNINGS=$((WARNINGS + 1))
fi

# Check Studio configuration
echo ""
echo -e "${BLUE}ℹ${NC} Checking Studio configuration..."
if grep -q "IS_PLATFORM.*false" docker-compose.supabase.yml; then
    echo -e "${GREEN}✓${NC} Studio configured for self-hosted mode"
else
    echo -e "${YELLOW}⚠${NC}  Studio platform mode not configured"
    WARNINGS=$((WARNINGS + 1))
fi

if grep -q "DATABASE_URL.*postgresql" docker-compose.supabase.yml; then
    echo -e "${GREEN}✓${NC} Studio database connection configured"
else
    echo -e "${RED}✗${NC} Studio database connection not configured"
    ERRORS=$((ERRORS + 1))
fi

# Summary
echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                    Validation Summary                          ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo -e "${GREEN}✓ Ready for deployment${NC}"
    echo ""
    echo -e "${BLUE}Next steps:${NC}"
    echo "  1. Review .env file and update passwords"
    echo "  2. Run: docker compose -f docker-compose.supabase.yml up -d"
    echo "  3. Wait 2-3 minutes for initialization"
    echo "  4. Access Studio at http://localhost:54323"
    echo "  5. Login with admin@clinivault.local / Admin123!@#"
    exit 0
elif [ $ERRORS -eq 0 ]; then
    echo -e "${YELLOW}⚠ $WARNINGS warning(s) found${NC}"
    echo -e "${YELLOW}⚠ You can proceed but review warnings above${NC}"
    exit 0
else
    echo -e "${RED}✗ $ERRORS error(s) found${NC}"
    echo -e "${YELLOW}⚠ $WARNINGS warning(s) found${NC}"
    echo -e "${RED}✗ Please fix errors before deployment${NC}"
    exit 1
fi
