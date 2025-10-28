#!/bin/bash

# CliniVault Point-in-Time Recovery (PITR) Script
# Restores database to a specific point in time using base backup + WAL replay

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1"
    exit 1
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

# Function to display usage
usage() {
    cat << EOF
Usage: $0 [OPTIONS]

Point-in-Time Recovery for CliniVault databases

OPTIONS:
    -p, --project       Project name (keycloak|fhir|app|analytics) [REQUIRED]
    -t, --target-time   Target recovery time (YYYY-MM-DD HH:MM:SS) [REQUIRED]
    -b, --backup-file   Specific backup file to restore from
    -c, --container     Target container name
    -d, --data-dir      PostgreSQL data directory
    -h, --help          Show this help message

EXAMPLES:
    # Restore keycloak to specific time
    $0 --project keycloak --target-time "2024-01-15 14:30:00"
    
    # Restore from specific backup
    $0 --project fhir --backup-file /backups/fhir/postgres_20240115.sql.gz --target-time "2024-01-15 15:00:00"

EOF
    exit 1
}

# Parse command line arguments
PROJECT=""
TARGET_TIME=""
BACKUP_FILE=""
CONTAINER=""
DATA_DIR=""

while [[ $# -gt 0 ]]; do
    case $1 in
        -p|--project)
            PROJECT="$2"
            shift 2
            ;;
        -t|--target-time)
            TARGET_TIME="$2"
            shift 2
            ;;
        -b|--backup-file)
            BACKUP_FILE="$2"
            shift 2
            ;;
        -c|--container)
            CONTAINER="$2"
            shift 2
            ;;
        -d|--data-dir)
            DATA_DIR="$2"
            shift 2
            ;;
        -h|--help)
            usage
            ;;
        *)
            error "Unknown option: $1"
            ;;
    esac
done

# Validate required parameters
if [ -z "$PROJECT" ] || [ -z "$TARGET_TIME" ]; then
    error "Missing required parameters. Use --help for usage information."
fi

# Set default container name if not provided
if [ -z "$CONTAINER" ]; then
    CONTAINER="supabase-${PROJECT}-primary"
fi

# Set default data directory
if [ -z "$DATA_DIR" ]; then
    DATA_DIR="/var/lib/postgresql/data"
fi

BACKUP_DIR="/backups/${PROJECT}"
ARCHIVE_DIR="${BACKUP_DIR}/archive"

log "=========================================="
log "Point-in-Time Recovery"
log "=========================================="
log "Project: $PROJECT"
log "Target Time: $TARGET_TIME"
log "Container: $CONTAINER"
log "=========================================="

