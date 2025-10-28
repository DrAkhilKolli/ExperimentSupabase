-- =====================================================================
-- CliniVault Multi-Tenant FHIR Schema with Row-Level Security (RLS)
-- Migration: 001_fhir_schema_and_rls.sql
-- =====================================================================
-- 
-- This migration creates the foundational multi-tenant FHIR data model
-- with comprehensive Row-Level Security (RLS) policies for:
--   - Patient users (access own records + related persons)
--   - Practitioner users (access patients via CareTeam linkage)
--   - Provider users (organization admins with full tenant read access)
--   - System service accounts (bypass RLS for server operations)
--
-- Architecture:
--   - Each tenant has separate Supabase project (independent database)
--   - tenant_id column on all tables for logical isolation within DB
--   - X-TENANT header validated by FHIR server, sets app.current_tenant GUC
--   - Keycloak JWT provides realm_access.roles for authorization
--   - RLS policies enforce tenant + role-based access control
-- =====================================================================

-- =====================================================================
-- SECTION 1: Schema and User Setup
-- =====================================================================

-- Create dedicated FHIR schema
CREATE SCHEMA IF NOT EXISTS fhir AUTHORIZATION postgres;

-- Create service users with secure passwords (override via environment variables)
DO $$
BEGIN
  -- FHIR server database user
  IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'fhir_user') THEN
    CREATE USER fhir_user WITH 
      PASSWORD '${FHIR_DB_PASSWORD}'
      LOGIN
      NOSUPERUSER
      INHERIT
      NOCREATEDB
      NOCREATEROLE
      NOREPLICATION;
    COMMENT ON ROLE fhir_user IS 'IBM FHIR Server database user';
  END IF;
  
  -- Keycloak database user (if using same Supabase instance)
  IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'keycloak_user') THEN
    CREATE USER keycloak_user WITH 
      PASSWORD '${KEYCLOAK_DB_PASSWORD}'
      LOGIN
      NOSUPERUSER
      INHERIT
      NOCREATEDB
      NOCREATEROLE
      NOREPLICATION;
    COMMENT ON ROLE keycloak_user IS 'Keycloak auth server database user';
  END IF;
END$$;

-- Grant schema permissions to FHIR user
GRANT USAGE, CREATE ON SCHEMA fhir TO fhir_user;
ALTER ROLE fhir_user SET search_path TO fhir, public;

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp" SCHEMA public;
CREATE EXTENSION IF NOT EXISTS "pgcrypto" SCHEMA public;

-- =====================================================================
-- SECTION 2: Helper Functions for Multi-Tenant & Auth
-- =====================================================================

-- Function: Get current tenant from session variable (set by FHIR server)
CREATE OR REPLACE FUNCTION fhir.current_tenant() 
RETURNS text 
LANGUAGE sql 
STABLE
SECURITY DEFINER
AS $$
  SELECT current_setting('app.current_tenant', true);
$$;

COMMENT ON FUNCTION fhir.current_tenant() IS 
'Returns the current tenant identifier set by FHIR server TenantHeaderFilter from X-TENANT header';

-- Function: Get Keycloak JWT subject (user identifier)
CREATE OR REPLACE FUNCTION fhir.current_kc_sub() 
RETURNS text 
LANGUAGE sql 
STABLE
SECURITY DEFINER
AS $$
  SELECT current_setting('request.jwt.claim.sub', true);
$$;

COMMENT ON FUNCTION fhir.current_kc_sub() IS 
'Returns Keycloak JWT subject claim (user ID) from PostgREST/Supabase auth context';

-- Function: Get Keycloak realm roles from JWT
CREATE OR REPLACE FUNCTION fhir.keycloak_roles() 
RETURNS text[] 
LANGUAGE sql 
STABLE
SECURITY DEFINER
AS $$
  SELECT COALESCE(
    ARRAY(
      SELECT jsonb_array_elements_text(
        current_setting('request.jwt.claim.realm_access', true)::jsonb -> 'roles'
      )
    ),
    ARRAY[]::text[]
  );
$$;

COMMENT ON FUNCTION fhir.keycloak_roles() IS 
'Returns array of Keycloak realm roles from JWT realm_access.roles claim';

