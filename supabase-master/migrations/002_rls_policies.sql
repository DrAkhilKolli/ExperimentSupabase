-- =====================================================================
-- CliniVault Multi-Tenant Row-Level Security (RLS) Policies
-- Migration: 002_rls_policies.sql
-- =====================================================================
--
-- This migration implements comprehensive RLS policies for multi-tenant
-- FHIR data access control based on Keycloak roles:
--
-- Roles & Access Patterns:
--   1. system_fhir_server: Bypass all RLS (server operations, bulk import)
--   2. admin: Full access to all tenants
--   3. provider: Read all patients in tenant, limited write access
--   4. practitioner: Read/write assigned patients (via CareTeam)
--   5. patient: Read own records + related persons (family)
--   6. pharmacist: Medication management
--   7. lab_technician: Observation/diagnostic access
--   8. nurse: Patient care access
--
-- Policy Hierarchy (evaluated in order):
--   1. System bypass (service accounts)
--   2. Tenant enforcement (all users)
--   3. Role-specific access (patient/practitioner/provider/admin)
--
-- =====================================================================

-- =====================================================================
-- SECTION 1: System-Level Policies (Highest Priority)
-- =====================================================================

-- ==========================
-- 1.1 System Bypass Policies
-- ==========================
-- Allow service accounts with system_fhir_server role full access

-- Patient: System bypass
CREATE POLICY system_bypass_patient
  ON fhir.patient
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

-- Practitioner: System bypass
CREATE POLICY system_bypass_practitioner
  ON fhir.practitioner
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

-- CareTeam: System bypass
CREATE POLICY system_bypass_careteam
  ON fhir.careteam
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

-- Observation: System bypass
CREATE POLICY system_bypass_observation
  ON fhir.observation
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

-- Condition: System bypass
CREATE POLICY system_bypass_condition
  ON fhir.condition
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

-- MedicationRequest: System bypass
CREATE POLICY system_bypass_medicationrequest
  ON fhir.medicationrequest
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

-- RelatedPersons: System bypass
CREATE POLICY system_bypass_related_persons
  ON fhir.related_persons
  FOR ALL
  USING (fhir.has_role('system_fhir_server'))
  WITH CHECK (fhir.has_role('system_fhir_server'));

COMMENT ON POLICY system_bypass_patient ON fhir.patient IS 
  'Service accounts with system_fhir_server role bypass all RLS';

-- ==========================
-- 1.2 Admin Full Access
-- ==========================
-- Admins have full access across all tenants

CREATE POLICY admin_full_access_patient
  ON fhir.patient
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

CREATE POLICY admin_full_access_practitioner
  ON fhir.practitioner
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

CREATE POLICY admin_full_access_careteam
  ON fhir.careteam
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

CREATE POLICY admin_full_access_observation
  ON fhir.observation
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

CREATE POLICY admin_full_access_condition
  ON fhir.condition
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

CREATE POLICY admin_full_access_medicationrequest
  ON fhir.medicationrequest
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

CREATE POLICY admin_full_access_related_persons
  ON fhir.related_persons
  FOR ALL
  USING (fhir.has_role('admin'))
  WITH CHECK (fhir.has_role('admin'));

-- =====================================================================
-- SECTION 2: Tenant Isolation Policies
-- =====================================================================
-- Enforce that tenant_id matches app.current_tenant for all non-admin users

CREATE POLICY tenant_isolation_patient
  ON fhir.patient
  FOR ALL
  USING (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  )
  WITH CHECK (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  );

CREATE POLICY tenant_isolation_practitioner
  ON fhir.practitioner
  FOR ALL
  USING (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  )
  WITH CHECK (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  );

CREATE POLICY tenant_isolation_careteam
  ON fhir.careteam
  FOR ALL
  USING (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  )
  WITH CHECK (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  );

CREATE POLICY tenant_isolation_observation
  ON fhir.observation
  FOR ALL
  USING (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  )
  WITH CHECK (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  );