# Function to find the most recent backup before target time
find_base_backup() {
    log "Finding appropriate base backup..."
    
    if [ -n "$BACKUP_FILE" ]; then
        if [ -f "$BACKUP_FILE" ]; then
            log "Using specified backup: $BACKUP_FILE"
            echo "$BACKUP_FILE"
            return 0
        else
            error "Specified backup file not found: $BACKUP_FILE"
        fi
    fi
    
    # Convert target time to timestamp
    local target_ts=$(date -d "$TARGET_TIME" +%s)
    
    # Find the most recent backup before target time
    local backup_file=""
    for file in $(ls -t "${BACKUP_DIR}"/*.sql.gz 2>/dev/null); do
        local file_ts=$(stat -c %Y "$file")
        if [ $file_ts -lt $target_ts ]; then
            backup_file="$file"
            break
        fi
    done
    
    if [ -z "$backup_file" ]; then
        error "No suitable backup found before target time"
    fi
    
    log "Found base backup: $(basename $backup_file)"
    echo "$backup_file"
}

# Function to stop the database container
stop_database() {
    log "Stopping database container: $CONTAINER"
    docker compose stop "$CONTAINER"
    
    # Wait for container to stop
    local count=0
    while docker compose ps "$CONTAINER" | grep -q "Up"; do
        sleep 1
        count=$((count + 1))
        if [ $count -gt 30 ]; then
            error "Container failed to stop"
        fi
    done
    
    log "✓ Container stopped"
}

# Function to restore base backup
restore_base_backup() {
    local backup_file=$1
    
    log "Restoring base backup..."
    
    # Verify checksum
    if [ -f "${backup_file}.sha256" ]; then
        log "Verifying backup integrity..."
        sha256sum -c "${backup_file}.sha256" || error "Backup checksum verification failed"
        log "✓ Backup integrity verified"
    fi
    
    # Start container in recovery mode
    log "Starting container for restore..."
    docker compose up -d "$CONTAINER"
    
    # Wait for PostgreSQL to be ready
    local count=0
    while ! docker compose exec "$CONTAINER" pg_isready -U postgres >/dev/null 2>&1; do
        sleep 2
        count=$((count + 1))
        if [ $count -gt 60 ]; then
            error "Database failed to start"
        fi
    done
    
    # Drop existing database and restore
    log "Restoring database from backup..."
    docker compose exec -T "$CONTAINER" bash -c "
        export PGPASSWORD=\$POSTGRES_PASSWORD
        psql -U postgres -c 'DROP DATABASE IF EXISTS postgres_recovery;'
        psql -U postgres -c 'CREATE DATABASE postgres_recovery;'
    "
    
    gunzip -c "$backup_file" | docker compose exec -T "$CONTAINER" \
        pg_restore -U postgres -d postgres_recovery -v
    
    log "✓ Base backup restored"
}

# Function to setup recovery configuration
setup_recovery() {
    log "Setting up recovery configuration..."
    
    # Create recovery.conf for PITR
    docker compose exec "$CONTAINER" bash -c "cat > ${DATA_DIR}/recovery.signal << 'EOF'
EOF
"
    
    # Add recovery settings to postgresql.conf
    docker compose exec "$CONTAINER" bash -c "cat >> ${DATA_DIR}/postgresql.conf << 'EOF'
# Recovery settings
restore_command = 'cp ${ARCHIVE_DIR}/%f %p'
recovery_target_time = '${TARGET_TIME}'
recovery_target_action = 'promote'
EOF
"
    
    log "✓ Recovery configuration created"
}

# Function to perform recovery
perform_recovery() {
    log "Starting recovery process..."
    
    # Restart PostgreSQL to begin recovery
    docker compose restart "$CONTAINER"
    
    # Monitor recovery progress
    log "Monitoring recovery progress (this may take several minutes)..."
    
    local recovered=false
    local count=0
    while [ $count -lt 300 ]; do
        # Check if recovery is complete
        if docker compose exec "$CONTAINER" psql -U postgres -c "SELECT pg_is_in_recovery();" 2>/dev/null | grep -q "f"; then
            recovered=true
            break
        fi
        
        echo -n "."
        sleep 5
        count=$((count + 5))
    done
    
    echo ""
    
    if [ "$recovered" = true ]; then
        log "✓ Recovery completed successfully"
    else
        error "Recovery timed out or failed"
    fi
}

# Function to verify recovery
verify_recovery() {
    log "Verifying recovery..."
    
    # Check database is accessible
    if docker compose exec "$CONTAINER" psql -U postgres -c "SELECT version();" >/dev/null 2>&1; then
        log "✓ Database is accessible"
    else
        error "Database verification failed"
    fi
    
    # Show recovery time
    local recovery_time=$(docker compose exec "$CONTAINER" psql -U postgres -t -c "SELECT pg_last_xact_replay_timestamp();")
    log "Recovery timestamp: $recovery_time"
    
    # Rename recovered database
    docker compose exec "$CONTAINER" bash -c "
        export PGPASSWORD=\$POSTGRES_PASSWORD
        psql -U postgres -c 'ALTER DATABASE postgres RENAME TO postgres_old;'
        psql -U postgres -c 'ALTER DATABASE postgres_recovery RENAME TO postgres;'
    "
    
    log "✓ Recovery verified"
}

# Function to create recovery report
create_recovery_report() {
    local report_file="${BACKUP_DIR}/recovery_report_$(date +%Y%m%d_%H%M%S).txt"
    
    {
        echo "CliniVault Point-in-Time Recovery Report"
        echo "=========================================="
        echo "Project: $PROJECT"
        echo "Target Time: $TARGET_TIME"
        echo "Recovery Time: $(date)"
        echo "Container: $CONTAINER"
        echo "Base Backup: $(basename $BACKUP_FILE)"
        echo ""
        echo "Database Status:"
        docker compose exec "$CONTAINER" psql -U postgres -c "SELECT version();"
        echo ""
        echo "Recovery Timestamp:"
        docker compose exec "$CONTAINER" psql -U postgres -t -c "SELECT pg_last_xact_replay_timestamp();"
        echo ""
        echo "=========================================="
    } > "$report_file"
    
    log "✓ Recovery report created: $report_file"
    
    # Send notification
    if [ -n "$SLACK_WEBHOOK_URL" ]; then
        curl -X POST "$SLACK_WEBHOOK_URL" \
            -H 'Content-Type: application/json' \
            -d "{\"text\":\"✅ PITR completed for $PROJECT\n\`\`\`$(cat $report_file)\`\`\`\"}"
    fi
}

# Main recovery process
main() {
    # Confirmation prompt
    warn "WARNING: This will restore the database to: $TARGET_TIME"
    read -p "Do you want to continue? (yes/no): " confirm
    
    if [ "$confirm" != "yes" ]; then
        log "Recovery cancelled by user"
        exit 0
    fi
    
    # Find base backup
    BACKUP_FILE=$(find_base_backup)
    
    # Stop database
    stop_database
    
    # Restore base backup
    restore_base_backup "$BACKUP_FILE"
    
    # Setup recovery
    setup_recovery
    
    # Perform recovery
    perform_recovery
    
    # Verify recovery
    verify_recovery
    
    # Create report
    create_recovery_report
    
    log "=========================================="
    log "Point-in-Time Recovery Completed"
    log "=========================================="
}

# Run main function
main

exit 0
