#!/bin/bash

# CliniVault Automated Backup Script
# Performs full and incremental backups with PITR support

set -e

# Configuration
BACKUP_DIR="/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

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
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

# Function to backup a database
backup_database() {
    local container=$1
    local db_name=$2
    local project=$3
    local password=$4
    
    log "Starting backup for $project ($db_name)"
    
    local backup_file="${BACKUP_DIR}/${project}/${db_name}_${TIMESTAMP}.sql.gz"
    mkdir -p "${BACKUP_DIR}/${project}"
    
    # Full database dump
    docker compose exec -T -e PGPASSWORD="$password" "$container" \
        pg_dump -U postgres -d postgres -F c -Z 9 > "$backup_file"
    
    if [ $? -eq 0 ]; then
        local size=$(du -h "$backup_file" | cut -f1)
        log "✓ Backup completed: $backup_file ($size)"
        
        # Create checksum
        sha256sum "$backup_file" > "${backup_file}.sha256"
        
        # Upload to S3 (if configured)
        if [ -n "$AWS_S3_BUCKET" ]; then
            aws s3 cp "$backup_file" "s3://${AWS_S3_BUCKET}/clinivault/${project}/" \
                --storage-class STANDARD_IA
            log "✓ Uploaded to S3"
        fi
    else
        error "Backup failed for $project"
        return 1
    fi
}

# Function to backup WAL archives
backup_wal_archives() {
    local project=$1
    local archive_dir="${BACKUP_DIR}/${project}/archive"
    
    if [ -d "$archive_dir" ]; then
        log "Archiving WAL files for $project"
        
        # Compress old WAL files
        find "$archive_dir" -name "*.wal" -mtime +1 -exec gzip {} \;
        
        # Upload to S3
        if [ -n "$AWS_S3_BUCKET" ]; then
            aws s3 sync "$archive_dir" "s3://${AWS_S3_BUCKET}/clinivault/${project}/wal/" \
                --storage-class GLACIER_IR \
                --exclude "*" --include "*.gz"
        fi
        
        # Remove old archives
        find "$archive_dir" -name "*.gz" -mtime +$RETENTION_DAYS -delete
        log "✓ WAL archive completed for $project"
    fi
}

# Function to verify backup
verify_backup() {
    local backup_file=$1
    
    log "Verifying backup: $backup_file"
    
    # Check file exists and is not empty
    if [ ! -s "$backup_file" ]; then
        error "Backup file is empty or missing"
        return 1
    fi
    
    # Verify checksum
    if [ -f "${backup_file}.sha256" ]; then
        sha256sum -c "${backup_file}.sha256" >/dev/null 2>&1
        if [ $? -eq 0 ]; then
            log "✓ Checksum verified"
        else
            error "Checksum verification failed"
            return 1
        fi
    fi
    
    return 0
}

# Function to cleanup old backups
cleanup_old_backups() {
    local project=$1
    
    log "Cleaning up old backups for $project (retention: ${RETENTION_DAYS} days)"
    
    find "${BACKUP_DIR}/${project}" -name "*.sql.gz" -mtime +$RETENTION_DAYS -delete
    find "${BACKUP_DIR}/${project}" -name "*.sha256" -mtime +$RETENTION_DAYS -delete
    
    log "✓ Cleanup completed for $project"
}

# Main backup process
main() {
    log "=========================================="
    log "CliniVault Backup Process Started"
    log "=========================================="
    
    # Source environment variables
    if [ -f ".env.production" ]; then
        source .env.production
    fi
    
    # Backup each database
    backup_database "supabase-keycloak-primary" "postgres" "keycloak" "$KEYCLOAK_DB_PASSWORD"
    backup_wal_archives "keycloak"
    cleanup_old_backups "keycloak"
    
    backup_database "supabase-fhir-primary" "postgres" "fhir" "$FHIR_DB_PASSWORD"
    backup_wal_archives "fhir"
    cleanup_old_backups "fhir"
    
    backup_database "supabase-app-primary" "postgres" "app" "$APP_DB_PASSWORD"
    backup_wal_archives "app"
    cleanup_old_backups "app"
    
    backup_database "supabase-analytics-primary" "postgres" "analytics" "$ANALYTICS_DB_PASSWORD"
    backup_wal_archives "analytics"
    cleanup_old_backups "analytics"
    
    # Generate backup report
    generate_backup_report
    
    log "=========================================="
    log "Backup Process Completed Successfully"
    log "=========================================="
}

# Function to generate backup report
generate_backup_report() {
    local report_file="${BACKUP_DIR}/backup_report_${TIMESTAMP}.txt"
    
    {
        echo "CliniVault Backup Report"
        echo "Date: $(date)"
        echo "=========================================="
        echo ""
        
        for project in keycloak fhir app analytics; do
            echo "Project: $project"
            echo "----------------------------------------"
            
            local latest_backup=$(ls -t "${BACKUP_DIR}/${project}"/*.sql.gz 2>/dev/null | head -1)
            if [ -n "$latest_backup" ]; then
                echo "Latest backup: $(basename $latest_backup)"
                echo "Size: $(du -h $latest_backup | cut -f1)"
                echo "Date: $(stat -c %y $latest_backup)"
            else
                echo "No backups found"
            fi
            echo ""
        done
        
        echo "=========================================="
        echo "Total backup size: $(du -sh ${BACKUP_DIR} | cut -f1)"
        echo "Backup location: ${BACKUP_DIR}"
        
        if [ -n "$AWS_S3_BUCKET" ]; then
            echo "S3 bucket: s3://${AWS_S3_BUCKET}/clinivault/"
        fi
    } > "$report_file"
    
    log "✓ Backup report generated: $report_file"
    
    # Send notification (if configured)
    if [ -n "$SLACK_WEBHOOK_URL" ]; then
        curl -X POST "$SLACK_WEBHOOK_URL" \
            -H 'Content-Type: application/json' \
            -d "{\"text\":\"✅ CliniVault backup completed successfully\n\`\`\`$(cat $report_file)\`\`\`\"}"
    fi
}

# Run main function
main

exit 0
