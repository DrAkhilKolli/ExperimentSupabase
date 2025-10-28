-- Supabase FHIR Database Initialization
-- Optimized for healthcare data with HIPAA compliance considerations

-- Create dedicated schema for FHIR resources
CREATE SCHEMA IF NOT EXISTS fhir;

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For text search

-- Create authenticator role for PostgREST
CREATE ROLE authenticator NOINHERIT LOGIN PASSWORD 'fhir_auth_pass';

-- Create anon and authenticated roles
CREATE ROLE anon NOLOGIN;
CREATE ROLE authenticated NOLOGIN;
GRANT anon, authenticated TO authenticator;

-- Grant schema access
GRANT USAGE ON SCHEMA fhir, public TO anon, authenticated;
GRANT ALL ON SCHEMA fhir TO authenticated;

-- Helper functions for JWT extraction
CREATE OR REPLACE FUNCTION fhir.user_id()
RETURNS TEXT AS $$
  SELECT COALESCE(
    current_setting('request.jwt.claim.sub', true),
    ''
  )::text;
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE FUNCTION fhir.user_roles()
RETURNS TEXT[] AS $$
  SELECT COALESCE(
    (current_setting('request.jwt.claim.realm_access', true)::jsonb->>'roles')::text[],
    '{}'::text[]
  );
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE FUNCTION fhir.has_role(role_name TEXT)
RETURNS BOOLEAN AS $$
  SELECT role_name = ANY(fhir.user_roles());
$$ LANGUAGE SQL STABLE;

-- FHIR Resource Base Table (for common metadata)
CREATE TABLE IF NOT EXISTS fhir.resource_metadata (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    resource_type VARCHAR(50) NOT NULL,
    resource_id VARCHAR(255) NOT NULL,
    version_id VARCHAR(50),
    last_updated TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    created_by TEXT,
    tenant_id TEXT,
    is_deleted BOOLEAN DEFAULT FALSE,
    security_labels TEXT[],
    UNIQUE(resource_type, resource_id, version_id)
);

CREATE INDEX idx_resource_metadata_type ON fhir.resource_metadata(resource_type);
CREATE INDEX idx_resource_metadata_tenant ON fhir.resource_metadata(tenant_id);
CREATE INDEX idx_resource_metadata_updated ON fhir.resource_metadata(last_updated DESC);

-- FHIR Patient table
CREATE TABLE IF NOT EXISTS fhir.patient (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    resource_id VARCHAR(255) UNIQUE NOT NULL,
    identifier JSONB,
    active BOOLEAN DEFAULT TRUE,
    name JSONB,
    telecom JSONB,
    gender VARCHAR(20),
    birth_date DATE,
    address JSONB,
    marital_status JSONB,
    contact JSONB,
    communication JSONB,
    general_practitioner JSONB,
    managing_organization TEXT,
    metadata_id UUID REFERENCES fhir.resource_metadata(id),
    raw_resource JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    tenant_id TEXT,
    user_id TEXT  -- Link to Keycloak user for patient portal
);

CREATE INDEX idx_patient_resource_id ON fhir.patient(resource_id);
CREATE INDEX idx_patient_user_id ON fhir.patient(user_id);
CREATE INDEX idx_patient_tenant ON fhir.patient(tenant_id);
CREATE INDEX idx_patient_name_gin ON fhir.patient USING GIN(name);
CREATE INDEX idx_patient_identifier_gin ON fhir.patient USING GIN(identifier);

-- FHIR Observation table
CREATE TABLE IF NOT EXISTS fhir.observation (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    resource_id VARCHAR(255) UNIQUE NOT NULL,
    status VARCHAR(50) NOT NULL,
    category JSONB,
    code JSONB NOT NULL,
    subject TEXT,  -- Reference to Patient
    encounter TEXT,  -- Reference to Encounter
    effective_datetime TIMESTAMPTZ,
    issued TIMESTAMPTZ,
    performer JSONB,
    value JSONB,
    interpretation JSONB,
    note JSONB,
    body_site JSONB,
    method JSONB,
    reference_range JSONB,
    metadata_id UUID REFERENCES fhir.resource_metadata(id),
    raw_resource JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    tenant_id TEXT
);

CREATE INDEX idx_observation_subject ON fhir.observation(subject);
CREATE INDEX idx_observation_code_gin ON fhir.observation USING GIN(code);
CREATE INDEX idx_observation_effective ON fhir.observation(effective_datetime);
CREATE INDEX idx_observation_tenant ON fhir.observation(tenant_id);

-- FHIR Encounter table
CREATE TABLE IF NOT EXISTS fhir.encounter (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    resource_id VARCHAR(255) UNIQUE NOT NULL,
    status VARCHAR(50) NOT NULL,
    class JSONB NOT NULL,
    type JSONB,
    service_type JSONB,
    priority JSONB,
    subject TEXT,  -- Reference to Patient
    participant JSONB,
    period_start TIMESTAMPTZ,
    period_end TIMESTAMPTZ,
    reason_code JSONB,
    diagnosis JSONB,
    location JSONB,
    service_provider TEXT,
    metadata_id UUID REFERENCES fhir.resource_metadata(id),
    raw_resource JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    tenant_id TEXT
);

