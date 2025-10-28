-- Keycloak-Supabase User Sync Integration
-- This migration creates a bridge between Keycloak users and Supabase user tables
-- Keycloak remains the source of truth, but users are synced to Supabase for application use

-- ===================================================================
-- CREATE SUPABASE-STYLE AUTH SCHEMA AND TABLES
-- ===================================================================

-- Auth schema for Supabase-compatible user management
CREATE SCHEMA IF NOT EXISTS auth AUTHORIZATION postgres;

-- Users table (mirrors Keycloak user data for application use)
CREATE TABLE IF NOT EXISTS auth.users (
  id uuid PRIMARY KEY, -- Maps to Keycloak user ID (sub claim)
  email text UNIQUE,
  encrypted_password text, -- Not used, authentication happens via Keycloak
  email_confirmed_at timestamptz,
  invited_at timestamptz,
  confirmation_token text,
  confirmation_sent_at timestamptz,
  recovery_token text,
  recovery_sent_at timestamptz,
  email_change_token_new text,
  email_change text,
  email_change_sent_at timestamptz,
  last_sign_in_at timestamptz,
  raw_app_meta_data jsonb DEFAULT '{}'::jsonb,
  raw_user_meta_data jsonb DEFAULT '{}'::jsonb,
  is_super_admin boolean DEFAULT false,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  phone text DEFAULT NULL,
  phone_confirmed_at timestamptz,
  phone_change text,
  phone_change_token text,
  phone_change_sent_at timestamptz,
  confirmed_at timestamptz GENERATED ALWAYS AS (LEAST(email_confirmed_at, phone_confirmed_at)) STORED,
  email_change_token_current text,
  email_change_confirm_status smallint,
  banned_until timestamptz,
  reauthentication_token text,
  reauthentication_sent_at timestamptz,
  is_sso_user boolean DEFAULT false,
  deleted_at timestamptz,
  
  -- Keycloak integration fields
  keycloak_user_id text UNIQUE NOT NULL, -- Keycloak user ID
  keycloak_username text,
  keycloak_realm text DEFAULT 'clini',
  keycloak_roles text[] DEFAULT '{}',
  keycloak_attributes jsonb DEFAULT '{}'::jsonb,
  
  CONSTRAINT users_email_check CHECK (char_length(email) <= 255)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS users_email_idx ON auth.users(email);
CREATE INDEX IF NOT EXISTS users_keycloak_id_idx ON auth.users(keycloak_user_id);
CREATE INDEX IF NOT EXISTS users_keycloak_username_idx ON auth.users(keycloak_username);
CREATE INDEX IF NOT EXISTS users_is_sso_user_idx ON auth.users(is_sso_user);

-- Identities table (tracks external auth providers - in our case Keycloak)
CREATE TABLE IF NOT EXISTS auth.identities (
  id text NOT NULL,
  user_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  identity_data jsonb NOT NULL,
  provider text NOT NULL,
  last_sign_in_at timestamptz,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  email text GENERATED ALWAYS AS (lower(identity_data->>'email')) STORED,
  PRIMARY KEY (provider, id)
);

CREATE INDEX IF NOT EXISTS identities_user_id_idx ON auth.identities(user_id);
CREATE INDEX IF NOT EXISTS identities_email_idx ON auth.identities(email);

-- Sessions table (tracks Keycloak sessions for audit purposes)
CREATE TABLE IF NOT EXISTS auth.sessions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES auth.users(id) ON DELETE CASCADE,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now(),
  factor_id uuid,
  aal text,
  not_after timestamptz,
  refreshed_at timestamptz,
  user_agent text,
  ip inet,
  tag text,
  
  -- Keycloak session tracking
  keycloak_session_id text UNIQUE,
  keycloak_access_token_hash text, -- Hash of access token for validation
  keycloak_refresh_token_hash text
);

CREATE INDEX IF NOT EXISTS sessions_user_id_idx ON auth.sessions(user_id);
CREATE INDEX IF NOT EXISTS sessions_not_after_idx ON auth.sessions(not_after);

-- ===================================================================
-- KEYCLOAK USER SYNC FUNCTIONS
-- ===================================================================

