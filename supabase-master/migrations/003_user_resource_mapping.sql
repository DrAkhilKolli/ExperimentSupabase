-- =====================================================================
-- CliniVault User-to-Resource Mapping Tables
-- Migration: 003_user_resource_mapping.sql
-- =====================================================================
--
-- This migration creates mapping tables that link Keycloak user identities
-- (JWT subject claims) to FHIR resource IDs (Patient, Practitioner).
--
-- Why mapping tables?
--   - Keycloak user IDs (sub claim) are typically UUIDs or strings
--   - FHIR resource IDs are also UUIDs but generated independently
--   - Mapping tables bridge these identity spaces for RLS policies
--   - Allows flexible user provisioning workflows
--
-- Tables:
--   1. user_patient_map: Links Keycloak users to Patient resources
--   2. user_practitioner_map: Links Keycloak users to Practitioner resources
--   3. user_tenant_access: Tracks which tenants a user can access
--
-- =====================================================================

-- =====================================================================
-- SECTION 1: User-to-Patient Mapping
-- =====================================================================

CREATE TABLE IF NOT EXISTS fhir.user_patient_map (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_sub text NOT NULL,  -- Keycloak JWT subject claim
  patient_id uuid NOT NULL REFERENCES fhir.patient(id) ON DELETE CASCADE,
  tenant_id text NOT NULL,
  
  -- Metadata
  is_primary boolean DEFAULT true,  -- Primary patient identity for user
  active boolean DEFAULT true,
  verified boolean DEFAULT false,   -- Email/identity verified
  
  -- Access control
  access_granted_by text,  -- Admin who granted access
  access_granted_at timestamptz DEFAULT now(),
  access_expires_at timestamptz,  -- Optional expiration for temporary access
  
  -- Audit
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  
  -- Constraints
  CONSTRAINT user_patient_map_tenant_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT user_patient_map_user_sub_check CHECK (user_sub ~ '^[a-zA-Z0-9_-]{1,255}$')
);

-- Indexes for performance
CREATE UNIQUE INDEX idx_user_patient_map_primary 
  ON fhir.user_patient_map(user_sub, patient_id, tenant_id) 
  WHERE active = true;

CREATE INDEX idx_user_patient_map_user_sub 
  ON fhir.user_patient_map(user_sub) 
  WHERE active = true;

CREATE INDEX idx_user_patient_map_patient_id 
  ON fhir.user_patient_map(patient_id, tenant_id);

CREATE INDEX idx_user_patient_map_tenant 
  ON fhir.user_patient_map(tenant_id);

-- Only one primary patient per user per tenant
CREATE UNIQUE INDEX idx_user_patient_map_one_primary 
  ON fhir.user_patient_map(user_sub, tenant_id) 
  WHERE is_primary = true AND active = true;

COMMENT ON TABLE fhir.user_patient_map IS 
  'Maps Keycloak user identities (sub) to FHIR Patient resource IDs for RLS';
COMMENT ON COLUMN fhir.user_patient_map.user_sub IS 
  'Keycloak JWT subject claim (e.g., 123e4567-e89b-12d3-a456-426614174000)';
COMMENT ON COLUMN fhir.user_patient_map.is_primary IS 
  'Primary patient identity - used when user has multiple patient records';

-- =====================================================================
-- SECTION 2: User-to-Practitioner Mapping
-- =====================================================================

CREATE TABLE IF NOT EXISTS fhir.user_practitioner_map (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_sub text NOT NULL,  -- Keycloak JWT subject claim
  practitioner_id uuid NOT NULL REFERENCES fhir.practitioner(id) ON DELETE CASCADE,
  tenant_id text NOT NULL,
  
  -- Metadata
  is_primary boolean DEFAULT true,
  active boolean DEFAULT true,
  verified boolean DEFAULT false,
  
  -- Professional credentials
  license_number text,
  license_state text,
  license_verified_at timestamptz,
  npi_number text,  -- National Provider Identifier (US)
  
  -- Access control
  access_granted_by text,
  access_granted_at timestamptz DEFAULT now(),
  access_expires_at timestamptz,
  
  -- Audit
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  
  CONSTRAINT user_practitioner_map_tenant_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT user_practitioner_map_user_sub_check CHECK (user_sub ~ '^[a-zA-Z0-9_-]{1,255}$')
);

-- Indexes
CREATE UNIQUE INDEX idx_user_practitioner_map_primary 
  ON fhir.user_practitioner_map(user_sub, practitioner_id, tenant_id) 
  WHERE active = true;

CREATE INDEX idx_user_practitioner_map_user_sub 
  ON fhir.user_practitioner_map(user_sub) 
  WHERE active = true;

