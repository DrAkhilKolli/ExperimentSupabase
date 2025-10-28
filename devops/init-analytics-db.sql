-- Supabase Analytics Database Initialization
-- Optimized for OLAP workload and reporting

-- Create schemas
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS reporting;
CREATE SCHEMA IF NOT EXISTS metrics;

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";  -- Query performance tracking
CREATE EXTENSION IF NOT EXISTS "tablefunc";  -- Crosstab functionality
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- ============================================================================
-- Dimension Tables (Star Schema)
-- ============================================================================

-- Time dimension
CREATE TABLE analytics.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    week INTEGER NOT NULL,
    day_of_month INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name TEXT NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    is_holiday BOOLEAN DEFAULT FALSE
);

-- Generate date dimension for 10 years
INSERT INTO analytics.dim_date
SELECT 
    TO_CHAR(date_val, 'YYYYMMDD')::INTEGER as date_key,
    date_val as full_date,
    EXTRACT(YEAR FROM date_val)::INTEGER as year,
    EXTRACT(QUARTER FROM date_val)::INTEGER as quarter,
    EXTRACT(MONTH FROM date_val)::INTEGER as month,
    TO_CHAR(date_val, 'Month') as month_name,
    EXTRACT(WEEK FROM date_val)::INTEGER as week,
    EXTRACT(DAY FROM date_val)::INTEGER as day_of_month,
    EXTRACT(DOW FROM date_val)::INTEGER as day_of_week,
    TO_CHAR(date_val, 'Day') as day_name,
    CASE WHEN EXTRACT(DOW FROM date_val) IN (0, 6) THEN TRUE ELSE FALSE END as is_weekend
FROM generate_series(
    '2020-01-01'::DATE,
    '2030-12-31'::DATE,
    '1 day'::INTERVAL
) date_val;