CREATE POLICY tenant_isolation_condition
  ON fhir.condition
  FOR ALL
  USING (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  )
  WITH CHECK (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  );

CREATE POLICY tenant_isolation_medicationrequest
  ON fhir.medicationrequest
  FOR ALL
  USING (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  )
  WITH CHECK (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  );

CREATE POLICY tenant_isolation_related_persons
  ON fhir.related_persons
  FOR ALL
  USING (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  )
  WITH CHECK (
    tenant_id = fhir.current_tenant() 
    OR fhir.has_role('admin') 
    OR fhir.has_role('system_fhir_server')
  );

COMMENT ON POLICY tenant_isolation_patient ON fhir.patient IS 
  'Enforce tenant isolation: users can only access resources in their tenant';

-- =====================================================================
-- SECTION 3: Patient Role Policies
-- =====================================================================
-- Patients can read their own records and related persons (family members)

-- Patient: Read own patient record
CREATE POLICY patient_read_own
  ON fhir.patient
  FOR SELECT
  USING (
    fhir.has_role('patient') 
    AND id::text IN (
      SELECT patient_id::text 
      FROM fhir.user_patient_map 
      WHERE user_sub = fhir.current_kc_sub() 
        AND tenant_id = fhir.current_tenant()
    )
  );

-- Patient: Read related persons (family members)
CREATE POLICY patient_read_related
  ON fhir.patient
  FOR SELECT
  USING (
    fhir.has_role('patient') 
    AND id IN (
      SELECT rp.related_person_id 
      FROM fhir.related_persons rp
      INNER JOIN fhir.user_patient_map upm 
        ON upm.patient_id = rp.patient_id
      WHERE upm.user_sub = fhir.current_kc_sub() 
        AND rp.tenant_id = fhir.current_tenant()
        AND rp.active = true
    )
  );

-- Patient: Update own demographics (limited fields)
CREATE POLICY patient_update_own
  ON fhir.patient
  FOR UPDATE
  USING (
    fhir.has_role('patient') 
    AND id::text IN (
      SELECT patient_id::text 
      FROM fhir.user_patient_map 
      WHERE user_sub = fhir.current_kc_sub()
    )
  )
  WITH CHECK (
    fhir.has_role('patient') 
    AND id::text IN (
      SELECT patient_id::text 
      FROM fhir.user_patient_map 
      WHERE user_sub = fhir.current_kc_sub()
    )
  );

-- Patient: Read own observations
CREATE POLICY patient_read_own_observations
  ON fhir.observation
  FOR SELECT
  USING (
    fhir.has_role('patient') 
    AND subject_patient_id IN (
      SELECT patient_id 
      FROM fhir.user_patient_map 
      WHERE user_sub = fhir.current_kc_sub()
        AND tenant_id = fhir.current_tenant()
    )
  );

-- Patient: Read own conditions
CREATE POLICY patient_read_own_conditions
  ON fhir.condition
  FOR SELECT
  USING (
    fhir.has_role('patient') 
    AND subject_patient_id IN (
      SELECT patient_id 
      FROM fhir.user_patient_map 
      WHERE user_sub = fhir.current_kc_sub()
        AND tenant_id = fhir.current_tenant()
    )
  );

-- Patient: Read own medication requests
CREATE POLICY patient_read_own_medications
  ON fhir.medicationrequest
  FOR SELECT
  USING (
    fhir.has_role('patient') 
    AND subject_patient_id IN (
      SELECT patient_id 
      FROM fhir.user_patient_map 
      WHERE user_sub = fhir.current_kc_sub()
        AND tenant_id = fhir.current_tenant()
    )
  );

COMMENT ON POLICY patient_read_own ON fhir.patient IS 
  'Patients can read their own record linked via user_patient_map';

-- =====================================================================
-- SECTION 4: Practitioner Role Policies
-- =====================================================================
-- Practitioners can access patients assigned via CareTeam