CREATE INDEX idx_user_practitioner_map_practitioner_id 
  ON fhir.user_practitioner_map(practitioner_id, tenant_id);

CREATE INDEX idx_user_practitioner_map_tenant 
  ON fhir.user_practitioner_map(tenant_id);

CREATE INDEX idx_user_practitioner_map_npi 
  ON fhir.user_practitioner_map(npi_number) 
  WHERE npi_number IS NOT NULL;

-- Only one primary practitioner per user per tenant
CREATE UNIQUE INDEX idx_user_practitioner_map_one_primary 
  ON fhir.user_practitioner_map(user_sub, tenant_id) 
  WHERE is_primary = true AND active = true;

COMMENT ON TABLE fhir.user_practitioner_map IS 
  'Maps Keycloak user identities to FHIR Practitioner resource IDs for RLS';
COMMENT ON COLUMN fhir.user_practitioner_map.npi_number IS 
  'National Provider Identifier for US healthcare providers';

-- =====================================================================
-- SECTION 3: User-Tenant Access Control
-- =====================================================================

CREATE TABLE IF NOT EXISTS fhir.user_tenant_access (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_sub text NOT NULL,
  tenant_id text NOT NULL,
  
  -- Access metadata
  role text NOT NULL,  -- Keycloak role: patient, practitioner, provider, admin
  active boolean DEFAULT true,
  
  -- Access control
  granted_by text,
  granted_at timestamptz DEFAULT now(),
  expires_at timestamptz,
  revoked_at timestamptz,
  revoked_by text,
  revocation_reason text,
  
  -- Audit
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  
  CONSTRAINT user_tenant_access_tenant_check CHECK (tenant_id ~ '^[a-zA-Z0-9_-]{1,64}$'),
  CONSTRAINT user_tenant_access_role_check CHECK (role IN ('patient', 'practitioner', 'provider', 'admin', 'pharmacist', 'lab_technician', 'nurse'))
);

CREATE UNIQUE INDEX idx_user_tenant_access_unique 
  ON fhir.user_tenant_access(user_sub, tenant_id, role) 
  WHERE active = true;

CREATE INDEX idx_user_tenant_access_user_sub 
  ON fhir.user_tenant_access(user_sub) 
  WHERE active = true;

CREATE INDEX idx_user_tenant_access_tenant 
  ON fhir.user_tenant_access(tenant_id) 
  WHERE active = true;

COMMENT ON TABLE fhir.user_tenant_access IS 
  'Tracks which tenants users can access and with what roles';

-- =====================================================================
-- SECTION 4: Helper Functions for User Mapping
-- =====================================================================

-- Function: Get patient ID for current user
CREATE OR REPLACE FUNCTION fhir.current_user_patient_id()
RETURNS uuid
LANGUAGE sql
STABLE
SECURITY DEFINER
AS $$
  SELECT patient_id 
  FROM fhir.user_patient_map
  WHERE user_sub = fhir.current_kc_sub()
    AND tenant_id = fhir.current_tenant()
    AND active = true
    AND is_primary = true
    AND (access_expires_at IS NULL OR access_expires_at > now())
  LIMIT 1;
$$;

COMMENT ON FUNCTION fhir.current_user_patient_id() IS 
  'Returns the primary patient ID for the current authenticated user';

-- Function: Get practitioner ID for current user
CREATE OR REPLACE FUNCTION fhir.current_user_practitioner_id()
RETURNS uuid
LANGUAGE sql
STABLE
SECURITY DEFINER
AS $$
  SELECT practitioner_id 
  FROM fhir.user_practitioner_map
  WHERE user_sub = fhir.current_kc_sub()
    AND tenant_id = fhir.current_tenant()
    AND active = true
    AND is_primary = true
    AND (access_expires_at IS NULL OR access_expires_at > now())
  LIMIT 1;
$$;

COMMENT ON FUNCTION fhir.current_user_practitioner_id() IS 
  'Returns the primary practitioner ID for the current authenticated user';

-- Function: Check if user has access to tenant
CREATE OR REPLACE FUNCTION fhir.user_has_tenant_access(check_user_sub text, check_tenant_id text)
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
AS $$
  SELECT EXISTS (
    SELECT 1 
    FROM fhir.user_tenant_access
    WHERE user_sub = check_user_sub
      AND tenant_id = check_tenant_id
      AND active = true
      AND (expires_at IS NULL OR expires_at > now())
      AND revoked_at IS NULL
  );
$$;

COMMENT ON FUNCTION fhir.user_has_tenant_access(text, text) IS 
  'Check if a user has active access to a specific tenant';

-- =====================================================================
-- SECTION 5: RLS Policies for Mapping Tables
-- =====================================================================

