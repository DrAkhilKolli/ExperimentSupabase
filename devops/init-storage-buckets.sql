-- Initialize Supabase Storage buckets and RLS policies for CliniVault
-- This script creates storage buckets, RLS policies, and Keycloak integration

-- ============================================================================
-- STEP 1: Create Storage Buckets (Application-Based)
-- ============================================================================

-- FHIR Server Bucket (All FHIR server resources and documents)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'fhir-server',
  'fhir-server',
  false,
  524288000, -- 500MB for medical images and documents
  ARRAY[
    'application/pdf',
    'application/dicom',
    'image/jpeg',
    'image/png',
    'image/tiff',
    'image/bmp',
    'text/plain',
    'application/json',
    'application/xml',
    'application/fhir+json',
    'application/fhir+xml',
    'application/zip'
  ]
) ON CONFLICT (id) DO NOTHING;

-- FHIR-MCP Bucket (MCP server files and AI agent data)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'fhir-mcp',
  'fhir-mcp',
  false,
  104857600, -- 100MB
  ARRAY[
    'application/json',
    'application/xml',
    'text/plain',
    'text/csv',
    'application/pdf',
    'image/jpeg',
    'image/png'
  ]
) ON CONFLICT (id) DO NOTHING;

-- Frontend Application Bucket (User uploads, profile photos, etc.)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'frontend-app',
  'frontend-app',
  false,
  52428800, -- 50MB
  ARRAY[
    'image/jpeg',
    'image/png',
    'image/gif',
    'image/webp',
    'application/pdf',
    'text/plain',
    'application/json'
  ]
) ON CONFLICT (id) DO NOTHING;

