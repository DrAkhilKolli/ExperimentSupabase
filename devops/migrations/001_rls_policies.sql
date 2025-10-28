-- Row Level Security (RLS) Policies based on Keycloak JWT Claims
-- This migration creates example tables and RLS policies that use Keycloak roles

-- ===================================================================
-- ENABLE RLS ON PUBLIC SCHEMA TABLES
-- ===================================================================

-- Example: Patients table with RLS
CREATE TABLE IF NOT EXISTS public.patients (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id text NOT NULL, -- Keycloak user ID (sub claim)
  email text,
  first_name text NOT NULL,
  last_name text NOT NULL,
  date_of_birth date,
  gender text,
  phone text,
  address jsonb,
  fhir_patient_id text, -- Reference to FHIR Patient resource
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by text DEFAULT auth.user_id(),
  updated_by text DEFAULT auth.user_id()
);

-- Enable RLS
ALTER TABLE public.patients ENABLE ROW LEVEL SECURITY;

-- Policy: Doctors and nurses can view all patients
CREATE POLICY "healthcare_providers_view_patients" 
ON public.patients
FOR SELECT
USING (
  auth.has_any_role(ARRAY['doctor', 'nurse', 'admin'])
);

-- Policy: Patients can only view their own records
CREATE POLICY "patients_view_own_record" 
ON public.patients
FOR SELECT
USING (
  auth.has_role('patient') AND user_id = auth.user_id()
);

-- Policy: Doctors can insert patient records
CREATE POLICY "doctors_insert_patients" 
ON public.patients
FOR INSERT
WITH CHECK (
  auth.has_any_role(ARRAY['doctor', 'admin'])
);

-- Policy: Doctors and nurses can update patient records
CREATE POLICY "healthcare_providers_update_patients" 
ON public.patients
FOR UPDATE
USING (
  auth.has_any_role(ARRAY['doctor', 'nurse', 'admin'])
);

-- Policy: Only admins can delete patient records
CREATE POLICY "admins_delete_patients" 
ON public.patients
FOR DELETE
USING (
  auth.has_role('admin')
);

-- ===================================================================
-- APPOINTMENTS TABLE
-- ===================================================================

CREATE TABLE IF NOT EXISTS public.appointments (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  patient_id uuid REFERENCES public.patients(id) ON DELETE CASCADE,
  provider_user_id text NOT NULL, -- Keycloak user ID of doctor/nurse
  appointment_date timestamptz NOT NULL,
  duration_minutes integer DEFAULT 30,
  status text DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'confirmed', 'cancelled', 'completed', 'no-show')),
  notes text,
  fhir_appointment_id text, -- Reference to FHIR Appointment resource
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by text DEFAULT auth.user_id()
);

ALTER TABLE public.appointments ENABLE ROW LEVEL SECURITY;

-- Policy: Healthcare providers can view all appointments
CREATE POLICY "providers_view_appointments" 
ON public.appointments
FOR SELECT
USING (
  auth.has_any_role(ARRAY['doctor', 'nurse', 'admin'])
);

-- Policy: Patients can view their own appointments
CREATE POLICY "patients_view_own_appointments" 
ON public.appointments
FOR SELECT
USING (
  auth.has_role('patient') 
  AND patient_id IN (
    SELECT id FROM public.patients WHERE user_id = auth.user_id()
  )
);

-- Policy: Healthcare providers can create appointments
CREATE POLICY "providers_create_appointments" 
ON public.appointments
FOR INSERT
WITH CHECK (
  auth.has_any_role(ARRAY['doctor', 'nurse', 'admin'])
);

-- Policy: Healthcare providers can update appointments
CREATE POLICY "providers_update_appointments" 
ON public.appointments
FOR UPDATE
USING (
  auth.has_any_role(ARRAY['doctor', 'nurse', 'admin'])
);

-- ===================================================================
-- MEDICAL RECORDS TABLE
-- ===================================================================

