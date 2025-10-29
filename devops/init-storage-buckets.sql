-- Initialize Supabase Storage buckets and RLS policies for CliniVault
-- This script creates storage buckets, RLS policies, and Keycloak integration

-- ============================================================================
-- STEP 1: Create Storage Buckets
-- ============================================================================

-- FHIR Documents Bucket (Medical records, PDFs, images, etc.)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'fhir-documents',
  'fhir-documents',
  false,
  104857600, -- 100MB
  ARRAY[
    'application/pdf',
    'application/dicom',
    'image/jpeg',
    'image/png',
    'image/tiff',
    'text/plain',
    'application/json',
    'application/xml',
    'application/fhir+json',
    'application/fhir+xml'
  ]
) ON CONFLICT (id) DO NOTHING;

-- Patient Attachments Bucket (Photos, consent forms, etc.)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'patient-attachments',
  'patient-attachments',
  false,
  52428800, -- 50MB
  ARRAY[
    'image/jpeg',
    'image/png',
    'image/gif',
    'application/pdf',
    'text/plain'
  ]
) ON CONFLICT (id) DO NOTHING;

-- Clinical Images Bucket (X-rays, MRIs, CT scans, etc.)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'clinical-images',
  'clinical-images',
  false,
  524288000, -- 500MB for large medical images
  ARRAY[
    'application/dicom',
    'image/jpeg',
    'image/png',
    'image/tiff',
    'image/bmp',
    'application/zip'
  ]
) ON CONFLICT (id) DO NOTHING;

-- Reports and Analytics Bucket
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'reports',
  'reports',
  false,
  52428800, -- 50MB
  ARRAY[
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'application/vnd.ms-excel',
    'text/csv',
    'application/json'
  ]
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- STEP 2: Create File Metadata Table for Indexing
-- ============================================================================

CREATE TABLE IF NOT EXISTS storage.file_metadata (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  bucket_id TEXT NOT NULL REFERENCES storage.buckets(id) ON DELETE CASCADE,
  file_path TEXT NOT NULL,
  file_name TEXT NOT NULL,
  mime_type TEXT NOT NULL,
  file_size BIGINT NOT NULL,
  
  -- FHIR Resource Linkage
  resource_type TEXT,
  resource_id TEXT,
  
  -- Keycloak User/Organization
  keycloak_user_id TEXT,
  keycloak_org_id TEXT,
  
  -- Patient Context (for HIPAA compliance)
  patient_id TEXT,
  encounter_id TEXT,
  
  -- Access Control
  owner_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  access_level TEXT DEFAULT 'private' CHECK (access_level IN ('private', 'shared', 'organization', 'public')),
  
  -- Metadata
  tags TEXT[],
  description TEXT,
  indexed_at TIMESTAMPTZ DEFAULT NOW(),
  
  -- Audit
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  created_by UUID REFERENCES auth.users(id),
  updated_by UUID REFERENCES auth.users(id),
  
  UNIQUE(bucket_id, file_path)
);