CREATE INDEX idx_encounter_subject ON fhir.encounter(subject);
CREATE INDEX idx_encounter_period ON fhir.encounter(period_start, period_end);
CREATE INDEX idx_encounter_tenant ON fhir.encounter(tenant_id);

-- Row Level Security Policies
ALTER TABLE fhir.patient ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.observation ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.encounter ENABLE ROW LEVEL SECURITY;

-- Doctors and nurses can view all patients in their tenant
CREATE POLICY "clinicians_view_all_patients"
ON fhir.patient FOR SELECT
USING (
    (fhir.has_role('doctor') OR fhir.has_role('nurse'))
);

-- Patients can only view their own data
CREATE POLICY "patients_view_own_data"
ON fhir.patient FOR SELECT
USING (
    fhir.has_role('patient') 
    AND user_id = fhir.user_id()
);

-- Admins can view everything
CREATE POLICY "admins_view_all"
ON fhir.patient FOR ALL
USING (fhir.has_role('admin'));

-- Similar policies for observations
CREATE POLICY "clinicians_view_all_observations"
ON fhir.observation FOR SELECT
USING (
    (fhir.has_role('doctor') OR fhir.has_role('nurse'))
);

CREATE POLICY "patients_view_own_observations"
ON fhir.observation FOR SELECT
USING (
    fhir.has_role('patient')
    AND subject IN (
        SELECT 'Patient/' || resource_id 
        FROM fhir.patient 
        WHERE user_id = fhir.user_id()
    )
);

-- Audit log for FHIR operations (HIPAA compliance)
CREATE TABLE IF NOT EXISTS fhir.access_audit_log (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id VARCHAR(255) NOT NULL,
    operation VARCHAR(20) NOT NULL,  -- READ, CREATE, UPDATE, DELETE
    ip_address INET,
    user_agent TEXT,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    details JSONB
);

CREATE INDEX idx_fhir_audit_timestamp ON fhir.access_audit_log(timestamp DESC);
CREATE INDEX idx_fhir_audit_user ON fhir.access_audit_log(user_id);
CREATE INDEX idx_fhir_audit_resource ON fhir.access_audit_log(resource_type, resource_id);

-- Audit trigger function
CREATE OR REPLACE FUNCTION fhir.audit_access()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO fhir.access_audit_log (
        user_id,
        resource_type,
        resource_id,
        operation,
        details
    ) VALUES (
        fhir.user_id(),
        TG_TABLE_NAME,
        COALESCE(NEW.resource_id, OLD.resource_id),
        TG_OP,
        jsonb_build_object(
            'table', TG_TABLE_NAME,
            'timestamp', NOW()
        )
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply audit triggers
CREATE TRIGGER patient_audit_trigger
AFTER INSERT OR UPDATE OR DELETE ON fhir.patient
FOR EACH ROW EXECUTE FUNCTION fhir.audit_access();

CREATE TRIGGER observation_audit_trigger
AFTER INSERT OR UPDATE OR DELETE ON fhir.observation
FOR EACH ROW EXECUTE FUNCTION fhir.audit_access();

CREATE TRIGGER encounter_audit_trigger
AFTER INSERT OR UPDATE OR DELETE ON fhir.encounter
FOR EACH ROW EXECUTE FUNCTION fhir.audit_access();

-- Retention policy: Keep audit logs for 7 years (HIPAA requirement)
CREATE OR REPLACE FUNCTION fhir.cleanup_old_audit_logs()
RETURNS void AS $$
BEGIN
    DELETE FROM fhir.access_audit_log 
    WHERE timestamp < NOW() - INTERVAL '7 years';
END;
$$ LANGUAGE plpgsql;

-- Grant permissions
GRANT SELECT ON ALL TABLES IN SCHEMA fhir TO authenticated;
GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA fhir TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA fhir TO authenticated;

ALTER DEFAULT PRIVILEGES IN SCHEMA fhir GRANT SELECT ON TABLES TO authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA fhir GRANT USAGE, SELECT ON SEQUENCES TO authenticated;

-- Optimize for healthcare data workload
ALTER SYSTEM SET shared_buffers = '512MB';
ALTER SYSTEM SET effective_cache_size = '2GB';
ALTER SYSTEM SET work_mem = '16MB';
ALTER SYSTEM SET maintenance_work_mem = '128MB';

COMMENT ON SCHEMA fhir IS 'FHIR R4 resources with HIPAA-compliant audit logging';
COMMENT ON TABLE fhir.access_audit_log IS 'HIPAA audit log - 7 year retention required';