-- User dimension (synced from Keycloak)
CREATE TABLE analytics.dim_user (
    user_key SERIAL PRIMARY KEY,
    keycloak_user_id TEXT UNIQUE NOT NULL,
    email TEXT,
    user_type TEXT,  -- doctor, nurse, patient, admin
    department TEXT,
    specialty TEXT,
    created_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    last_sync TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_dim_user_keycloak_id ON analytics.dim_user(keycloak_user_id);

-- FHIR resource dimension
CREATE TABLE analytics.dim_fhir_resource (
    resource_key SERIAL PRIMARY KEY,
    resource_type TEXT NOT NULL,
    resource_id TEXT NOT NULL,
    resource_category TEXT,
    created_date DATE,
    last_sync TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(resource_type, resource_id)
);

-- ============================================================================
-- Fact Tables
-- ============================================================================

-- Authentication events fact
CREATE TABLE analytics.fact_auth_events (
    event_id BIGSERIAL PRIMARY KEY,
    date_key INTEGER REFERENCES analytics.dim_date(date_key),
    user_key INTEGER REFERENCES analytics.dim_user(user_key),
    event_type TEXT NOT NULL,  -- login, logout, token_refresh, failed_login
    client_id TEXT,
    ip_address INET,
    success BOOLEAN NOT NULL,
    session_duration_seconds INTEGER,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_fact_auth_date ON analytics.fact_auth_events(date_key);
CREATE INDEX idx_fact_auth_user ON analytics.fact_auth_events(user_key);
CREATE INDEX idx_fact_auth_timestamp ON analytics.fact_auth_events(timestamp DESC);

-- FHIR access fact
CREATE TABLE analytics.fact_fhir_access (
    access_id BIGSERIAL PRIMARY KEY,
    date_key INTEGER REFERENCES analytics.dim_date(date_key),
    user_key INTEGER REFERENCES analytics.dim_user(user_key),
    resource_key INTEGER REFERENCES analytics.dim_fhir_resource(resource_key),
    operation TEXT NOT NULL,  -- READ, CREATE, UPDATE, DELETE
    response_time_ms INTEGER,
    success BOOLEAN NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_fact_fhir_date ON analytics.fact_fhir_access(date_key);
CREATE INDEX idx_fact_fhir_user ON analytics.fact_fhir_access(user_key);
CREATE INDEX idx_fact_fhir_resource ON analytics.fact_fhir_access(resource_key);
CREATE INDEX idx_fact_fhir_timestamp ON analytics.fact_fhir_access(timestamp DESC);

-- Appointment metrics fact
CREATE TABLE analytics.fact_appointments (
    appointment_id BIGSERIAL PRIMARY KEY,
    date_key INTEGER REFERENCES analytics.dim_date(date_key),
    patient_key INTEGER REFERENCES analytics.dim_user(user_key),
    clinician_key INTEGER REFERENCES analytics.dim_user(user_key),
    appointment_type TEXT,
    status TEXT,
    duration_minutes INTEGER,
    no_show BOOLEAN DEFAULT FALSE,
    cancellation_notice_hours INTEGER,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_fact_appt_date ON analytics.fact_appointments(date_key);
CREATE INDEX idx_fact_appt_patient ON analytics.fact_appointments(patient_key);
CREATE INDEX idx_fact_appt_clinician ON analytics.fact_appointments(clinician_key);

-- System usage metrics
CREATE TABLE analytics.fact_system_usage (
    usage_id BIGSERIAL PRIMARY KEY,
    date_key INTEGER REFERENCES analytics.dim_date(date_key),
    hour INTEGER NOT NULL,
    service_name TEXT NOT NULL,
    request_count INTEGER NOT NULL,
    error_count INTEGER NOT NULL DEFAULT 0,
    avg_response_time_ms NUMERIC(10, 2),
    p95_response_time_ms NUMERIC(10, 2),
    cpu_usage_percent NUMERIC(5, 2),
    memory_usage_mb INTEGER,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_fact_usage_date ON analytics.fact_system_usage(date_key, hour);
CREATE INDEX idx_fact_usage_service ON analytics.fact_system_usage(service_name);

-- ============================================================================
-- Aggregated Reporting Tables
-- ============================================================================

-- Daily active users
CREATE TABLE reporting.daily_active_users (
    report_date DATE PRIMARY KEY,
    total_users INTEGER NOT NULL,
    doctors INTEGER DEFAULT 0,
    nurses INTEGER DEFAULT 0,
    patients INTEGER DEFAULT 0,
    admins INTEGER DEFAULT 0,
    new_users INTEGER DEFAULT 0,
    calculated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Weekly system health
CREATE TABLE reporting.weekly_system_health (
    week_start DATE PRIMARY KEY,
    total_requests INTEGER NOT NULL,
    total_errors INTEGER NOT NULL,
    error_rate NUMERIC(5, 2) GENERATED ALWAYS AS (
        CASE WHEN total_requests > 0 
        THEN (total_errors::NUMERIC / total_requests * 100)
        ELSE 0 END
    ) STORED,
    avg_response_time_ms NUMERIC(10, 2),
    uptime_percent NUMERIC(5, 2),
    calculated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Monthly clinical metrics
CREATE TABLE reporting.monthly_clinical_metrics (
    month_start DATE PRIMARY KEY,
    total_appointments INTEGER NOT NULL,
    completed_appointments INTEGER NOT NULL,
    cancelled_appointments INTEGER NOT NULL,
    no_show_appointments INTEGER NOT NULL,
    avg_appointment_duration_minutes NUMERIC(10, 2),
    total_patients_seen INTEGER NOT NULL,
    new_patients INTEGER NOT NULL,
    calculated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- Materialized Views for Fast Queries
-- ============================================================================

-- Active users summary
CREATE MATERIALIZED VIEW metrics.active_users_summary AS
SELECT 
    u.user_type,
    COUNT(*) as total_users,
    COUNT(*) FILTER (WHERE u.is_active) as active_users,
    COUNT(*) FILTER (WHERE u.created_date >= CURRENT_DATE - INTERVAL '30 days') as new_users_30d
FROM analytics.dim_user u
GROUP BY u.user_type;

CREATE UNIQUE INDEX idx_active_users_summary ON metrics.active_users_summary(user_type);

-- Authentication trends (last 7 days)
CREATE MATERIALIZED VIEW metrics.auth_trends_7d AS
SELECT 
    d.full_date,
    COUNT(*) as total_logins,
    COUNT(*) FILTER (WHERE f.success) as successful_logins,
    COUNT(*) FILTER (WHERE NOT f.success) as failed_logins,
    COUNT(DISTINCT f.user_key) as unique_users
FROM analytics.fact_auth_events f
JOIN analytics.dim_date d ON f.date_key = d.date_key
WHERE d.full_date >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY d.full_date
ORDER BY d.full_date;

CREATE UNIQUE INDEX idx_auth_trends_7d_date ON metrics.auth_trends_7d(full_date);

-- FHIR resource access patterns
CREATE MATERIALIZED VIEW metrics.fhir_access_patterns AS
SELECT 
    dr.resource_type,
    f.operation,
    COUNT(*) as access_count,
    AVG(f.response_time_ms) as avg_response_time,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY f.response_time_ms) as p95_response_time
FROM analytics.fact_fhir_access f
JOIN analytics.dim_fhir_resource dr ON f.resource_key = dr.resource_key
WHERE f.timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY dr.resource_type, f.operation;

CREATE UNIQUE INDEX idx_fhir_patterns ON metrics.fhir_access_patterns(resource_type, operation);

-- ============================================================================
-- Analytics Functions
-- ============================================================================

-- Refresh all materialized views
CREATE OR REPLACE FUNCTION analytics.refresh_all_metrics()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY metrics.active_users_summary;
    REFRESH MATERIALIZED VIEW CONCURRENTLY metrics.auth_trends_7d;
    REFRESH MATERIALIZED VIEW CONCURRENTLY metrics.fhir_access_patterns;
END;
$$ LANGUAGE plpgsql;

-- Calculate daily active users
CREATE OR REPLACE FUNCTION reporting.calculate_daily_active_users(target_date DATE DEFAULT CURRENT_DATE)
RETURNS void AS $$
BEGIN
    INSERT INTO reporting.daily_active_users (
        report_date,
        total_users,
        doctors,
        nurses,
        patients,
        admins,
        new_users
    )
    SELECT 
        target_date,
        COUNT(DISTINCT f.user_key),
        COUNT(DISTINCT f.user_key) FILTER (WHERE u.user_type = 'doctor'),
        COUNT(DISTINCT f.user_key) FILTER (WHERE u.user_type = 'nurse'),
        COUNT(DISTINCT f.user_key) FILTER (WHERE u.user_type = 'patient'),
        COUNT(DISTINCT f.user_key) FILTER (WHERE u.user_type = 'admin'),
        COUNT(DISTINCT u.user_key) FILTER (WHERE u.created_date = target_date)
    FROM analytics.fact_auth_events f
    JOIN analytics.dim_date d ON f.date_key = d.date_key
    JOIN analytics.dim_user u ON f.user_key = u.user_key
    WHERE d.full_date = target_date
    ON CONFLICT (report_date) DO UPDATE SET
        total_users = EXCLUDED.total_users,
        doctors = EXCLUDED.doctors,
        nurses = EXCLUDED.nurses,
        patients = EXCLUDED.patients,
        admins = EXCLUDED.admins,
        new_users = EXCLUDED.new_users,
        calculated_at = NOW();
END;
$$ LANGUAGE plpgsql;

-- Data retention policy (keep raw facts for 2 years)
CREATE OR REPLACE FUNCTION analytics.cleanup_old_facts()
RETURNS void AS $$
BEGIN
    DELETE FROM analytics.fact_auth_events 
    WHERE timestamp < NOW() - INTERVAL '2 years';
    
    DELETE FROM analytics.fact_fhir_access 
    WHERE timestamp < NOW() - INTERVAL '2 years';
    
    DELETE FROM analytics.fact_system_usage 
    WHERE timestamp < NOW() - INTERVAL '2 years';
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- Data Loading Functions (for ETL)
-- ============================================================================

-- Sync user dimension from Keycloak
CREATE OR REPLACE FUNCTION analytics.sync_user_dimension(
    p_keycloak_user_id TEXT,
    p_email TEXT,
    p_user_type TEXT,
    p_department TEXT DEFAULT NULL,
    p_specialty TEXT DEFAULT NULL
) RETURNS INTEGER AS $$
DECLARE
    v_user_key INTEGER;
BEGIN
    INSERT INTO analytics.dim_user (
        keycloak_user_id,
        email,
        user_type,
        department,
        specialty,
        created_date,
        is_active,
        last_sync
    ) VALUES (
        p_keycloak_user_id,
        p_email,
        p_user_type,
        p_department,
        p_specialty,
        CURRENT_DATE,
        TRUE,
        NOW()
    )
    ON CONFLICT (keycloak_user_id) DO UPDATE SET
        email = EXCLUDED.email,
        user_type = EXCLUDED.user_type,
        department = EXCLUDED.department,
        specialty = EXCLUDED.specialty,
        last_sync = NOW()
    RETURNING user_key INTO v_user_key;
    
    RETURN v_user_key;
END;
$$ LANGUAGE plpgsql;

-- Load authentication event
CREATE OR REPLACE FUNCTION analytics.load_auth_event(
    p_keycloak_user_id TEXT,
    p_event_type TEXT,
    p_client_id TEXT,
    p_ip_address INET,
    p_success BOOLEAN,
    p_timestamp TIMESTAMPTZ DEFAULT NOW()
) RETURNS BIGINT AS $$
DECLARE
    v_event_id BIGINT;
    v_user_key INTEGER;
    v_date_key INTEGER;
BEGIN
    -- Get user key
    SELECT user_key INTO v_user_key
    FROM analytics.dim_user
    WHERE keycloak_user_id = p_keycloak_user_id;
    
    -- Get date key
    SELECT date_key INTO v_date_key
    FROM analytics.dim_date
    WHERE full_date = p_timestamp::DATE;
    
    -- Insert fact
    INSERT INTO analytics.fact_auth_events (
        date_key,
        user_key,
        event_type,
        client_id,
        ip_address,
        success,
        timestamp
    ) VALUES (
        v_date_key,
        v_user_key,
        p_event_type,
        p_client_id,
        p_ip_address,
        p_success,
        p_timestamp
    ) RETURNING event_id INTO v_event_id;
    
    RETURN v_event_id;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- Optimize for OLAP
-- ============================================================================

ALTER SYSTEM SET shared_buffers = '1GB';
ALTER SYSTEM SET effective_cache_size = '4GB';
ALTER SYSTEM SET work_mem = '64MB';
ALTER SYSTEM SET maintenance_work_mem = '512MB';
ALTER SYSTEM SET max_parallel_workers_per_gather = 4;
ALTER SYSTEM SET max_parallel_workers = 8;
ALTER SYSTEM SET random_page_cost = 1.1;
ALTER SYSTEM SET effective_io_concurrency = 200;

-- Enable parallel query execution
ALTER TABLE analytics.fact_auth_events SET (parallel_workers = 4);
ALTER TABLE analytics.fact_fhir_access SET (parallel_workers = 4);
ALTER TABLE analytics.fact_appointments SET (parallel_workers = 4);

COMMENT ON SCHEMA analytics IS 'Analytics data warehouse - star schema with facts and dimensions';
COMMENT ON SCHEMA reporting IS 'Pre-aggregated reports and dashboards';
COMMENT ON SCHEMA metrics IS 'Real-time metrics and materialized views';