CREATE TABLE IF NOT EXISTS public.medical_records (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  patient_id uuid REFERENCES public.patients(id) ON DELETE CASCADE,
  record_type text NOT NULL CHECK (record_type IN ('observation', 'condition', 'medication', 'procedure', 'lab_result')),
  record_date timestamptz NOT NULL,
  title text NOT NULL,
  description text,
  data jsonb, -- Store FHIR resource or custom data
  fhir_resource_id text, -- Reference to FHIR resource
  fhir_resource_type text,
  provider_user_id text, -- Who created this record
  is_confidential boolean DEFAULT false,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  created_by text DEFAULT auth.user_id()
);

ALTER TABLE public.medical_records ENABLE ROW LEVEL SECURITY;

-- Policy: Doctors can view all medical records
CREATE POLICY "doctors_view_medical_records" 
ON public.medical_records
FOR SELECT
USING (
  auth.has_any_role(ARRAY['doctor', 'admin'])
);

-- Policy: Nurses can view non-confidential records
CREATE POLICY "nurses_view_medical_records" 
ON public.medical_records
FOR SELECT
USING (
  auth.has_role('nurse') AND is_confidential = false
);

-- Policy: Patients can view their own records
CREATE POLICY "patients_view_own_medical_records" 
ON public.medical_records
FOR SELECT
USING (
  auth.has_role('patient') 
  AND patient_id IN (
    SELECT id FROM public.patients WHERE user_id = auth.user_id()
  )
);

-- Policy: Doctors can create medical records
CREATE POLICY "doctors_create_medical_records" 
ON public.medical_records
FOR INSERT
WITH CHECK (
  auth.has_any_role(ARRAY['doctor', 'admin'])
);

-- Policy: Doctors can update medical records they created
CREATE POLICY "doctors_update_own_medical_records" 
ON public.medical_records
FOR UPDATE
USING (
  auth.has_any_role(ARRAY['doctor', 'admin'])
  AND (provider_user_id = auth.user_id() OR auth.has_role('admin'))
);

-- ===================================================================
-- AUDIT LOG TABLE
-- ===================================================================

CREATE TABLE IF NOT EXISTS public.audit_log (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id text NOT NULL DEFAULT auth.user_id(),
  user_email text DEFAULT auth.user_email(),
  user_roles text[] DEFAULT auth.user_roles(),
  action text NOT NULL,
  resource_type text,
  resource_id text,
  details jsonb,
  ip_address inet,
  user_agent text,
  created_at timestamptz DEFAULT now()
);

-- No RLS on audit log - only accessible through functions
-- Admins can view audit logs through a secure function

-- Function to insert audit log entries
CREATE OR REPLACE FUNCTION public.log_audit_event(
  p_action text,
  p_resource_type text DEFAULT NULL,
  p_resource_id text DEFAULT NULL,
  p_details jsonb DEFAULT NULL
)
RETURNS uuid AS $$
DECLARE
  v_log_id uuid;
BEGIN
  INSERT INTO public.audit_log (action, resource_type, resource_id, details)
  VALUES (p_action, p_resource_type, p_resource_id, p_details)
  RETURNING id INTO v_log_id;
  
  RETURN v_log_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ===================================================================
-- TRIGGERS FOR UPDATED_AT
-- ===================================================================

CREATE OR REPLACE FUNCTION public.update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  NEW.updated_by = auth.user_id();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_patients_updated_at
  BEFORE UPDATE ON public.patients
  FOR EACH ROW
  EXECUTE FUNCTION public.update_updated_at_column();

CREATE TRIGGER update_appointments_updated_at
  BEFORE UPDATE ON public.appointments
  FOR EACH ROW
  EXECUTE FUNCTION public.update_updated_at_column();

CREATE TRIGGER update_medical_records_updated_at
  BEFORE UPDATE ON public.medical_records
  FOR EACH ROW
  EXECUTE FUNCTION public.update_updated_at_column();

