#!/bin/bash
set -e

# ==============================================================================
# Supabase Stack Deployment Script for CliniVault
# ==============================================================================
# This script ensures a clean, reliable deployment of the Supabase stack
# with proper validation and error handling.
#
# Usage:
#   ./deploy-supabase.sh [options]
#
# Options:
#   --clean       Remove all volumes and perform fresh installation
#   --no-pull     Skip pulling latest images
#   --logs        Show logs after deployment
#   --help        Show this help message
# ==============================================================================

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_FILE="${SCRIPT_DIR}/docker-compose.supabase.yml"
ENV_FILE="${SCRIPT_DIR}/.env"

# Parse command line arguments
CLEAN_INSTALL=false
SKIP_PULL=false
SHOW_LOGS=false

while [[ $# -gt 0 ]]; do
  case $1 in
    --clean)
      CLEAN_INSTALL=true
      shift
      ;;
    --no-pull)
      SKIP_PULL=true
      shift
      ;;
    --logs)
      SHOW_LOGS=true
      shift
      ;;
    --help)
      grep "^#" "$0" | grep -v "^#!/" | sed 's/^# //' | sed 's/^#//'
      exit 0
      ;;
    *)
      echo -e "${RED}Unknown option: $1${NC}"
      echo "Use --help for usage information"
      exit 1
      ;;
  esac
done

# ==============================================================================
# Helper Functions
# ==============================================================================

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

check_prerequisites() {
  log_info "Checking prerequisites..."
  
  # Check Docker
  if ! command -v docker &> /dev/null; then
    log_error "Docker is not installed or not in PATH"
    exit 1
  fi
  
  # Check Docker Compose
  if ! docker compose version &> /dev/null; then
    log_error "Docker Compose is not available"
    exit 1
  fi
  
  # Check if Docker daemon is running
  if ! docker ps &> /dev/null; then
    log_error "Docker daemon is not running"
    exit 1
  fi
  
  log_success "Prerequisites check passed"
}

check_files() {
  log_info "Checking required files..."
  
  if [[ ! -f "$COMPOSE_FILE" ]]; then
    log_error "Compose file not found: $COMPOSE_FILE"
    exit 1
  fi
  
  if [[ ! -f "$ENV_FILE" ]]; then
    log_warning ".env file not found, creating from defaults"
    # Create .env with essential variables
    cat > "$ENV_FILE" << 'EOF'
# PostgreSQL Configuration
POSTGRES_PASSWORD=devpassword123
POSTGRES_HOST=supabase-db
POSTGRES_PORT=5432
POSTGRES_DB=postgres

# JWT Configuration
JWT_SECRET=super-secret-jwt-token-with-at-least-32-characters-long
JWT_EXPIRY=3600

# API Keys (for development only - regenerate for production)
ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0
SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImV4cCI6MTk4MzgxMjk5Nn0.EGIM96RAZx35lJzdJsyH-qQwv8Hdp7fsn3W0YpN81IU

# Logflare/Analytics Configuration
LOGFLARE_PUBLIC_ACCESS_TOKEN=logflare-public-access-token
LOGFLARE_PRIVATE_ACCESS_TOKEN=logflare-private-access-token

# Studio Configuration
STUDIO_DEFAULT_ORGANIZATION=CliniVault
STUDIO_DEFAULT_PROJECT=CliniVault Platform

# Dashboard Credentials
DASHBOARD_USERNAME=supabase
DASHBOARD_PASSWORD=this_password_is_insecure_and_should_be_updated

# Crypto Keys
PG_META_CRYPTO_KEY=super-secret-crypto-key-at-least-32-characters
SECRET_KEY_BASE=UpNVntn3cDxHJpq99YMc1T1AQgQpc8kfYTuRgBiYa15BLrx8etQoXz3gZv1/u2oq

# External URLs
SUPABASE_PUBLIC_URL=http://localhost:8000
API_EXTERNAL_URL=http://localhost:8000
SITE_URL=http://localhost:3000

# Email Configuration (Mailhog for development)
SMTP_HOST=supabase-mail
SMTP_PORT=2500
SMTP_ADMIN_EMAIL=admin@clinivault.local
SMTP_SENDER_NAME=CliniVault

# Feature Flags
ENABLE_EMAIL_SIGNUP=true
ENABLE_EMAIL_AUTOCONFIRM=false
ENABLE_PHONE_SIGNUP=true
ENABLE_PHONE_AUTOCONFIRM=false
ENABLE_ANONYMOUS_USERS=true
DISABLE_SIGNUP=false
EOF
    log_success "Created default .env file"
  fi
  
  log_success "Required files check passed"
}