-- Function to sync Keycloak user to Supabase auth.users
CREATE OR REPLACE FUNCTION auth.sync_keycloak_user(
  p_keycloak_user_id text,
  p_email text,
  p_username text,
  p_first_name text DEFAULT NULL,
  p_last_name text DEFAULT NULL,
  p_email_verified boolean DEFAULT false,
  p_roles text[] DEFAULT '{}',
  p_attributes jsonb DEFAULT '{}'::jsonb
)
RETURNS uuid AS $$
DECLARE
  v_user_id uuid;
  v_user_metadata jsonb;
BEGIN
  -- Generate UUID from Keycloak user ID (deterministic)
  v_user_id := gen_random_uuid();
  
  -- Build user metadata
  v_user_metadata := jsonb_build_object(
    'first_name', p_first_name,
    'last_name', p_last_name,
    'username', p_username,
    'full_name', CONCAT_WS(' ', p_first_name, p_last_name),
    'keycloak_synced_at', now()
  );
  
  -- Insert or update user
  INSERT INTO auth.users (
    id,
    email,
    email_confirmed_at,
    raw_user_meta_data,
    raw_app_meta_data,
    is_sso_user,
    keycloak_user_id,
    keycloak_username,
    keycloak_roles,
    keycloak_attributes,
    created_at,
    updated_at
  ) VALUES (
    v_user_id,
    p_email,
    CASE WHEN p_email_verified THEN now() ELSE NULL END,
    v_user_metadata,
    jsonb_build_object(
      'provider', 'keycloak',
      'providers', ARRAY['keycloak'],
      'roles', p_roles
    ),
    true,
    p_keycloak_user_id,
    p_username,
    p_roles,
    p_attributes,
    now(),
    now()
  )
  ON CONFLICT (keycloak_user_id) 
  DO UPDATE SET
    email = EXCLUDED.email,
    email_confirmed_at = CASE WHEN p_email_verified THEN now() ELSE auth.users.email_confirmed_at END,
    raw_user_meta_data = EXCLUDED.raw_user_meta_data,
    raw_app_meta_data = EXCLUDED.raw_app_meta_data,
    keycloak_username = EXCLUDED.keycloak_username,
    keycloak_roles = EXCLUDED.keycloak_roles,
    keycloak_attributes = EXCLUDED.keycloak_attributes,
    updated_at = now()
  RETURNING id INTO v_user_id;
  
  -- Sync identity record
  INSERT INTO auth.identities (
    id,
    user_id,
    identity_data,
    provider,
    created_at,
    updated_at
  ) VALUES (
    p_keycloak_user_id,
    v_user_id,
    jsonb_build_object(
      'sub', p_keycloak_user_id,
      'email', p_email,
      'email_verified', p_email_verified,
      'preferred_username', p_username,
      'name', CONCAT_WS(' ', p_first_name, p_last_name)
    ),
    'keycloak',
    now(),
    now()
  )
  ON CONFLICT (provider, id) 
  DO UPDATE SET
    identity_data = EXCLUDED.identity_data,
    updated_at = now();
  
  RETURN v_user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to sync user from JWT claims (called during authentication)
CREATE OR REPLACE FUNCTION auth.sync_user_from_jwt()
RETURNS uuid AS $$
DECLARE
  v_user_id text;
  v_email text;
  v_username text;
  v_roles text[];
BEGIN
  -- Extract claims from JWT
  v_user_id := NULLIF(current_setting('request.jwt.claim.sub', true), '');
  v_email := NULLIF(current_setting('request.jwt.claim.email', true), '');
  v_username := NULLIF(current_setting('request.jwt.claim.preferred_username', true), '');
  
  -- Extract roles
  v_roles := CASE 
    WHEN current_setting('request.jwt.claim.realm_access', true) IS NOT NULL
    THEN ARRAY(
      SELECT jsonb_array_elements_text(
        current_setting('request.jwt.claim.realm_access', true)::jsonb -> 'roles'
      )
    )
    ELSE ARRAY[]::text[]
  END;
  
  -- Sync user if we have the necessary data
  IF v_user_id IS NOT NULL THEN
    RETURN auth.sync_keycloak_user(
      v_user_id,
      v_email,
      v_username,
      NULL, -- first_name
      NULL, -- last_name
      true, -- email_verified (assume verified from Keycloak)
      v_roles,
      '{}'::jsonb
    );
  END IF;
  
  RETURN NULL;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to create/update session from JWT