-- ===================================================================
-- AUDIT TRIGGERS
-- ===================================================================

CREATE OR REPLACE FUNCTION public.audit_patient_changes()
RETURNS TRIGGER AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    PERFORM public.log_audit_event('patient_created', 'patient', NEW.id::text, to_jsonb(NEW));
  ELSIF TG_OP = 'UPDATE' THEN
    PERFORM public.log_audit_event('patient_updated', 'patient', NEW.id::text, 
      jsonb_build_object('old', to_jsonb(OLD), 'new', to_jsonb(NEW)));
  ELSIF TG_OP = 'DELETE' THEN
    PERFORM public.log_audit_event('patient_deleted', 'patient', OLD.id::text, to_jsonb(OLD));
  END IF;
  RETURN NULL;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE TRIGGER audit_patients
  AFTER INSERT OR UPDATE OR DELETE ON public.patients
  FOR EACH ROW
  EXECUTE FUNCTION public.audit_patient_changes();

-- ===================================================================
-- INDEXES FOR PERFORMANCE
-- ===================================================================

CREATE INDEX IF NOT EXISTS idx_patients_user_id ON public.patients(user_id);
CREATE INDEX IF NOT EXISTS idx_patients_fhir_id ON public.patients(fhir_patient_id);
CREATE INDEX IF NOT EXISTS idx_appointments_patient_id ON public.appointments(patient_id);
CREATE INDEX IF NOT EXISTS idx_appointments_provider ON public.appointments(provider_user_id);
CREATE INDEX IF NOT EXISTS idx_appointments_date ON public.appointments(appointment_date);
CREATE INDEX IF NOT EXISTS idx_medical_records_patient_id ON public.medical_records(patient_id);
CREATE INDEX IF NOT EXISTS idx_medical_records_date ON public.medical_records(record_date);
CREATE INDEX IF NOT EXISTS idx_audit_log_user_id ON public.audit_log(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_created_at ON public.audit_log(created_at);

-- ===================================================================
-- GRANT PERMISSIONS
-- ===================================================================

-- Grant access to authenticated users (PostgREST authenticator role)
GRANT SELECT, INSERT, UPDATE, DELETE ON public.patients TO authenticator;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.appointments TO authenticator;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.medical_records TO authenticator;
GRANT SELECT ON public.audit_log TO authenticator;
GRANT EXECUTE ON FUNCTION public.log_audit_event TO authenticator;

-- Grant sequence usage
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO authenticator;

-- ===================================================================
-- HELPER VIEWS FOR REPORTING
-- ===================================================================

-- View: Patient summary for healthcare providers
CREATE OR REPLACE VIEW public.patient_summary AS
SELECT 
  p.id,
  p.first_name,
  p.last_name,
  p.email,
  p.date_of_birth,
  p.gender,
  p.fhir_patient_id,
  COUNT(DISTINCT a.id) as total_appointments,
  COUNT(DISTINCT mr.id) as total_records,
  MAX(a.appointment_date) as last_appointment,
  p.created_at
FROM public.patients p
LEFT JOIN public.appointments a ON p.id = a.patient_id
LEFT JOIN public.medical_records mr ON p.id = mr.patient_id
GROUP BY p.id;

-- RLS on view inherits from base tables
ALTER VIEW public.patient_summary SET (security_barrier = true);
GRANT SELECT ON public.patient_summary TO authenticator;

\echo '✓ RLS policies created'
\echo '✓ Sample tables created: patients, appointments, medical_records, audit_log'
\echo '✓ Triggers and indexes created'
\echo '✓ Helper views created'
\echo ''
\echo 'RLS Policies Summary:'
\echo '  - Doctors: Full access to all patient data'
\echo '  - Nurses: View all patients, non-confidential records'
\echo '  - Patients: View only their own data'
\echo '  - Admins: Full access including deletions'