validate_env() {
  log_info "Validating environment variables..."
  
  # Source the .env file
  set -a
  source "$ENV_FILE"
  set +a
  
  # Check critical variables
  local missing=()
  
  [[ -z "$POSTGRES_PASSWORD" ]] && missing+=("POSTGRES_PASSWORD")
  [[ -z "$JWT_SECRET" ]] && missing+=("JWT_SECRET")
  [[ -z "$ANON_KEY" ]] && missing+=("ANON_KEY")
  [[ -z "$SERVICE_ROLE_KEY" ]] && missing+=("SERVICE_ROLE_KEY")
  
  if [[ ${#missing[@]} -gt 0 ]]; then
    log_error "Missing required environment variables: ${missing[*]}"
    exit 1
  fi
  
  # Validate JWT_SECRET length
  if [[ ${#JWT_SECRET} -lt 32 ]]; then
    log_error "JWT_SECRET must be at least 32 characters long"
    exit 1
  fi
  
  log_success "Environment validation passed"
}

create_network() {
  log_info "Ensuring Docker network exists..."
  
  if ! docker network inspect clinivault &> /dev/null; then
    docker network create clinivault
    log_success "Created Docker network 'clinivault'"
  else
    log_success "Docker network 'clinivault' already exists"
  fi
}

stop_existing_services() {
  log_info "Stopping existing Supabase services..."
  
  if docker compose -f "$COMPOSE_FILE" ps -q 2>/dev/null | grep -q .; then
    docker compose -f "$COMPOSE_FILE" down
    log_success "Stopped existing services"
  else
    log_success "No existing services to stop"
  fi
}

clean_volumes() {
  if [[ "$CLEAN_INSTALL" == true ]]; then
    log_warning "Performing clean installation - removing all volumes"
    read -p "This will delete all database data. Continue? (yes/no): " confirm
    
    if [[ "$confirm" != "yes" ]]; then
      log_info "Clean installation cancelled"
      exit 0
    fi
    
    docker compose -f "$COMPOSE_FILE" down -v
    log_success "Removed all volumes"
  fi
}

pull_images() {
  if [[ "$SKIP_PULL" == false ]]; then
    log_info "Pulling latest Docker images..."
    docker compose -f "$COMPOSE_FILE" pull
    log_success "Pulled all images"
  else
    log_info "Skipping image pull (--no-pull specified)"
  fi
}

start_services() {
  log_info "Starting Supabase services..."
  
  docker compose -f "$COMPOSE_FILE" up -d
  
  log_success "Services started successfully"
}

wait_for_health() {
  log_info "Waiting for core services to become healthy..."
  
  local max_wait=120
  local elapsed=0
  local check_interval=5
  
  while [[ $elapsed -lt $max_wait ]]; do
    # Check DB health
    if docker inspect supabase-db --format='{{.State.Health.Status}}' 2>/dev/null | grep -q "healthy"; then
      log_success "Database is healthy"
      break
    fi
    
    echo -n "."
    sleep $check_interval
    elapsed=$((elapsed + check_interval))
  done
  
  if [[ $elapsed -ge $max_wait ]]; then
    log_error "Services failed to become healthy within ${max_wait}s"
    log_info "Check logs with: docker compose -f $COMPOSE_FILE logs"
    exit 1
  fi
  
  # Brief additional wait for dependent services
  log_info "Allowing dependent services to initialize..."
  sleep 10
}

verify_deployment() {
  log_info "Verifying deployment..."
  
  # Check if key services are running
  local services=("supabase-db" "supabase-kong" "supabase-auth" "supabase-studio" "supabase-analytics")
  local failed=()
  
  for service in "${services[@]}"; do
    if ! docker ps --format '{{.Names}}' | grep -q "^${service}$"; then
      failed+=("$service")
    fi
  done
  
  if [[ ${#failed[@]} -gt 0 ]]; then
    log_error "The following services are not running: ${failed[*]}"
    return 1
  fi
  
  # Test Kong gateway
  if curl -sf http://localhost:8000 > /dev/null 2>&1; then
    log_success "Kong API Gateway is responding"
  else
    log_warning "Kong API Gateway is not responding yet (may still be initializing)"
  fi
  
  # Test Studio
  if curl -sf http://localhost:54323 > /dev/null 2>&1; then
    log_success "Studio UI is responding"
  else
    log_warning "Studio UI is not responding yet (may still be initializing)"
  fi
  
  log_success "Deployment verification passed"
}

show_status() {
  log_info "Current service status:"
  echo ""
  docker compose -f "$COMPOSE_FILE" ps
  echo ""
  
  log_info "Access points:"
  echo "  • Studio Dashboard:  http://localhost:54323"
  echo "  • Kong API Gateway:  http://localhost:8000"
  echo "  • PostgreSQL:        postgresql://postgres:${POSTGRES_PASSWORD}@localhost:5432/postgres"
  echo "  • Analytics:         http://localhost:4000"
  echo "  • Mailhog UI:        http://localhost:8025"
  echo ""
  
  log_info "API Endpoints (via Kong):"
  echo "  • Auth:     http://localhost:8000/auth/v1/*"
  echo "  • REST:     http://localhost:8000/rest/v1/*"
  echo "  • Storage:  http://localhost:8000/storage/v1/*"
  echo "  • Realtime: ws://localhost:8000/realtime/v1/*"
  echo ""
}

show_logs() {
  if [[ "$SHOW_LOGS" == true ]]; then
    log_info "Showing service logs (Ctrl+C to exit)..."
    docker compose -f "$COMPOSE_FILE" logs -f
  fi
}

# ==============================================================================
# Main Execution
# ==============================================================================

main() {
  echo ""
  echo "╔════════════════════════════════════════════════════════════════╗"
  echo "║        Supabase Stack Deployment for CliniVault               ║"
  echo "╚════════════════════════════════════════════════════════════════╝"
  echo ""
  
  check_prerequisites
  check_files
  validate_env
  create_network
  stop_existing_services
  clean_volumes
  pull_images
  start_services
  wait_for_health
  verify_deployment
  show_status
  
  echo ""
  log_success "Deployment completed successfully!"
  echo ""
  log_info "Useful commands:"
  echo "  • View logs:       docker compose -f $COMPOSE_FILE logs -f"
  echo "  • Stop services:   docker compose -f $COMPOSE_FILE down"
  echo "  • Restart service: docker compose -f $COMPOSE_FILE restart <service-name>"
  echo "  • Service status:  docker compose -f $COMPOSE_FILE ps"
  echo ""
  
  show_logs
}

# Run main function
main "$@"