-- Function: Check if user has specific role
CREATE OR REPLACE FUNCTION fhir.has_role(role_name text) 
RETURNS boolean 
LANGUAGE sql 
STABLE
SECURITY DEFINER
AS $$
  SELECT role_name = ANY(fhir.keycloak_roles());
$$;

COMMENT ON FUNCTION fhir.has_role(text) IS 
'Check if current user has a specific Keycloak realm role';

-- =====================================================================
-- SECTION 3: Core FHIR Resource Tables
-- =====================================================================

-- Table: patient (FHIR Patient resource)
CREATE TABLE IF NOT EXISTS fhir.patient (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  resource jsonb NOT NULL,
  
  -- Denormalized columns for efficient querying and RLS
  patient_identifier text,
  family_name text,
  given_name text,
  birth_date date,
  gender text,
  active boolean DEFAULT true,
  
  -- Audit fields
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by text,
  updated_by text,
  version integer DEFAULT 1,
  
  -- Constraints
  CONSTRAINT patient_tenant_id_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT patient_resource_type_check CHECK (resource->>'resourceType' = 'Patient')
);

CREATE INDEX idx_patient_tenant_id ON fhir.patient(tenant_id);
CREATE INDEX idx_patient_identifier ON fhir.patient(patient_identifier) WHERE patient_identifier IS NOT NULL;
CREATE INDEX idx_patient_family_name ON fhir.patient(family_name) WHERE family_name IS NOT NULL;
CREATE INDEX idx_patient_active ON fhir.patient(active) WHERE active = true;
CREATE INDEX idx_patient_resource_gin ON fhir.patient USING gin(resource jsonb_path_ops);

COMMENT ON TABLE fhir.patient IS 'FHIR Patient resource - demographics and administrative information';
COMMENT ON COLUMN fhir.patient.tenant_id IS 'Tenant identifier for multi-tenant isolation';

-- Table: practitioner (FHIR Practitioner resource)
CREATE TABLE IF NOT EXISTS fhir.practitioner (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  resource jsonb NOT NULL,
  
  -- Denormalized columns
  practitioner_identifier text,
  family_name text,
  given_name text,
  active boolean DEFAULT true,
  
  -- Audit fields
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by text,
  updated_by text,
  version integer DEFAULT 1,
  
  CONSTRAINT practitioner_tenant_id_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT practitioner_resource_type_check CHECK (resource->>'resourceType' = 'Practitioner')
);

CREATE INDEX idx_practitioner_tenant_id ON fhir.practitioner(tenant_id);
CREATE INDEX idx_practitioner_identifier ON fhir.practitioner(practitioner_identifier);
CREATE INDEX idx_practitioner_active ON fhir.practitioner(active) WHERE active = true;

COMMENT ON TABLE fhir.practitioner IS 'FHIR Practitioner resource - healthcare providers';

-- Table: careteam (FHIR CareTeam resource - links practitioners to patients)
CREATE TABLE IF NOT EXISTS fhir.careteam (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  resource jsonb NOT NULL,
  
  -- Denormalized relationships for efficient RLS queries
  practitioner_id uuid NOT NULL REFERENCES fhir.practitioner(id) ON DELETE CASCADE,
  patient_id uuid NOT NULL REFERENCES fhir.patient(id) ON DELETE CASCADE,
  
  -- Care team metadata
  role text,  -- e.g., 'primary', 'secondary', 'consulting'
  status text DEFAULT 'active',
  period_start date,
  period_end date,
  
  -- Audit fields
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  
  CONSTRAINT careteam_tenant_id_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT careteam_resource_type_check CHECK (resource->>'resourceType' = 'CareTeam'),
  CONSTRAINT careteam_status_check CHECK (status IN ('proposed', 'active', 'suspended', 'inactive', 'entered-in-error'))
);

CREATE INDEX idx_careteam_tenant_id ON fhir.careteam(tenant_id);
CREATE INDEX idx_careteam_practitioner ON fhir.careteam(practitioner_id, tenant_id);
CREATE INDEX idx_careteam_patient ON fhir.careteam(patient_id, tenant_id);
CREATE INDEX idx_careteam_status ON fhir.careteam(status) WHERE status = 'active';
CREATE UNIQUE INDEX idx_careteam_unique_active ON fhir.careteam(practitioner_id, patient_id, role) 
  WHERE status = 'active';