-- AI Agent Bucket (AI-generated content, analysis results)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'ai-agent',
  'ai-agent',
  false,
  104857600, -- 100MB
  ARRAY[
    'application/json',
    'text/plain',
    'text/csv',
    'application/pdf',
    'image/jpeg',
    'image/png'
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
  
  -- Application Context
  application TEXT NOT NULL CHECK (application IN ('fhir-server', 'fhir-mcp', 'frontend-app', 'ai-agent')),
  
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
  is_shared BOOLEAN DEFAULT false,
  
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

-- ============================================================================
-- STEP 2.1: Create File Sharing Table
-- ============================================================================

CREATE TABLE IF NOT EXISTS storage.file_shares (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  file_metadata_id UUID NOT NULL REFERENCES storage.file_metadata(id) ON DELETE CASCADE,
  
  -- Shared with (Keycloak user or Supabase user)
  shared_with_keycloak_user_id TEXT,
  shared_with_user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  shared_with_email TEXT,
  
  -- Permissions
  can_read BOOLEAN DEFAULT true NOT NULL,
  can_write BOOLEAN DEFAULT false NOT NULL,
  can_delete BOOLEAN DEFAULT false NOT NULL,
  can_share BOOLEAN DEFAULT false NOT NULL,
  
  -- Sharing metadata
  shared_by_user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  shared_by_keycloak_user_id TEXT,
  shared_at TIMESTAMPTZ DEFAULT NOW(),
  expires_at TIMESTAMPTZ,
  
  -- Audit
  last_accessed_at TIMESTAMPTZ,
  access_count INTEGER DEFAULT 0,
  revoked BOOLEAN DEFAULT false,
  revoked_at TIMESTAMPTZ,
  revoked_by UUID REFERENCES auth.users(id),
  
  CONSTRAINT file_shares_user_check CHECK (
    shared_with_keycloak_user_id IS NOT NULL OR 
    shared_with_user_id IS NOT NULL OR 
    shared_with_email IS NOT NULL
  )
);

-- Create indexes for efficient querying
CREATE INDEX IF NOT EXISTS idx_file_metadata_application ON storage.file_metadata(application);
CREATE INDEX IF NOT EXISTS idx_file_metadata_resource ON storage.file_metadata(resource_type, resource_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_patient ON storage.file_metadata(patient_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_keycloak_user ON storage.file_metadata(keycloak_user_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_keycloak_org ON storage.file_metadata(keycloak_org_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_owner ON storage.file_metadata(owner_id);
CREATE INDEX IF NOT EXISTS idx_file_metadata_tags ON storage.file_metadata USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_file_metadata_created_at ON storage.file_metadata(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_file_metadata_is_shared ON storage.file_metadata(is_shared) WHERE is_shared = true;

-- Indexes for file_shares
CREATE INDEX IF NOT EXISTS idx_file_shares_file ON storage.file_shares(file_metadata_id);
CREATE INDEX IF NOT EXISTS idx_file_shares_keycloak_user ON storage.file_shares(shared_with_keycloak_user_id);
CREATE INDEX IF NOT EXISTS idx_file_shares_user ON storage.file_shares(shared_with_user_id);
CREATE INDEX IF NOT EXISTS idx_file_shares_email ON storage.file_shares(shared_with_email);
CREATE INDEX IF NOT EXISTS idx_file_shares_expires ON storage.file_shares(expires_at) WHERE expires_at IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_file_shares_active ON storage.file_shares(revoked) WHERE revoked = false;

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

-- Policy 1: Users can view files they own or have been shared with
CREATE POLICY "Users can view accessible files"
  ON storage.objects FOR SELECT
  USING (
    bucket_id IN ('fhir-server', 'fhir-mcp', 'frontend-app', 'ai-agent')
    AND (
      -- User owns the file
      owner = auth.uid()
      OR
      -- User has direct access via file_metadata
      EXISTS (
        SELECT 1 FROM storage.file_metadata fm
        WHERE fm.bucket_id = storage.objects.bucket_id
          AND fm.file_path = storage.objects.name
          AND (
            fm.owner_id = auth.uid()
            OR fm.access_level = 'organization'
            OR fm.access_level = 'public'
            OR (
              -- File is shared with user
              fm.is_shared = true
              AND EXISTS (
                SELECT 1 FROM storage.file_shares fs
                WHERE fs.file_metadata_id = fm.id
                  AND fs.revoked = false
                  AND (fs.expires_at IS NULL OR fs.expires_at > NOW())
                  AND (
                    fs.shared_with_user_id = auth.uid()
                    OR fs.shared_with_keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
                    OR fs.shared_with_email = (SELECT email FROM auth.users WHERE id = auth.uid())
                  )
                  AND fs.can_read = true
              )
            )
          )
      )
    )
  );

-- Policy 2: Users can upload files to application buckets
CREATE POLICY "Users can upload files"
  ON storage.objects FOR INSERT
  WITH CHECK (
    bucket_id IN ('fhir-server', 'fhir-mcp', 'frontend-app', 'ai-agent')
    AND auth.role() = 'authenticated'
  );

-- Policy 3: Users can update files they own or have write permission
CREATE POLICY "Users can update authorized files"
  ON storage.objects FOR UPDATE
  USING (
    bucket_id IN ('fhir-server', 'fhir-mcp', 'frontend-app', 'ai-agent')
    AND (
      -- User owns the file
      owner = auth.uid()
      OR
      -- User has write permission via sharing
      EXISTS (
        SELECT 1 FROM storage.file_metadata fm
        JOIN storage.file_shares fs ON fs.file_metadata_id = fm.id
        WHERE fm.bucket_id = storage.objects.bucket_id
          AND fm.file_path = storage.objects.name
          AND fs.revoked = false
          AND (fs.expires_at IS NULL OR fs.expires_at > NOW())
          AND (
            fs.shared_with_user_id = auth.uid()
            OR fs.shared_with_keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
          )
          AND fs.can_write = true
      )
    )
  );

-- Policy 4: Users can delete files they own or have delete permission
CREATE POLICY "Users can delete authorized files"
  ON storage.objects FOR DELETE
  USING (
    bucket_id IN ('fhir-server', 'fhir-mcp', 'frontend-app', 'ai-agent')
    AND (
      -- User owns the file
      owner = auth.uid()
      OR
      -- User has delete permission via sharing
      EXISTS (
        SELECT 1 FROM storage.file_metadata fm
        JOIN storage.file_shares fs ON fs.file_metadata_id = fm.id
        WHERE fm.bucket_id = storage.objects.bucket_id
          AND fm.file_path = storage.objects.name
          AND fs.revoked = false
          AND (fs.expires_at IS NULL OR fs.expires_at > NOW())
          AND (
            fs.shared_with_user_id = auth.uid()
            OR fs.shared_with_keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
          )
          AND fs.can_delete = true
      )
    )
  );

-- Policy 5: Service role has full access
CREATE POLICY "Service role has full access"
  ON storage.objects
  USING (auth.role() = 'service_role');

-- ============================================================================
-- STEP 4: RLS Policies for File Metadata
-- ============================================================================

ALTER TABLE storage.file_metadata ENABLE ROW LEVEL SECURITY;

-- Policy 1: Users can view metadata for files they own or have access to
CREATE POLICY "Users can view accessible file metadata"
  ON storage.file_metadata FOR SELECT
  USING (
    owner_id = auth.uid()
    OR access_level IN ('organization', 'public')
    OR keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
    OR (
      -- File is shared with user
      is_shared = true
      AND EXISTS (
        SELECT 1 FROM storage.file_shares fs
        WHERE fs.file_metadata_id = id
          AND fs.revoked = false
          AND (fs.expires_at IS NULL OR fs.expires_at > NOW())
          AND (
            fs.shared_with_user_id = auth.uid()
            OR fs.shared_with_keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
            OR fs.shared_with_email = (SELECT email FROM auth.users WHERE id = auth.uid())
          )
      )
    )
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

-- Policy 5: Service role has full access to metadata
CREATE POLICY "Service role has full access to metadata"
  ON storage.file_metadata
  USING (auth.role() = 'service_role');

-- ============================================================================
-- STEP 4.1: RLS Policies for File Shares
-- ============================================================================

ALTER TABLE storage.file_shares ENABLE ROW LEVEL SECURITY;

-- Policy 1: Users can view shares for files they own
CREATE POLICY "Users can view shares for own files"
  ON storage.file_shares FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM storage.file_metadata fm
      WHERE fm.id = file_metadata_id
        AND (
          fm.owner_id = auth.uid()
          OR fm.keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
        )
    )
    OR shared_with_user_id = auth.uid()
    OR shared_with_keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
    OR shared_with_email = (SELECT email FROM auth.users WHERE id = auth.uid())
  );

-- Policy 2: Users can create shares for files they own or have share permission
CREATE POLICY "Users can create shares for authorized files"
  ON storage.file_shares FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM storage.file_metadata fm
      WHERE fm.id = file_metadata_id
        AND (
          fm.owner_id = auth.uid()
          OR fm.keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
          OR EXISTS (
            SELECT 1 FROM storage.file_shares existing_share
            WHERE existing_share.file_metadata_id = fm.id
              AND existing_share.revoked = false
              AND (existing_share.expires_at IS NULL OR existing_share.expires_at > NOW())
              AND (
                existing_share.shared_with_user_id = auth.uid()
                OR existing_share.shared_with_keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
              )
              AND existing_share.can_share = true
          )
        )
    )
  );

-- Policy 3: Users can revoke shares they created or for files they own
CREATE POLICY "Users can revoke authorized shares"
  ON storage.file_shares FOR UPDATE
  USING (
    shared_by_user_id = auth.uid()
    OR EXISTS (
      SELECT 1 FROM storage.file_metadata fm
      WHERE fm.id = file_metadata_id
        AND (
          fm.owner_id = auth.uid()
          OR fm.keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
        )
    )
  );

-- Policy 4: Users can delete shares they created or for files they own
CREATE POLICY "Users can delete authorized shares"
  ON storage.file_shares FOR DELETE
  USING (
    shared_by_user_id = auth.uid()
    OR EXISTS (
      SELECT 1 FROM storage.file_metadata fm
      WHERE fm.id = file_metadata_id
        AND (
          fm.owner_id = auth.uid()
          OR fm.keycloak_user_id = current_setting('request.jwt.claims', true)::json->>'sub'
        )
    )
  );

-- Policy 5: Service role has full access
CREATE POLICY "Service role has full access to shares"
  ON storage.file_shares
  USING (auth.role() = 'service_role');

-- Policy 5: Service role has full access
CREATE POLICY "Service role has full access to metadata"
  ON storage.file_metadata
  USING (auth.role() = 'service_role');

-- ============================================================================
-- STEP 5: Functions for File Access Control
-- ============================================================================

-- Function to check if user has access to a file (including shares)
CREATE OR REPLACE FUNCTION storage.check_file_access(
  p_bucket_id TEXT,
  p_file_path TEXT,
  p_user_id UUID,
  p_required_permission TEXT DEFAULT 'read' -- 'read', 'write', 'delete', 'share'
)
RETURNS BOOLEAN AS $$
DECLARE
  v_has_access BOOLEAN;
  v_keycloak_user_id TEXT;
BEGIN
  -- Get Keycloak user ID from JWT
  BEGIN
    v_keycloak_user_id := current_setting('request.jwt.claims', true)::json->>'sub';
  EXCEPTION WHEN OTHERS THEN
    v_keycloak_user_id := NULL;
  END;

  SELECT EXISTS (
    SELECT 1 FROM storage.file_metadata fm
    WHERE fm.bucket_id = p_bucket_id
      AND fm.file_path = p_file_path
      AND (
        -- User owns the file
        fm.owner_id = p_user_id
        OR fm.keycloak_user_id = v_keycloak_user_id
        -- Organization or public access
        OR fm.access_level IN ('organization', 'public')
        -- File is shared with user with required permission
        OR (
          fm.is_shared = true
          AND EXISTS (
            SELECT 1 FROM storage.file_shares fs
            WHERE fs.file_metadata_id = fm.id
              AND fs.revoked = false
              AND (fs.expires_at IS NULL OR fs.expires_at > NOW())
              AND (
                fs.shared_with_user_id = p_user_id
                OR fs.shared_with_keycloak_user_id = v_keycloak_user_id
              )
              AND (
                (p_required_permission = 'read' AND fs.can_read = true)
                OR (p_required_permission = 'write' AND fs.can_write = true)
                OR (p_required_permission = 'delete' AND fs.can_delete = true)
                OR (p_required_permission = 'share' AND fs.can_share = true)
              )
          )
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

-- Function to share a file with specific permissions
CREATE OR REPLACE FUNCTION storage.share_file(
  p_file_metadata_id UUID,
  p_shared_with_keycloak_user_id TEXT DEFAULT NULL,
  p_shared_with_user_id UUID DEFAULT NULL,
  p_shared_with_email TEXT DEFAULT NULL,
  p_can_read BOOLEAN DEFAULT true,
  p_can_write BOOLEAN DEFAULT false,
  p_can_delete BOOLEAN DEFAULT false,
  p_can_share BOOLEAN DEFAULT false,
  p_expires_at TIMESTAMPTZ DEFAULT NULL
)
RETURNS UUID AS $$
DECLARE
  v_share_id UUID;
  v_keycloak_user_id TEXT;
BEGIN
  -- Get Keycloak user ID from JWT
  BEGIN
    v_keycloak_user_id := current_setting('request.jwt.claims', true)::json->>'sub';
  EXCEPTION WHEN OTHERS THEN
    v_keycloak_user_id := NULL;
  END;

  -- Check if user has permission to share the file
  IF NOT storage.check_file_access(
    (SELECT bucket_id FROM storage.file_metadata WHERE id = p_file_metadata_id),
    (SELECT file_path FROM storage.file_metadata WHERE id = p_file_metadata_id),
    auth.uid(),
    'share'
  ) THEN
    RAISE EXCEPTION 'User does not have permission to share this file';
  END IF;

  -- Create the share
  INSERT INTO storage.file_shares (
    file_metadata_id,
    shared_with_keycloak_user_id,
    shared_with_user_id,
    shared_with_email,
    can_read,
    can_write,
    can_delete,
    can_share,
    shared_by_user_id,
    shared_by_keycloak_user_id,
    expires_at
  ) VALUES (
    p_file_metadata_id,
    p_shared_with_keycloak_user_id,
    p_shared_with_user_id,
    p_shared_with_email,
    p_can_read,
    p_can_write,
    p_can_delete,
    p_can_share,
    auth.uid(),
    v_keycloak_user_id,
    p_expires_at
  ) RETURNING id INTO v_share_id;

  -- Mark file as shared
  UPDATE storage.file_metadata
  SET is_shared = true
  WHERE id = p_file_metadata_id;

  RETURN v_share_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to revoke a file share
CREATE OR REPLACE FUNCTION storage.revoke_file_share(
  p_share_id UUID
)
RETURNS VOID AS $$
DECLARE
  v_file_metadata_id UUID;
  v_remaining_shares INTEGER;
BEGIN
  -- Get file metadata ID
  SELECT file_metadata_id INTO v_file_metadata_id
  FROM storage.file_shares
  WHERE id = p_share_id;

  -- Revoke the share
  UPDATE storage.file_shares
  SET 
    revoked = true,
    revoked_at = NOW(),
    revoked_by = auth.uid()
  WHERE id = p_share_id;

  -- Check if there are any active shares remaining
  SELECT COUNT(*) INTO v_remaining_shares
  FROM storage.file_shares
  WHERE file_metadata_id = v_file_metadata_id
    AND revoked = false
    AND (expires_at IS NULL OR expires_at > NOW());

  -- If no active shares, mark file as not shared
  IF v_remaining_shares = 0 THEN
    UPDATE storage.file_metadata
    SET is_shared = false
    WHERE id = v_file_metadata_id;
  END IF;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to get all shares for a file
CREATE OR REPLACE FUNCTION storage.get_file_shares(
  p_file_metadata_id UUID
)
RETURNS TABLE (
  id UUID,
  shared_with_keycloak_user_id TEXT,
  shared_with_user_id UUID,
  shared_with_email TEXT,
  can_read BOOLEAN,
  can_write BOOLEAN,
  can_delete BOOLEAN,
  can_share BOOLEAN,
  shared_by_keycloak_user_id TEXT,
  shared_at TIMESTAMPTZ,
  expires_at TIMESTAMPTZ,
  last_accessed_at TIMESTAMPTZ,
  access_count INTEGER,
  revoked BOOLEAN
) AS $$
BEGIN
  RETURN QUERY
  SELECT
    fs.id,
    fs.shared_with_keycloak_user_id,
    fs.shared_with_user_id,
    fs.shared_with_email,
    fs.can_read,
    fs.can_write,
    fs.can_delete,
    fs.can_share,
    fs.shared_by_keycloak_user_id,
    fs.shared_at,
    fs.expires_at,
    fs.last_accessed_at,
    fs.access_count,
    fs.revoked
  FROM storage.file_shares fs
  WHERE fs.file_metadata_id = p_file_metadata_id
  ORDER BY fs.shared_at DESC;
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