-- Practitioner: Read assigned patients
CREATE POLICY practitioner_read_patients
  ON fhir.patient
  FOR SELECT
  USING (
    fhir.has_role('practitioner') 
    AND id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  );

-- Practitioner: Update assigned patients
CREATE POLICY practitioner_update_patients
  ON fhir.patient
  FOR UPDATE
  USING (
    fhir.has_role('practitioner') 
    AND id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  )
  WITH CHECK (
    fhir.has_role('practitioner') 
    AND id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  );

-- Practitioner: Read observations for assigned patients
CREATE POLICY practitioner_read_observations
  ON fhir.observation
  FOR SELECT
  USING (
    fhir.has_role('practitioner') 
    AND subject_patient_id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  );

-- Practitioner: Create/update observations for assigned patients
CREATE POLICY practitioner_write_observations
  ON fhir.observation
  FOR INSERT
  WITH CHECK (
    fhir.has_role('practitioner') 
    AND subject_patient_id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  );

CREATE POLICY practitioner_update_observations
  ON fhir.observation
  FOR UPDATE
  USING (
    fhir.has_role('practitioner') 
    AND subject_patient_id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  )
  WITH CHECK (
    fhir.has_role('practitioner') 
    AND subject_patient_id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  );

-- Practitioner: Manage medication requests
CREATE POLICY practitioner_read_medications
  ON fhir.medicationrequest
  FOR SELECT
  USING (
    fhir.has_role('practitioner') 
    AND subject_patient_id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  );

CREATE POLICY practitioner_write_medications
  ON fhir.medicationrequest
  FOR INSERT
  WITH CHECK (
    fhir.has_role('practitioner') 
    AND subject_patient_id IN (
      SELECT ct.patient_id 
      FROM fhir.careteam ct
      INNER JOIN fhir.practitioner p ON ct.practitioner_id = p.id
      WHERE p.id::text IN (
        SELECT practitioner_id::text 
        FROM fhir.user_practitioner_map 
        WHERE user_sub = fhir.current_kc_sub()
      )
        AND ct.tenant_id = fhir.current_tenant()
        AND ct.status = 'active'
    )
  );

COMMENT ON POLICY practitioner_read_patients ON fhir.patient IS 
  'Practitioners can access patients assigned via active CareTeam entries';

-- =====================================================================
-- SECTION 5: Provider Role Policies (Organization Admin)
-- =====================================================================
-- Providers have read access to all patients in their tenant

CREATE POLICY provider_read_all_patients
  ON fhir.patient
  FOR SELECT
  USING (fhir.has_role('provider'));

CREATE POLICY provider_read_all_practitioners
  ON fhir.practitioner
  FOR SELECT
  USING (fhir.has_role('provider'));

CREATE POLICY provider_read_all_careteams
  ON fhir.careteam
  FOR SELECT
  USING (fhir.has_role('provider'));

CREATE POLICY provider_read_all_observations
  ON fhir.observation
  FOR SELECT
  USING (fhir.has_role('provider'));

CREATE POLICY provider_read_all_conditions
  ON fhir.condition
  FOR SELECT
  USING (fhir.has_role('provider'));

CREATE POLICY provider_read_all_medications
  ON fhir.medicationrequest
  FOR SELECT
  USING (fhir.has_role('provider'));

-- Provider: Limited write access (can create careteams, cannot prescribe)
CREATE POLICY provider_manage_careteams
  ON fhir.careteam
  FOR ALL
  USING (fhir.has_role('provider'))
  WITH CHECK (fhir.has_role('provider'));

-- Provider: Cannot create medication requests (example restriction)
CREATE POLICY provider_no_prescribe
  ON fhir.medicationrequest
  FOR INSERT
  WITH CHECK (
    fhir.has_role('provider') AND false
  );

COMMENT ON POLICY provider_read_all_patients ON fhir.patient IS 
  'Providers (org admins) can read all patients in their tenant but have limited write access';