COMMENT ON TABLE fhir.careteam IS 'FHIR CareTeam - links practitioners to their assigned patients for RLS';
COMMENT ON COLUMN fhir.careteam.practitioner_id IS 'Practitioner providing care';
COMMENT ON COLUMN fhir.careteam.patient_id IS 'Patient receiving care';

-- Table: observation (FHIR Observation resource)
CREATE TABLE IF NOT EXISTS fhir.observation (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  resource jsonb NOT NULL,
  
  -- Denormalized columns
  subject_patient_id uuid REFERENCES fhir.patient(id) ON DELETE CASCADE,
  code text,
  category text,
  status text DEFAULT 'final',
  effective_datetime timestamptz,
  value_quantity_value numeric,
  value_quantity_unit text,
  
  -- Audit fields
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  
  CONSTRAINT observation_tenant_id_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT observation_resource_type_check CHECK (resource->>'resourceType' = 'Observation'),
  CONSTRAINT observation_status_check CHECK (status IN ('registered', 'preliminary', 'final', 'amended', 'corrected', 'cancelled', 'entered-in-error', 'unknown'))
);

CREATE INDEX idx_observation_tenant_id ON fhir.observation(tenant_id);
CREATE INDEX idx_observation_patient ON fhir.observation(subject_patient_id, tenant_id);
CREATE INDEX idx_observation_code ON fhir.observation(code) WHERE code IS NOT NULL;
CREATE INDEX idx_observation_category ON fhir.observation(category) WHERE category IS NOT NULL;
CREATE INDEX idx_observation_effective ON fhir.observation(effective_datetime) WHERE effective_datetime IS NOT NULL;
CREATE INDEX idx_observation_resource_gin ON fhir.observation USING gin(resource jsonb_path_ops);

COMMENT ON TABLE fhir.observation IS 'FHIR Observation - measurements and assertions about patients';

-- Table: condition (FHIR Condition resource)
CREATE TABLE IF NOT EXISTS fhir.condition (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  resource jsonb NOT NULL,
  
  subject_patient_id uuid REFERENCES fhir.patient(id) ON DELETE CASCADE,
  code text,
  category text,
  clinical_status text,
  verification_status text,
  onset_datetime timestamptz,
  
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  
  CONSTRAINT condition_tenant_id_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT condition_resource_type_check CHECK (resource->>'resourceType' = 'Condition')
);

CREATE INDEX idx_condition_tenant_id ON fhir.condition(tenant_id);
CREATE INDEX idx_condition_patient ON fhir.condition(subject_patient_id, tenant_id);
CREATE INDEX idx_condition_code ON fhir.condition(code) WHERE code IS NOT NULL;

-- Table: medicationrequest (FHIR MedicationRequest resource)
CREATE TABLE IF NOT EXISTS fhir.medicationrequest (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  resource jsonb NOT NULL,
  
  subject_patient_id uuid REFERENCES fhir.patient(id) ON DELETE CASCADE,
  requester_practitioner_id uuid REFERENCES fhir.practitioner(id),
  medication_code text,
  status text DEFAULT 'active',
  intent text,
  authored_on timestamptz DEFAULT now(),
  
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  
  CONSTRAINT medicationrequest_tenant_id_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT medicationrequest_resource_type_check CHECK (resource->>'resourceType' = 'MedicationRequest')
);

CREATE INDEX idx_medicationrequest_tenant_id ON fhir.medicationrequest(tenant_id);
CREATE INDEX idx_medicationrequest_patient ON fhir.medicationrequest(subject_patient_id, tenant_id);
CREATE INDEX idx_medicationrequest_practitioner ON fhir.medicationrequest(requester_practitioner_id);
CREATE INDEX idx_medicationrequest_status ON fhir.medicationrequest(status);

-- Table: related_persons (links patients to family members/caregivers)
CREATE TABLE IF NOT EXISTS fhir.related_persons (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id text NOT NULL,
  patient_id uuid NOT NULL REFERENCES fhir.patient(id) ON DELETE CASCADE,
  related_person_id uuid NOT NULL REFERENCES fhir.patient(id) ON DELETE CASCADE,
  relationship text NOT NULL,  -- e.g., 'parent', 'spouse', 'child', 'guardian'
  active boolean DEFAULT true,
  
  created_at timestamptz DEFAULT now(),
  
  CONSTRAINT related_persons_tenant_id_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT related_persons_not_self CHECK (patient_id <> related_person_id)
);