ALTER TABLE fhir.user_patient_map ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.user_practitioner_map ENABLE ROW LEVEL SECURITY;
ALTER TABLE fhir.user_tenant_access ENABLE ROW LEVEL SECURITY;

-- Admin full access to mapping tables
CREATE POLICY admin_full_access_user_patient_map
  ON fhir.user_patient_map
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

CREATE POLICY admin_full_access_user_practitioner_map
  ON fhir.user_practitioner_map
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

CREATE POLICY admin_full_access_user_tenant_access
  ON fhir.user_tenant_access
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

-- System bypass for mapping tables
CREATE POLICY system_bypass_user_patient_map
  ON fhir.user_patient_map
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

CREATE POLICY system_bypass_user_practitioner_map
  ON fhir.user_practitioner_map
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

-- Users can read their own mappings
CREATE POLICY user_read_own_patient_map
  ON fhir.user_patient_map
  FOR SELECT
  USING (user_sub = fhir.current_kc_sub());

CREATE POLICY user_read_own_practitioner_map
  ON fhir.user_practitioner_map
  FOR SELECT
  USING (user_sub = fhir.current_kc_sub());

CREATE POLICY user_read_own_tenant_access
  ON fhir.user_tenant_access
  FOR SELECT
  USING (user_sub = fhir.current_kc_sub());

-- Providers can read mappings in their tenant
CREATE POLICY provider_read_user_patient_map
  ON fhir.user_patient_map
  FOR SELECT
  USING (
    fhir.has_role('provider')
    AND tenant_id = fhir.current_tenant()
  );

CREATE POLICY provider_read_user_practitioner_map
  ON fhir.user_practitioner_map
  FOR SELECT
  USING (
    fhir.has_role('provider')
    AND tenant_id = fhir.current_tenant()
  );

-- Grant permissions
GRANT SELECT, INSERT, UPDATE, DELETE ON fhir.user_patient_map TO fhir_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON fhir.user_practitioner_map TO fhir_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON fhir.user_tenant_access TO fhir_user;
GRANT EXECUTE ON FUNCTION fhir.current_user_patient_id() TO fhir_user;
GRANT EXECUTE ON FUNCTION fhir.current_user_practitioner_id() TO fhir_user;
GRANT EXECUTE ON FUNCTION fhir.user_has_tenant_access(text, text) TO fhir_user;

-- =====================================================================
-- SECTION 6: Sample Seed Data for Testing
-- =====================================================================

-- Sample tenant: acme-health
-- Sample users with Keycloak UUIDs (replace with actual Keycloak user IDs)

-- Insert sample patient mapping
-- User: john.doe@acme.com (Keycloak sub: 11111111-1111-1111-1111-111111111111)
-- Patient: Will be created in next section
INSERT INTO fhir.user_patient_map (user_sub, patient_id, tenant_id, is_primary, active, verified)
VALUES 
  -- Placeholder - patient_id will be inserted after patient creation
  ('11111111-1111-1111-1111-111111111111', '22222222-2222-2222-2222-222222222222'::uuid, 'acme-health', true, true, true)
ON CONFLICT DO NOTHING;

-- Insert sample practitioner mapping
-- User: dr.smith@acme.com (Keycloak sub: 33333333-3333-3333-3333-333333333333)
-- Practitioner: Will be created in next section
INSERT INTO fhir.user_practitioner_map (user_sub, practitioner_id, tenant_id, is_primary, active, verified, npi_number)
VALUES 
  ('33333333-3333-3333-3333-333333333333', '44444444-4444-4444-4444-444444444444'::uuid, 'acme-health', true, true, true, '1234567890')
ON CONFLICT DO NOTHING;

-- Insert sample tenant access
INSERT INTO fhir.user_tenant_access (user_sub, tenant_id, role, active, granted_by)
VALUES 
  ('11111111-1111-1111-1111-111111111111', 'acme-health', 'patient', true, 'system'),
  ('33333333-3333-3333-3333-333333333333', 'acme-health', 'practitioner', true, 'system'),
  ('55555555-5555-5555-5555-555555555555', 'acme-health', 'provider', true, 'system')
ON CONFLICT DO NOTHING;

-- Sample Patient resource (referenced by user_patient_map)
INSERT INTO fhir.patient (id, tenant_id, resource, patient_identifier, family_name, given_name, birth_date, gender, active)
VALUES (
  '22222222-2222-2222-2222-222222222222'::uuid,
  'acme-health',
  '{
    "resourceType": "Patient",
    "id": "22222222-2222-2222-2222-222222222222",
    "identifier": [{"system": "urn:oid:2.16.840.1.113883.4.1", "value": "123-45-6789"}],
    "name": [{"family": "Doe", "given": ["John"]}],
    "gender": "male",
    "birthDate": "1980-05-15",
    "active": true
  }'::jsonb,
  '123-45-6789',
  'Doe',
  'John',
  '1980-05-15',
  'male',
  true
)
ON CONFLICT (id) DO NOTHING;