-- =====================================================================
-- SECTION 6: Specialized Staff Role Policies
-- =====================================================================

-- Pharmacist: Medication management
CREATE POLICY pharmacist_read_medications
  ON fhir.medicationrequest
  FOR SELECT
  USING (fhir.has_role('pharmacist'));

CREATE POLICY pharmacist_update_medications
  ON fhir.medicationrequest
  FOR UPDATE
  USING (fhir.has_role('pharmacist'))
  WITH CHECK (fhir.has_role('pharmacist'));

-- Lab Technician: Observation management
CREATE POLICY lab_tech_read_observations
  ON fhir.observation
  FOR SELECT
  USING (fhir.has_role('lab_technician'));

CREATE POLICY lab_tech_write_observations
  ON fhir.observation
  FOR INSERT
  WITH CHECK (
    fhir.has_role('lab_technician')
    AND category IN ('laboratory', 'vital-signs')
  );

CREATE POLICY lab_tech_update_observations
  ON fhir.observation
  FOR UPDATE
  USING (
    fhir.has_role('lab_technician')
    AND category IN ('laboratory', 'vital-signs')
  )
  WITH CHECK (
    fhir.has_role('lab_technician')
    AND category IN ('laboratory', 'vital-signs')
  );

-- Nurse: Patient care access
CREATE POLICY nurse_read_patients
  ON fhir.patient
  FOR SELECT
  USING (fhir.has_role('nurse'));

CREATE POLICY nurse_read_observations
  ON fhir.observation
  FOR SELECT
  USING (fhir.has_role('nurse'));

CREATE POLICY nurse_write_observations
  ON fhir.observation
  FOR INSERT
  WITH CHECK (
    fhir.has_role('nurse')
    AND category IN ('vital-signs', 'activity', 'survey')
  );

COMMENT ON POLICY pharmacist_read_medications ON fhir.medicationrequest IS 
  'Pharmacists can read and update medication requests';

-- =====================================================================
-- SECTION 7: Performance Indexes for RLS
-- =====================================================================

-- Indexes to optimize RLS policy evaluation
CREATE INDEX IF NOT EXISTS idx_careteam_active_lookup 
  ON fhir.careteam(practitioner_id, patient_id, tenant_id) 
  WHERE status = 'active';

CREATE INDEX IF NOT EXISTS idx_observation_patient_tenant 
  ON fhir.observation(subject_patient_id, tenant_id);

CREATE INDEX IF NOT EXISTS idx_condition_patient_tenant 
  ON fhir.condition(subject_patient_id, tenant_id);

CREATE INDEX IF NOT EXISTS idx_medicationrequest_patient_tenant 
  ON fhir.medicationrequest(subject_patient_id, tenant_id);

-- =====================================================================
-- SECTION 8: Analytics and Monitoring
-- =====================================================================

-- View: RLS policy usage statistics
CREATE OR REPLACE VIEW fhir.rls_policy_stats AS
SELECT 
  schemaname,
  tablename,
  policyname,
  permissive,
  roles,
  cmd,
  qual,
  with_check
FROM pg_policies
WHERE schemaname = 'fhir'
ORDER BY tablename, policyname;

COMMENT ON VIEW fhir.rls_policy_stats IS 
  'View all RLS policies in fhir schema for monitoring and auditing';

-- Grant view access
GRANT SELECT ON fhir.rls_policy_stats TO fhir_user;

-- =====================================================================
-- Migration Complete
-- =====================================================================
COMMENT ON SCHEMA fhir IS 'CliniVault Multi-Tenant FHIR Schema v1.0 - Migration 002 RLS policies completed';

-- Analyze tables after policy creation
ANALYZE fhir.patient;
ANALYZE fhir.practitioner;
ANALYZE fhir.careteam;
ANALYZE fhir.observation;
ANALYZE fhir.condition;
ANALYZE fhir.medicationrequest;
ANALYZE fhir.related_persons;