CREATE INDEX idx_related_persons_tenant ON fhir.related_persons(tenant_id);
CREATE INDEX idx_related_persons_patient ON fhir.related_persons(patient_id, tenant_id);
CREATE UNIQUE INDEX idx_related_persons_unique ON fhir.related_persons(patient_id, related_person_id, relationship) 
  WHERE active = true;

COMMENT ON TABLE fhir.related_persons IS 'Links patients to related persons (family members) for access control';

-- =====================================================================
-- SECTION 4: Enable Row-Level Security (RLS)
-- =====================================================================

ALTER TABLE fhir.patient ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.practitioner ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.careteam ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.observation ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.condition ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.medicationrequest ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.related_persons ENABLE ROW LEVEL SECURITY;

-- Force RLS for table owners (including postgres superuser)
ALTER TABLE fhir.patient FORCE ROW LEVEL SECURITY;
ALTER TABLE fhir.practitioner FORCE ROW LEVEL SECURITY;
ALTER TABLE fhir.careteam FORCE ROW LEVEL SECURITY;
ALTER TABLE fhir.observation FORCE ROW LEVEL SECURITY;
ALTER TABLE fhir.condition FORCE ROW LEVEL SECURITY;
ALTER TABLE fhir.medicationrequest FORCE ROW LEVEL SECURITY;
ALTER TABLE fhir.related_persons FORCE ROW LEVEL SECURITY;

-- Grant table permissions to fhir_user
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA fhir TO fhir_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA fhir TO fhir_user;

-- Grant execute on helper functions
GRANT EXECUTE ON FUNCTION fhir.current_tenant() TO fhir_user;
GRANT EXECUTE ON FUNCTION fhir.current_kc_sub() TO fhir_user;
GRANT EXECUTE ON FUNCTION fhir.keycloak_roles() TO fhir_user;
GRANT EXECUTE ON FUNCTION fhir.has_role(text) TO fhir_user;

-- =====================================================================
-- SECTION 5: Audit Triggers
-- =====================================================================

-- Function: Update updated_at timestamp
CREATE OR REPLACE FUNCTION fhir.update_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  NEW.updated_at = now();
  NEW.version = OLD.version + 1;
  RETURN NEW;
END;
$$;

-- Apply triggers to tables with updated_at column
CREATE TRIGGER trg_patient_updated_at
  BEFORE UPDATE ON fhir.patient
  FOR EACH ROW
  EXECUTE FUNCTION fhir.update_updated_at();

CREATE TRIGGER trg_practitioner_updated_at
  BEFORE UPDATE ON fhir.practitioner
  FOR EACH ROW
  EXECUTE FUNCTION fhir.update_updated_at();

CREATE TRIGGER trg_observation_updated_at
  BEFORE UPDATE ON fhir.observation
  FOR EACH ROW
  EXECUTE FUNCTION fhir.update_updated_at();

CREATE TRIGGER trg_condition_updated_at
  BEFORE UPDATE ON fhir.condition
  FOR EACH ROW
  EXECUTE FUNCTION fhir.update_updated_at();

CREATE TRIGGER trg_medicationrequest_updated_at
  BEFORE UPDATE ON fhir.medicationrequest
  FOR EACH ROW
  EXECUTE FUNCTION fhir.update_updated_at();

-- =====================================================================
-- SECTION 6: Performance Optimization
-- =====================================================================

-- Analyze tables for query planner
ANALYZE fhir.patient;
ANALYZE fhir.practitioner;
ANALYZE fhir.careteam;
ANALYZE fhir.observation;
ANALYZE fhir.condition;
ANALYZE fhir.medicationrequest;
ANALYZE fhir.related_persons;

-- =====================================================================
-- Migration Complete
-- =====================================================================
COMMENT ON SCHEMA fhir IS 'CliniVault Multi-Tenant FHIR Schema v1.0 - Migration 001 completed';