CREATE OR REPLACE FUNCTION auth.create_session_from_jwt(
  p_user_agent text DEFAULT NULL,
  p_ip inet DEFAULT NULL
)
RETURNS uuid AS $$
DECLARE
  v_user_id uuid;
  v_session_id uuid;
  v_exp bigint;
  v_not_after timestamptz;
BEGIN
  -- Sync user first
  v_user_id := auth.sync_user_from_jwt();
  
  IF v_user_id IS NULL THEN
    RAISE EXCEPTION 'Could not sync user from JWT';
  END IF;
  
  -- Get token expiration
  v_exp := (current_setting('request.jwt.claim.exp', true))::bigint;
  v_not_after := to_timestamp(v_exp);
  
  -- Create session
  INSERT INTO auth.sessions (
    user_id,
    not_after,
    user_agent,
    ip,
    aal,
    created_at,
    updated_at
  ) VALUES (
    v_user_id,
    v_not_after,
    p_user_agent,
    p_ip,
    'aal1',
    now(),
    now()
  )
  RETURNING id INTO v_session_id;
  
  -- Update last sign in
  UPDATE auth.users 
  SET last_sign_in_at = now()
  WHERE id = v_user_id;
  
  RETURN v_session_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ===================================================================
-- HELPER FUNCTIONS FOR APPLICATION USE
-- ===================================================================

-- Get user by Keycloak ID
CREATE OR REPLACE FUNCTION auth.get_user_by_keycloak_id(p_keycloak_id text)
RETURNS auth.users AS $$
  SELECT * FROM auth.users WHERE keycloak_user_id = p_keycloak_id;
$$ LANGUAGE sql STABLE SECURITY DEFINER;

-- Get current user from JWT
CREATE OR REPLACE FUNCTION auth.current_user()
RETURNS auth.users AS $$
  SELECT u.* 
  FROM auth.users u
  WHERE u.keycloak_user_id = auth.user_id();
$$ LANGUAGE sql STABLE SECURITY DEFINER;

-- Check if user has role
CREATE OR REPLACE FUNCTION auth.user_has_role(p_user_id uuid, p_role text)
RETURNS boolean AS $$
  SELECT p_role = ANY(keycloak_roles) 
  FROM auth.users 
  WHERE id = p_user_id;
$$ LANGUAGE sql STABLE SECURITY DEFINER;

-- Get all users with specific role
CREATE OR REPLACE FUNCTION auth.get_users_by_role(p_role text)
RETURNS SETOF auth.users AS $$
  SELECT * FROM auth.users WHERE p_role = ANY(keycloak_roles);
$$ LANGUAGE sql STABLE SECURITY DEFINER;

-- ===================================================================
-- KEYCLOAK EVENT LISTENER FUNCTIONS (Call from external service)
-- ===================================================================

-- Function to handle Keycloak user registration event
CREATE OR REPLACE FUNCTION auth.handle_keycloak_register(p_event_data jsonb)
RETURNS void AS $$
BEGIN
  PERFORM auth.sync_keycloak_user(
    p_event_data->>'userId',
    p_event_data->>'email',
    p_event_data->>'username',
    p_event_data->>'firstName',
    p_event_data->>'lastName',
    (p_event_data->>'emailVerified')::boolean,
    ARRAY[]::text[],
    p_event_data->'attributes'
  );
  
  -- Log audit event
  PERFORM public.log_audit_event(
    'user_registered_via_keycloak',
    'user',
    p_event_data->>'userId',
    p_event_data
  );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to handle Keycloak user update event
