-- Supabase Keycloak Database Initialization
-- Optimized for authentication workload

-- Create dedicated schema for Keycloak
CREATE SCHEMA IF NOT EXISTS keycloak;

-- Set default schema
ALTER DATABASE postgres SET search_path TO keycloak, public;

-- Create Keycloak user with limited permissions
CREATE USER IF NOT EXISTS keycloak_user WITH PASSWORD 'keycloak_user_pass';
GRANT CONNECT ON DATABASE postgres TO keycloak_user;
GRANT ALL PRIVILEGES ON SCHEMA keycloak TO keycloak_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA keycloak TO keycloak_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA keycloak TO keycloak_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA keycloak GRANT ALL ON TABLES TO keycloak_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA keycloak GRANT ALL ON SEQUENCES TO keycloak_user;

-- Create indexes for common Keycloak queries
-- These will be populated by Keycloak automatically

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Optimize for auth workload
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
ALTER SYSTEM SET default_statistics_target = 100;
ALTER SYSTEM SET random_page_cost = 1.1;
ALTER SYSTEM SET effective_io_concurrency = 200;

-- Create replication publication for CDC
CREATE PUBLICATION keycloak_events FOR ALL TABLES;

-- Create webhook trigger function for user events
CREATE OR REPLACE FUNCTION notify_user_change()
RETURNS TRIGGER AS $$
BEGIN
    PERFORM pg_notify(
        'keycloak_user_event',
        json_build_object(
            'operation', TG_OP,
            'user_id', COALESCE(NEW.id, OLD.id),
            'timestamp', NOW()
        )::text
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Note: Triggers will be created by Keycloak on user_entity table
-- We'll add them in a post-initialization script

-- Create read-only role for sync service
CREATE ROLE keycloak_readonly;
GRANT CONNECT ON DATABASE postgres TO keycloak_readonly;
GRANT USAGE ON SCHEMA keycloak TO keycloak_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA keycloak TO keycloak_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA keycloak GRANT SELECT ON TABLES TO keycloak_readonly;

-- Create sync service user
CREATE USER sync_service WITH PASSWORD 'sync_service_pass';
GRANT keycloak_readonly TO sync_service;

-- Performance monitoring view
CREATE OR REPLACE VIEW keycloak.active_sessions_count AS
SELECT 
    COUNT(*) as session_count,
    COUNT(DISTINCT user_id) as unique_users
FROM keycloak.user_session;

-- Audit log for authentication events
CREATE TABLE IF NOT EXISTS keycloak.auth_audit_log (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(100) NOT NULL,
    user_id VARCHAR(255),
    client_id VARCHAR(255),
    ip_address INET,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    details JSONB
);

CREATE INDEX idx_auth_audit_timestamp ON keycloak.auth_audit_log(timestamp DESC);
CREATE INDEX idx_auth_audit_user ON keycloak.auth_audit_log(user_id);

-- Retention policy: Keep audit logs for 90 days
CREATE OR REPLACE FUNCTION cleanup_old_audit_logs()
RETURNS void AS $$
BEGIN
    DELETE FROM keycloak.auth_audit_log 
    WHERE timestamp < NOW() - INTERVAL '90 days';
END;
$$ LANGUAGE plpgsql;

-- Schedule cleanup (requires pg_cron extension if available)
-- SELECT cron.schedule('cleanup-auth-logs', '0 2 * * *', 'SELECT cleanup_old_audit_logs();');

COMMENT ON SCHEMA keycloak IS 'Dedicated schema for Keycloak authentication data';
COMMENT ON TABLE keycloak.auth_audit_log IS 'Audit log for authentication events (90 day retention)';
