#!/bin/bash
# =============================================================================
# Terminology Service Setup Script
# =============================================================================
# This script automates the complete setup of your terminology service:
# 1. Starts the PostgreSQL terminology database
# 2. Waits for it to be ready
# 3. Verifies schema creation
# 4. Displays connection information
#
# NO DEPLOYMENT NEEDED - Everything runs locally!
# =============================================================================

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
COMPOSE_FILE="$PROJECT_ROOT/docker-compose.yml"
DB_HOST="localhost"
DB_PORT="5433"
DB_NAME="terminology"
DB_USER="terminology"
DB_PASSWORD="${TERMINOLOGY_DB_PASSWORD:-changeme123}"

# =============================================================================
# Helper Functions
# =============================================================================

print_header() {
    echo -e "\n${BLUE}============================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}============================================${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

# =============================================================================
# Prerequisite Checks
# =============================================================================

check_prerequisites() {
    print_header "Checking Prerequisites"
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed"
        exit 1
    fi
    print_success "Docker is installed"
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        print_error "Docker Compose is not installed"
        exit 1
    fi
    print_success "Docker Compose is installed"
    
    # Check compose file exists
    if [ ! -f "$COMPOSE_FILE" ]; then
        print_error "docker-compose.yml not found at $COMPOSE_FILE"
        exit 1
    fi
    print_success "docker-compose.yml found"
    
    # Check init scripts exist
    if [ ! -d "$PROJECT_ROOT/terminology/init-scripts" ]; then
        print_error "terminology/init-scripts directory not found"
        exit 1
    fi
    print_success "Init scripts directory found"
    
    if [ ! -f "$PROJECT_ROOT/terminology/init-scripts/001_create_schemas.sql" ]; then
        print_error "Database schema file (001_create_schemas.sql) not found"
        exit 1
    fi
    print_success "Database schema file found"
}

# =============================================================================
# Database Setup
# =============================================================================

start_database() {
    print_header "Starting Terminology Database"
    
    cd "$PROJECT_ROOT"
    
    # Check if container already exists
    if docker ps -a --format '{{.Names}}' | grep -q "^postgres-terminology$"; then
        print_info "Container already exists. Stopping and removing..."
        docker-compose stop postgres-terminology 2>/dev/null || true
        docker-compose rm -f postgres-terminology 2>/dev/null || true
    fi
    
    # Start the service
    print_info "Starting postgres-terminology service..."
    if docker compose version &> /dev/null; then
        docker compose up -d postgres-terminology
    else
        docker-compose up -d postgres-terminology
    fi
    
    print_success "Service started"
}

wait_for_database() {
    print_header "Waiting for Database to be Ready"
    
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if docker exec postgres-terminology pg_isready -U "$DB_USER" &> /dev/null; then
            print_success "Database is ready!"
            return 0
        fi
        
        echo -n "."
        sleep 2
        ((attempt++))
    done
    
    print_error "Database failed to become ready after $max_attempts attempts"
    return 1
}

verify_schema() {
    print_header "Verifying Database Schema"
    
    # Check if tables were created
    local table_count=$(docker exec postgres-terminology psql -U "$DB_USER" -d "$DB_NAME" -tAc \
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE';")
    
    if [ "$table_count" -gt 0 ]; then
        print_success "Found $table_count tables"
        
        # List created tables
        print_info "Tables created:"
        docker exec postgres-terminology psql -U "$DB_USER" -d "$DB_NAME" -c \
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;" | grep -v "^-\|^(\|^$" | while read -r table; do
            if [ ! -z "$table" ]; then
                echo "  - $table"
            fi
        done
        
        # Check for materialized view
        local view_count=$(docker exec postgres-terminology psql -U "$DB_USER" -d "$DB_NAME" -tAc \
            "SELECT COUNT(*) FROM pg_matviews WHERE schemaname = 'public';")
        
        if [ "$view_count" -gt 0 ]; then
            print_success "Found $view_count materialized view(s)"
        fi
        
        # Check for functions
        local function_count=$(docker exec postgres-terminology psql -U "$DB_USER" -d "$DB_NAME" -tAc \
            "SELECT COUNT(*) FROM pg_proc p JOIN pg_namespace n ON p.pronamespace = n.oid WHERE n.nspname = 'public' AND p.prokind = 'f';")
        
        if [ "$function_count" -gt 0 ]; then
            print_success "Found $function_count function(s)"
        fi
        
        return 0
    else
        print_error "No tables found. Schema creation may have failed."
        print_info "Check logs with: docker logs postgres-terminology"
        return 1
    fi
}

# =============================================================================
# Connection Information
# =============================================================================

show_connection_info() {
    print_header "Connection Information"
    
    echo "Database is ready for connections!"
    echo ""
    echo "Connection Details:"
    echo "  Host:     $DB_HOST"
    echo "  Port:     $DB_PORT"
    echo "  Database: $DB_NAME"
    echo "  User:     $DB_USER"
    echo "  Password: $DB_PASSWORD"
    echo ""
    echo "Connection String:"
    echo "  postgresql://$DB_USER:$DB_PASSWORD@$DB_HOST:$DB_PORT/$DB_NAME"
    echo ""
    echo "Python asyncpg:"
    echo "  import asyncpg"
    echo "  conn = await asyncpg.connect("
    echo "      host='$DB_HOST', port=$DB_PORT,"
    echo "      database='$DB_NAME', user='$DB_USER', password='$DB_PASSWORD'"
    echo "  )"
    echo ""
    echo "Connect via psql:"
    echo "  psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME"
    echo ""
    echo "Or connect from inside the container:"
    echo "  docker exec -it postgres-terminology psql -U $DB_USER -d $DB_NAME"
}

# =============================================================================
# Next Steps
# =============================================================================

show_next_steps() {
    print_header "Next Steps"
    
    echo "Your terminology database is ready! Here's what to do next:"
    echo ""
    echo "1. Download Terminology Data:"
    echo "   See INGESTION_SCRIPTS_GUIDE.md for download links"
    echo ""
    echo "   Required data files:"
    echo "   - SNOMED CT (RF2 format) → terminology-data/snomed/"
    echo "   - LOINC (CSV format) → terminology-data/loinc/"
    echo "   - ICD-10-CM (XML format) → terminology-data/icd10/"
    echo "   - FHIR CodeSystems (JSON) → terminology-data/fhir/"
    echo ""
    echo "2. Install Python Dependencies:"
    echo "   pip install asyncpg loguru"
    echo ""
    echo "3. Run Data Ingestion:"
    echo "   cd $PROJECT_ROOT"
    echo "   python scripts/ingest_terminology_data.py"
    echo ""
    echo "4. Verify Ingested Data:"
    echo "   python scripts/test_terminology_ingestion.py"
    echo ""
    echo "5. Test Search Functionality:"
    echo "   docker exec -it postgres-terminology psql -U $DB_USER -d $DB_NAME -c \\"
    echo "     \"SELECT * FROM search_all_terminologies('diabetes', ARRAY['snomed', 'icd10'], 10);\""
    echo ""
    print_info "Total setup time: ~1-2 days (mostly download/ingestion)"
    print_info "Total cost: \$0 (everything runs locally)"
    print_info "Storage needed: ~16GB for all terminologies"
}

# =============================================================================
# Cleanup Function
# =============================================================================

cleanup_on_error() {
    print_error "Setup failed. Running cleanup..."
    cd "$PROJECT_ROOT"
    docker-compose stop postgres-terminology 2>/dev/null || true
    exit 1
}

# =============================================================================
# Main Execution
# =============================================================================

main() {
    # Set trap for errors
    trap cleanup_on_error ERR
    
    print_header "FHIR Terminology Service Setup"
    echo "This will set up your local terminology database."
    echo "Press Ctrl+C to cancel, or wait 5 seconds to continue..."
    sleep 5
    
    # Run setup steps
    check_prerequisites
    start_database
    wait_for_database
    verify_schema
    show_connection_info
    show_next_steps
    
    print_header "Setup Complete! ✓"
    print_success "Your terminology service is ready to use."
    echo ""
    print_info "View logs with: docker logs postgres-terminology"
    print_info "Stop service with: docker-compose stop postgres-terminology"
    print_info "Remove service with: docker-compose down postgres-terminology"
}

# Run main function
main "$@"