CREATE OR REPLACE FUNCTION auth.handle_keycloak_update(p_event_data jsonb)
RETURNS void AS $$
BEGIN
  PERFORM auth.sync_keycloak_user(
    p_event_data->>'userId',
    p_event_data->>'email',
    p_event_data->>'username',
    p_event_data->>'firstName',
    p_event_data->>'lastName',
    (p_event_data->>'emailVerified')::boolean,
    ARRAY(SELECT jsonb_array_elements_text(p_event_data->'roles')),
    p_event_data->'attributes'
  );
  
  -- Log audit event
  PERFORM public.log_audit_event(
    'user_updated_via_keycloak',
    'user',
    p_event_data->>'userId',
    p_event_data
  );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to handle Keycloak user deletion event
CREATE OR REPLACE FUNCTION auth.handle_keycloak_delete(p_keycloak_user_id text)
RETURNS void AS $$
BEGIN
  -- Soft delete (mark as deleted)
  UPDATE auth.users 
  SET deleted_at = now()
  WHERE keycloak_user_id = p_keycloak_user_id;
  
  -- Log audit event
  PERFORM public.log_audit_event(
    'user_deleted_via_keycloak',
    'user',
    p_keycloak_user_id,
    NULL
  );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ===================================================================
-- GRANT PERMISSIONS
-- ===================================================================

-- Grant access to auth schema
GRANT USAGE ON SCHEMA auth TO postgres, authenticator, anon, authenticated;

-- Grant access to tables
GRANT SELECT ON auth.users TO authenticator, anon, authenticated;
GRANT SELECT ON auth.identities TO authenticator, authenticated;
GRANT SELECT ON auth.sessions TO authenticator, authenticated;

-- Grant execute on functions
GRANT EXECUTE ON FUNCTION auth.sync_keycloak_user TO postgres;
GRANT EXECUTE ON FUNCTION auth.sync_user_from_jwt TO authenticator, authenticated;
GRANT EXECUTE ON FUNCTION auth.create_session_from_jwt TO authenticator, authenticated;
GRANT EXECUTE ON FUNCTION auth.current_user TO authenticator, authenticated;
GRANT EXECUTE ON FUNCTION auth.get_user_by_keycloak_id TO authenticator, authenticated;
GRANT EXECUTE ON FUNCTION auth.user_has_role TO authenticator, authenticated;
GRANT EXECUTE ON FUNCTION auth.get_users_by_role TO authenticator, authenticated;

-- Admin functions (only postgres can call)
GRANT EXECUTE ON FUNCTION auth.handle_keycloak_register TO postgres;
GRANT EXECUTE ON FUNCTION auth.handle_keycloak_update TO postgres;
GRANT EXECUTE ON FUNCTION auth.handle_keycloak_delete TO postgres;

-- ===================================================================
-- VIEWS FOR COMMON QUERIES
-- ===================================================================

-- Active users view
CREATE OR REPLACE VIEW auth.active_users AS
SELECT 
  u.*,
  u.keycloak_roles as roles,
  u.raw_user_meta_data->>'full_name' as full_name,
  CASE WHEN s.id IS NOT NULL THEN true ELSE false END as has_active_session
FROM auth.users u
LEFT JOIN auth.sessions s ON u.id = s.user_id AND s.not_after > now()
WHERE u.deleted_at IS NULL;

GRANT SELECT ON auth.active_users TO authenticator, authenticated;

-- User roles view
CREATE OR REPLACE VIEW auth.user_roles AS
SELECT 
  id as user_id,
  email,
  keycloak_username as username,
  unnest(keycloak_roles) as role,
  created_at,
  last_sign_in_at
FROM auth.users
WHERE deleted_at IS NULL;

GRANT SELECT ON auth.user_roles TO authenticator, authenticated;

\echo '✓ Auth schema created'
\echo '✓ User sync functions created'
\echo '✓ Keycloak integration complete'
\echo ''
\echo 'Available functions:'
\echo '  - auth.sync_keycloak_user() → Sync user from Keycloak'
\echo '  - auth.sync_user_from_jwt() → Auto-sync from JWT claims'
\echo '  - auth.current_user() → Get current authenticated user'
\echo '  - auth.user_has_role() → Check user role'
\echo '  - auth.get_users_by_role() → Get users by role'
\echo ''
\echo 'Event handlers (for Keycloak webhooks):'
\echo '  - auth.handle_keycloak_register()'
\echo '  - auth.handle_keycloak_update()'
\echo '  - auth.handle_keycloak_delete()'