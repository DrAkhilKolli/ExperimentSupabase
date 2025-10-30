#!/bin/bash
set -e

# ==============================================================================
# Supabase Stack Validation Script
# ==============================================================================
# This script validates that all Supabase services are working correctly
# and provides diagnostics if issues are found.
# ==============================================================================

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_FILE="${SCRIPT_DIR}/docker-compose.supabase.yml"

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║        Supabase Stack Validation for CliniVault               ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Helper functions
log_info() {
  echo -e "${BLUE}ℹ${NC} $1"
}

log_success() {
  echo -e "${GREEN}✓${NC} $1"
}

log_warning() {
  echo -e "${YELLOW}⚠${NC} $1"
}

log_error() {
  echo -e "${RED}✗${NC} $1"
}

# Check if services are running
check_services() {
  log_info "Checking service status..."
  
  local services=("supabase-db" "supabase-kong" "supabase-auth" "supabase-studio" "supabase-analytics" "supabase-rest" "supabase-storage" "supabase-realtime" "supabase-meta")
  local all_running=true
  
  for service in "${services[@]}"; do
    if docker ps --format '{{.Names}}' | grep -q "^${service}$"; then
      log_success "$service is running"
    else
      log_error "$service is NOT running"
      all_running=false
    fi
  done
  
  echo ""
  
  if [[ "$all_running" == false ]]; then
    log_error "Some services are not running. Check with: docker compose -f $COMPOSE_FILE ps"
    return 1
  fi
  
  return 0
}

# Check database connectivity
check_database() {
  log_info "Checking database connectivity..."
  
  if docker exec supabase-db psql -U postgres -c "SELECT 1" > /dev/null 2>&1; then
    log_success "Database is accessible"
  else
    log_error "Cannot connect to database"
    return 1
  fi
  
  # Check supabase_admin role
  if docker exec supabase-db psql -U postgres -c "SELECT rolname FROM pg_roles WHERE rolname='supabase_admin'" | grep -q supabase_admin; then
    log_success "supabase_admin role exists"
  else
    log_error "supabase_admin role not found"
    return 1
  fi
  
  # Check _supabase database
  if docker exec supabase-db psql -U postgres -c "\l" | grep -q _supabase; then
    log_success "_supabase database exists"
  else
    log_warning "_supabase database not found (may need initialization)"
  fi
  
  echo ""
  return 0
}

# Check API endpoints
check_apis() {
  log_info "Checking API endpoints..."
  
  # Kong gateway
  if curl -sf http://localhost:8000 > /dev/null 2>&1; then
    log_success "Kong API Gateway (port 8000) is responding"
  else
    log_error "Kong API Gateway is not responding"
    return 1
  fi
  
  # Auth API
  if curl -sf http://localhost:8000/auth/v1/health > /dev/null 2>&1; then
    log_success "Auth API is responding"
  else
    log_warning "Auth API not responding (may still be initializing)"
  fi
  
  # PostgREST API
  local response=$(curl -s http://localhost:8000/rest/v1/ 2>&1)
  if echo "$response" | grep -q "No API key"; then
    log_success "PostgREST API is responding (API key required)"
  else
    log_warning "PostgREST not responding as expected"
  fi
  
  echo ""
  return 0
}

# Check Studio UI
check_studio() {
  log_info "Checking Studio UI..."
  
  local response=$(curl -s http://localhost:54323 2>&1)
  if echo "$response" | grep -q "project/default"; then
    log_success "Studio UI is accessible at http://localhost:54323"
  else
    log_warning "Studio UI may not be fully initialized yet"
  fi
  
  echo ""
  return 0
}

# Check Analytics
check_analytics() {
  log_info "Checking Analytics service..."
  
  if curl -sf http://localhost:4000/health > /dev/null 2>&1; then
    log_success "Analytics (Logflare) is responding"
  else
    log_warning "Analytics not responding (may still be initializing)"
  fi
  
  echo ""
  return 0
}

# Test database connection with auth
test_database_auth() {
  log_info "Testing database authentication..."
  
  source "${SCRIPT_DIR}/.env" 2>/dev/null || true
  
  if [[ -z "$POSTGRES_PASSWORD" ]]; then
    log_warning "Cannot test database auth - POSTGRES_PASSWORD not set in .env"
    echo ""
    return 0
  fi
  
  if docker exec supabase-db psql -U supabase_admin -d _supabase -c "SELECT 1" 2>/dev/null | grep -q "(1 row)"; then
    log_success "supabase_admin can connect to _supabase database"
  else
    log_warning "supabase_admin authentication may have issues"
  fi
  
  echo ""
  return 0
}

# Show access information
show_access_info() {
  log_info "Access Points:"
  echo ""
  echo "  📊 Studio Dashboard:   http://localhost:54323"
  echo "  🚪 Kong API Gateway:   http://localhost:8000"
  echo "  🗄️  PostgreSQL:         postgresql://postgres:PASSWORD@localhost:5432/postgres"
  echo "  📈 Analytics:          http://localhost:4000"
  echo "  📧 Mailhog (DevMail):  http://localhost:8025"
  echo ""
  
  log_info "API Endpoints (via Kong):"
  echo ""
  echo "  Auth API:     http://localhost:8000/auth/v1/*"
  echo "  REST API:     http://localhost:8000/rest/v1/*"
  echo "  Storage API:  http://localhost:8000/storage/v1/*"
  echo "  Realtime:     ws://localhost:8000/realtime/v1/*"
  echo "  Functions:    http://localhost:8000/functions/v1/*"
  echo ""
}

# Show health summary
show_health_summary() {
  log_info "Health Summary:"
  echo ""
  docker compose -f "$COMPOSE_FILE" ps --format "table {{.Service}}\t{{.Status}}" | head -15
  echo ""
}

# Show next steps
show_next_steps() {
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  log_info "Next Steps:"
  echo ""
  echo "  1. Open Studio UI:     http://localhost:54323"
  echo "  2. Ignore browser console CORS errors (these are expected)"
  echo "  3. Navigate to SQL Editor and run test queries"
  echo "  4. Create your first table in Table Editor"
  echo "  5. Add auth users in Authentication section"
  echo ""
  echo "  📖 See STUDIO_ACCESS_GUIDE.md for detailed instructions"
  echo "  📖 See SUPABASE_DEPLOYMENT_STATUS.md for full documentation"
  echo ""
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo ""
}

# Main execution
main() {
  local failed=false
  
  check_services || failed=true
  check_database || failed=true
  test_database_auth || true  # Non-fatal
  check_apis || failed=true
  check_studio || true  # Non-fatal
  check_analytics || true  # Non-fatal
  
  show_health_summary
  show_access_info
  
  if [[ "$failed" == true ]]; then
    log_error "Some validation checks failed"
    echo ""
    log_info "Troubleshooting:"
    echo "  • View logs: docker compose -f $COMPOSE_FILE logs -f"
    echo "  • Restart services: docker compose -f $COMPOSE_FILE restart"
    echo "  • Check specific service: docker logs <service-name>"
    echo ""
    exit 1
  else
    log_success "All critical services are operational!"
    echo ""
    show_next_steps
  fi
}

main "$@"