-- Create indexes for efficient querying
CREATE INDEX IF NOT EXISTS idx_file_metadata_resource ON storage.file_metadata(resource_type, resource_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_patient ON storage.file_metadata(patient_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_keycloak_user ON storage.file_metadata(keycloak_user_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_keycloak_org ON storage.file_metadata(keycloak_org_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_owner ON storage.file_metadata(owner_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_tags ON storage.file_metadata USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_file_metadata_created_at ON storage.file_metadata(created_at DESC);

-- Update timestamp trigger
CREATE OR REPLACE FUNCTION storage.update_file_metadata_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_file_metadata_updated_at
  BEFORE UPDATE ON storage.file_metadata
  FOR EACH ROW
  EXECUTE FUNCTION storage.update_file_metadata_updated_at();

-- ============================================================================
-- STEP 3: RLS Policies for Storage Objects
-- ============================================================================

-- Enable RLS on storage.objects
ALTER TABLE storage.objects ENABLE ROW LEVEL SECURITY;

-- Policy 1: Users can view their own files
CREATE POLICY "Users can view own files"
  ON storage.objects FOR SELECT
  USING (
    bucket_id IN ('fhir-documents', 'patient-attachments', 'clinical-images', 'reports')
    AND (
      -- User owns the file
      owner = auth.uid()
      OR
      -- User has access via file_metadata
      EXISTS (
        SELECT 1 FROM storage.file_metadata fm
        WHERE fm.bucket_id = storage.objects.bucket_id
          AND fm.file_path = storage.objects.name
          AND (
            fm.owner_id = auth.uid()
            OR fm.access_level = 'organization'
            OR fm.access_level = 'public'
          )
      )
    )
  );

-- Policy 2: Users can upload files to their buckets
CREATE POLICY "Users can upload files"
  ON storage.objects FOR INSERT
  WITH CHECK (
    bucket_id IN ('fhir-documents', 'patient-attachments', 'clinical-images', 'reports')
    AND auth.role() = 'authenticated'
  );

-- Policy 3: Users can update their own files
CREATE POLICY "Users can update own files"
  ON storage.objects FOR UPDATE
  USING (
    bucket_id IN ('fhir-documents', 'patient-attachments', 'clinical-images', 'reports')
    AND owner = auth.uid()
  );

-- Policy 4: Users can delete their own files
CREATE POLICY "Users can delete own files"
  ON storage.objects FOR DELETE
  USING (
    bucket_id IN ('fhir-documents', 'patient-attachments', 'clinical-images', 'reports')
    AND owner = auth.uid()
  );

-- Policy 5: Service role has full access
CREATE POLICY "Service role has full access"
  ON storage.objects
  USING (auth.role() = 'service_role');

-- ============================================================================
-- STEP 4: RLS Policies for File Metadata
-- ============================================================================

ALTER TABLE storage.file_metadata ENABLE ROW LEVEL SECURITY;

-- Policy 1: Users can view metadata for accessible files
CREATE POLICY "Users can view accessible file metadata"
  ON storage.file_metadata FOR SELECT
  USING (
    owner_id = auth.uid()
    OR access_level IN ('organization', 'public')
    OR keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
  );

-- Policy 2: Users can insert metadata for their uploads
CREATE POLICY "Users can insert file metadata"
  ON storage.file_metadata FOR INSERT
  WITH CHECK (
    auth.role() = 'authenticated'
    AND owner_id = auth.uid()
  );

-- Policy 3: Users can update metadata for their files
CREATE POLICY "Users can update own file metadata"
  ON storage.file_metadata FOR UPDATE
  USING (owner_id = auth.uid());

-- Policy 4: Users can delete metadata for their files
CREATE POLICY "Users can delete own file metadata"
  ON storage.file_metadata FOR DELETE
  USING (owner_id = auth.uid());

-- Policy 5: Service role has full access
CREATE POLICY "Service role has full access to metadata"
  ON storage.file_metadata
  USING (auth.role() = 'service_role');

-- ============================================================================
-- STEP 5: Functions for File Access Control
-- ============================================================================

-- Function to check if user has access to a file
CREATE OR REPLACE FUNCTION storage.check_file_access(
  p_bucket_id TEXT,
  p_file_path TEXT,
  p_user_id UUID
)
RETURNS BOOLEAN AS $$
DECLARE
  v_has_access BOOLEAN;
BEGIN
  SELECT EXISTS (
    SELECT 1 FROM storage.file_metadata fm
    WHERE fm.bucket_id = p_bucket_id
      AND fm.file_path = p_file_path
      AND (
        fm.owner_id = p_user_id
        OR fm.access_level IN ('organization', 'public')
        OR fm.keycloak_user_id = (
          SELECT current_setting('request.jwt.claims', true)::json->>'sub'
        )
      )
  ) INTO v_has_access;
  
  RETURN v_has_access;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to get file metadata with access check
CREATE OR REPLACE FUNCTION storage.get_file_metadata(
  p_bucket_id TEXT,
  p_file_path TEXT
)
RETURNS TABLE (
  id UUID,
  bucket_id TEXT,
  file_path TEXT,
  file_name TEXT,
  mime_type TEXT,
  file_size BIGINT,
  resource_type TEXT,
  resource_id TEXT,
  patient_id TEXT,
  tags TEXT[],
  description TEXT,
  created_at TIMESTAMPTZ
) AS $$
BEGIN
  RETURN QUERY
  SELECT
    fm.id,
    fm.bucket_id,
    fm.file_path,
    fm.file_name,
    fm.mime_type,
    fm.file_size,
    fm.resource_type,
    fm.resource_id,
    fm.patient_id,
    fm.tags,
    fm.description,
    fm.created_at
  FROM storage.file_metadata fm
  WHERE fm.bucket_id = p_bucket_id
    AND fm.file_path = p_file_path
    AND (
      fm.owner_id = auth.uid()
      OR fm.access_level IN ('organization', 'public')
      OR fm.keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to search files by patient ID
CREATE OR REPLACE FUNCTION storage.search_files_by_patient(
  p_patient_id TEXT
)
RETURNS TABLE (
  id UUID,
  bucket_id TEXT,
  file_path TEXT,
  file_name TEXT,
  mime_type TEXT,
  file_size BIGINT,
  resource_type TEXT,
  resource_id TEXT,
  created_at TIMESTAMPTZ
) AS $$
BEGIN
  RETURN QUERY
  SELECT
    fm.id,
    fm.bucket_id,
    fm.file_path,
    fm.file_name,
    fm.mime_type,
    fm.file_size,
    fm.resource_type,
    fm.resource_id,
    fm.created_at
  FROM storage.file_metadata fm
  WHERE fm.patient_id = p_patient_id
    AND (
      fm.owner_id = auth.uid()
      OR fm.access_level IN ('organization', 'public')
      OR fm.keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
    )
  ORDER BY fm.created_at DESC;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- STEP 6: Audit Logging for File Access
-- ============================================================================

CREATE TABLE IF NOT EXISTS storage.file_access_log (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  file_metadata_id UUID REFERENCES storage.file_metadata(id) ON DELETE CASCADE,
  user_id UUID REFERENCES auth.users(id),
  keycloak_user_id TEXT,
  action TEXT NOT NULL CHECK (action IN ('view', 'download', 'upload', 'update', 'delete')),
  ip_address INET,
  user_agent TEXT,
  accessed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_file_access_log_file ON storage.file_access_log(file_metadata_id);
CREATE INDEX IF NOT EXISTS idx_file_access_log_user ON storage.file_access_log(user_id);
CREATE INDEX IF NOT EXISTS idx_file_access_log_keycloak_user ON storage.file_access_log(keycloak_user_id);
CREATE INDEX IF NOT EXISTS idx_file_access_log_accessed_at ON storage.file_access_log(accessed_at DESC);

-- Function to log file access
CREATE OR REPLACE FUNCTION storage.log_file_access(
  p_file_metadata_id UUID,
  p_action TEXT,
  p_ip_address INET DEFAULT NULL,
  p_user_agent TEXT DEFAULT NULL
)
RETURNS VOID AS $$
BEGIN
  INSERT INTO storage.file_access_log (
    file_metadata_id,
    user_id,
    keycloak_user_id,
    action,
    ip_address,
    user_agent
  ) VALUES (
    p_file_metadata_id,
    auth.uid(),
    current_setting('request.jwt.claims', true)::json->>'sub',
    p_action,
    p_ip_address,
    p_user_agent
  );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- STEP 7: Grant Permissions
-- ============================================================================

-- Grant permissions to authenticated users
GRANT SELECT, INSERT, UPDATE, DELETE ON storage.file_metadata TO authenticated;
GRANT SELECT, INSERT ON storage.file_access_log TO authenticated;
GRANT EXECUTE ON FUNCTION storage.check_file_access TO authenticated;
GRANT EXECUTE ON FUNCTION storage.get_file_metadata TO authenticated;
GRANT EXECUTE ON FUNCTION storage.search_files_by_patient TO authenticated;
GRANT EXECUTE ON FUNCTION storage.log_file_access TO authenticated;

-- Grant permissions to service role
GRANT ALL ON storage.file_metadata TO service_role;
GRANT ALL ON storage.file_access_log TO service_role;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA storage TO service_role;

COMMENT ON TABLE storage.file_metadata IS 'Metadata and access control for files stored in Supabase Storage with S3 backend';
COMMENT ON TABLE storage.file_access_log IS 'Audit log for file access events (HIPAA compliance)';