-- Sample Practitioner resource
INSERT INTO fhir.practitioner (id, tenant_id, resource, practitioner_identifier, family_name, given_name, active)
VALUES (
  '44444444-4444-4444-4444-444444444444'::uuid,
  'acme-health',
  '{
    "resourceType": "Practitioner",
    "id": "44444444-4444-4444-4444-444444444444",
    "identifier": [{"system": "http://hl7.org/fhir/sid/us-npi", "value": "1234567890"}],
    "name": [{"family": "Smith", "given": ["Jane"], "prefix": ["Dr."]}],
    "active": true
  }'::jsonb,
  '1234567890',
  'Smith',
  'Jane',
  true
)
ON CONFLICT (id) DO NOTHING;

-- Sample CareTeam linking Dr. Smith to John Doe
INSERT INTO fhir.careteam (id, tenant_id, resource, practitioner_id, patient_id, role, status)
VALUES (
  gen_random_uuid(),
  'acme-health',
  '{
    "resourceType": "CareTeam",
    "status": "active",
    "participant": []
  }'::jsonb,
  '44444444-4444-4444-4444-444444444444'::uuid,
  '22222222-2222-2222-2222-222222222222'::uuid,
  'primary',
  'active'
)
ON CONFLICT DO NOTHING;

-- Sample Observation for John Doe
INSERT INTO fhir.observation (id, tenant_id, resource, subject_patient_id, code, category, status, effective_datetime, value_quantity_value, value_quantity_unit)
VALUES (
  gen_random_uuid(),
  'acme-health',
  '{
    "resourceType": "Observation",
    "status": "final",
    "category": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/observation-category", "code": "vital-signs"}]}],
    "code": {"coding": [{"system": "http://loinc.org", "code": "8867-4", "display": "Heart rate"}]},
    "valueQuantity": {"value": 72, "unit": "beats/minute", "system": "http://unitsofmeasure.org", "code": "/min"}
  }'::jsonb,
  '22222222-2222-2222-2222-222222222222'::uuid,
  '8867-4',
  'vital-signs',
  'final',
  now() - interval '1 day',
  72,
  'beats/minute'
)
ON CONFLICT DO NOTHING;

-- =====================================================================
-- SECTION 7: Update Triggers
-- =====================================================================

CREATE TRIGGER trg_user_patient_map_updated_at
  BEFORE UPDATE ON fhir.user_patient_map
  FOR EACH ROW
  EXECUTE FUNCTION fhir.update_updated_at();

CREATE TRIGGER trg_user_practitioner_map_updated_at
  BEFORE UPDATE ON fhir.user_practitioner_map
  FOR EACH ROW
  EXECUTE FUNCTION fhir.update_updated_at();

CREATE TRIGGER trg_user_tenant_access_updated_at
  BEFORE UPDATE ON fhir.user_tenant_access
  FOR EACH ROW
  EXECUTE FUNCTION fhir.update_updated_at();

-- =====================================================================
-- SECTION 8: Analytics Views
-- =====================================================================

-- View: User access summary
CREATE OR REPLACE VIEW fhir.user_access_summary AS
SELECT 
  uta.user_sub,
  uta.tenant_id,
  uta.role,
  upm_patient.patient_id,
  upm_pract.practitioner_id,
  uta.active,
  uta.granted_at,
  uta.expires_at
FROM fhir.user_tenant_access uta
LEFT JOIN fhir.user_patient_map upm_patient 
  ON uta.user_sub = upm_patient.user_sub 
  AND uta.tenant_id = upm_patient.tenant_id
  AND upm_patient.is_primary = true
LEFT JOIN fhir.user_practitioner_map upm_pract 
  ON uta.user_sub = upm_pract.user_sub 
  AND uta.tenant_id = upm_pract.tenant_id
  AND upm_pract.is_primary = true
WHERE uta.active = true;

GRANT SELECT ON fhir.user_access_summary TO fhir_user;

COMMENT ON VIEW fhir.user_access_summary IS 
  'Comprehensive view of user access across tenants with resource mappings';

-- =====================================================================
-- Migration Complete
-- =====================================================================
COMMENT ON SCHEMA fhir IS 'CliniVault Multi-Tenant FHIR Schema v1.0 - Migration 003 user mapping completed';

-- Analyze new tables
ANALYZE fhir.user_patient_map;
ANALYZE fhir.user_practitioner_map;
ANALYZE fhir.user_tenant_access;
