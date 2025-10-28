-- Supabase App Database Initialization
-- Application data, profiles, features, and AI capabilities

-- Create schemas
CREATE SCHEMA IF NOT EXISTS profiles;
CREATE SCHEMA IF NOT EXISTS features;
CREATE SCHEMA IF NOT EXISTS ai;
CREATE SCHEMA IF NOT EXISTS mcp;

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "vector";  -- For AI embeddings
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For fuzzy text search

-- Create authenticator role for PostgREST
CREATE ROLE authenticator NOINHERIT LOGIN PASSWORD 'app_auth_pass';

-- Create anon and authenticated roles
CREATE ROLE anon NOLOGIN;
CREATE ROLE authenticated NOLOGIN;
GRANT anon, authenticated TO authenticator;

-- Grant schema access
GRANT USAGE ON SCHEMA profiles, features, ai, mcp, public TO anon, authenticated;
GRANT ALL ON SCHEMA profiles, features, ai, mcp TO authenticated;

-- ============================================================================
-- Auth Helper Functions (JWT extraction)
-- ============================================================================

CREATE OR REPLACE FUNCTION public.user_id()
RETURNS TEXT AS $$
  SELECT COALESCE(
    current_setting('request.jwt.claim.sub', true),
    ''
  )::text;
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE FUNCTION public.user_email()
RETURNS TEXT AS $$
  SELECT COALESCE(
    current_setting('request.jwt.claim.email', true),
    ''
  )::text;
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE FUNCTION public.user_roles()
RETURNS TEXT[] AS $$
  SELECT COALESCE(
    (current_setting('request.jwt.claim.realm_access', true)::jsonb->>'roles')::text[],
    '{}'::text[]
  );
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE FUNCTION public.has_role(role_name TEXT)
RETURNS BOOLEAN AS $$
  SELECT role_name = ANY(public.user_roles());
$$ LANGUAGE SQL STABLE;

-- ============================================================================
-- User Profiles (Synced from Keycloak)
-- ============================================================================

CREATE TABLE profiles.users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    keycloak_user_id TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE,
    first_name TEXT,
    last_name TEXT,
    full_name TEXT GENERATED ALWAYS AS (first_name || ' ' || last_name) STORED,
    avatar_url TEXT,
    phone TEXT,
    roles TEXT[] DEFAULT '{}',
    preferences JSONB DEFAULT '{}',
    metadata JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT TRUE,
    email_verified BOOLEAN DEFAULT FALSE,
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_profiles_keycloak_id ON profiles.users(keycloak_user_id);
CREATE INDEX idx_profiles_email ON profiles.users(email);
CREATE INDEX idx_profiles_username ON profiles.users(username);
CREATE INDEX idx_profiles_roles_gin ON profiles.users USING GIN(roles);

-- User profile extensions
CREATE TABLE profiles.clinician_details (
    user_id UUID PRIMARY KEY REFERENCES profiles.users(id) ON DELETE CASCADE,
    license_number TEXT,
    license_state TEXT,
    specialty TEXT,
    subspecialty TEXT[],
    npi_number TEXT,
    dea_number TEXT,
    department TEXT,
    hospital_affiliations JSONB DEFAULT '[]',
    certifications JSONB DEFAULT '[]',
    credentials TEXT[],
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE profiles.patient_demographics (
    user_id UUID PRIMARY KEY REFERENCES profiles.users(id) ON DELETE CASCADE,
    fhir_patient_id TEXT,
    date_of_birth DATE,
    gender TEXT,
    ethnicity TEXT,
    race TEXT,
    preferred_language TEXT,
    emergency_contact JSONB,
    insurance_info JSONB DEFAULT '[]',
    primary_care_provider TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_patient_fhir_id ON profiles.patient_demographics(fhir_patient_id);

-- ============================================================================
-- Application Features
-- ============================================================================

-- Messages/Communication
CREATE TABLE features.messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    from_user_id UUID REFERENCES profiles.users(id),
    to_user_id UUID REFERENCES profiles.users(id),
    subject TEXT,
    body TEXT,
    is_read BOOLEAN DEFAULT FALSE,
    is_archived BOOLEAN DEFAULT FALSE,
    reply_to UUID REFERENCES features.messages(id),
    attachments JSONB DEFAULT '[]',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    read_at TIMESTAMPTZ
);

CREATE INDEX idx_messages_to_user ON features.messages(to_user_id, created_at DESC);
CREATE INDEX idx_messages_from_user ON features.messages(from_user_id, created_at DESC);
CREATE INDEX idx_messages_unread ON features.messages(to_user_id) WHERE is_read = FALSE;

-- Appointments
CREATE TABLE features.appointments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES profiles.users(id),
    clinician_id UUID REFERENCES profiles.users(id),
    appointment_type TEXT NOT NULL,
    status TEXT DEFAULT 'scheduled',  -- scheduled, confirmed, completed, cancelled
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ NOT NULL,
    location TEXT,
    notes TEXT,
    reminder_sent BOOLEAN DEFAULT FALSE,
    cancellation_reason TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_appointments_patient ON features.appointments(patient_id, start_time);
CREATE INDEX idx_appointments_clinician ON features.appointments(clinician_id, start_time);
CREATE INDEX idx_appointments_time ON features.appointments(start_time, end_time);

-- Notifications
CREATE TABLE features.notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES profiles.users(id),
    type TEXT NOT NULL,
    title TEXT NOT NULL,
    message TEXT,
    data JSONB DEFAULT '{}',
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ
);

CREATE INDEX idx_notifications_user ON features.notifications(user_id, created_at DESC);
CREATE INDEX idx_notifications_unread ON features.notifications(user_id) WHERE is_read = FALSE;

-- ============================================================================
-- AI Capabilities
-- ============================================================================

-- Vector embeddings for semantic search
CREATE TABLE ai.embeddings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_type TEXT NOT NULL,  -- 'document', 'note', 'message', etc.
    source_id UUID NOT NULL,
    content TEXT NOT NULL,
    embedding vector(1536),  -- OpenAI ada-002 dimension
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_embeddings_source ON ai.embeddings(source_type, source_id);
CREATE INDEX idx_embeddings_vector ON ai.embeddings USING ivfflat (embedding vector_cosine_ops);

-- AI conversation history
CREATE TABLE ai.conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES profiles.users(id),
    title TEXT,
    model TEXT NOT NULL,
    system_prompt TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE ai.messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    conversation_id UUID REFERENCES ai.conversations(id) ON DELETE CASCADE,
    role TEXT NOT NULL,  -- 'user', 'assistant', 'system'
    content TEXT NOT NULL,
    tokens_used INTEGER,
    model TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_ai_messages_conversation ON ai.messages(conversation_id, created_at);

-- AI-generated insights
CREATE TABLE ai.clinical_insights (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES profiles.users(id),
    insight_type TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    confidence_score NUMERIC(3, 2),
    data_sources JSONB DEFAULT '[]',
    reviewed_by UUID REFERENCES profiles.users(id),
    reviewed_at TIMESTAMPTZ,
    status TEXT DEFAULT 'pending',  -- pending, reviewed, actioned
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_clinical_insights_patient ON ai.clinical_insights(patient_id, created_at DESC);
CREATE INDEX idx_clinical_insights_status ON ai.clinical_insights(status);

-- ============================================================================
-- MCP (Model Context Protocol) Tables
-- ============================================================================

CREATE TABLE mcp.transformations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    description TEXT,
    source_format TEXT NOT NULL,
    target_format TEXT NOT NULL,
    transformation_logic JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_by UUID REFERENCES profiles.users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE mcp.execution_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    transformation_id UUID REFERENCES mcp.transformations(id),
    input_data JSONB,
    output_data JSONB,
    status TEXT NOT NULL,  -- success, failed, partial
    error_message TEXT,
    execution_time_ms INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_mcp_log_transformation ON mcp.execution_log(transformation_id, created_at DESC);

-- ============================================================================
-- Row Level Security
-- ============================================================================

ALTER TABLE profiles.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE profiles.clinician_details ENABLE ROW LEVEL SECURITY;
ALTER TABLE profiles.patient_demographics ENABLE ROW LEVEL SECURITY;
ALTER TABLE features.messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE features.appointments ENABLE ROW LEVEL SECURITY;
ALTER TABLE features.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai.conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai.clinical_insights ENABLE ROW LEVEL SECURITY;

-- Users can view their own profile
CREATE POLICY "users_view_own_profile"
ON profiles.users FOR SELECT
USING (keycloak_user_id = public.user_id());

-- Users can update their own profile
CREATE POLICY "users_update_own_profile"
ON profiles.users FOR UPDATE
USING (keycloak_user_id = public.user_id());

-- Clinicians can view other clinician profiles
CREATE POLICY "clinicians_view_clinicians"
ON profiles.users FOR SELECT
USING (
    public.has_role('doctor') OR public.has_role('nurse')
);

-- Messages: users can view their own messages
CREATE POLICY "users_view_own_messages"
ON features.messages FOR SELECT
USING (
    to_user_id IN (SELECT id FROM profiles.users WHERE keycloak_user_id = public.user_id())
    OR from_user_id IN (SELECT id FROM profiles.users WHERE keycloak_user_id = public.user_id())
);

-- Appointments: users can view their own appointments
CREATE POLICY "users_view_own_appointments"
ON features.appointments FOR SELECT
USING (
    patient_id IN (SELECT id FROM profiles.users WHERE keycloak_user_id = public.user_id())
    OR clinician_id IN (SELECT id FROM profiles.users WHERE keycloak_user_id = public.user_id())
);

-- Notifications: users see only their notifications
CREATE POLICY "users_view_own_notifications"
ON features.notifications FOR SELECT
USING (
    user_id IN (SELECT id FROM profiles.users WHERE keycloak_user_id = public.user_id())
);

-- AI conversations: users see only their conversations
CREATE POLICY "users_view_own_conversations"
ON ai.conversations FOR ALL
USING (
    user_id IN (SELECT id FROM profiles.users WHERE keycloak_user_id = public.user_id())
);

-- ============================================================================
-- Functions
-- ============================================================================

-- Function to get user profile from JWT
CREATE OR REPLACE FUNCTION public.current_user_profile()
RETURNS SETOF profiles.users AS $$
  SELECT * FROM profiles.users WHERE keycloak_user_id = public.user_id();
$$ LANGUAGE SQL STABLE;

-- Function to sync user from Keycloak
CREATE OR REPLACE FUNCTION profiles.sync_user_from_keycloak(
    p_keycloak_user_id TEXT,
    p_email TEXT,
    p_username TEXT,
    p_first_name TEXT,
    p_last_name TEXT,
    p_roles TEXT[]
) RETURNS UUID AS $$
DECLARE
    v_user_id UUID;
BEGIN
    INSERT INTO profiles.users (
        keycloak_user_id,
        email,
        username,
        first_name,
        last_name,
        roles,
        email_verified,
        is_active
    ) VALUES (
        p_keycloak_user_id,
        p_email,
        p_username,
        p_first_name,
        p_last_name,
        p_roles,
        TRUE,
        TRUE
    )
    ON CONFLICT (keycloak_user_id) DO UPDATE SET
        email = EXCLUDED.email,
        username = EXCLUDED.username,
        first_name = EXCLUDED.first_name,
        last_name = EXCLUDED.last_name,
        roles = EXCLUDED.roles,
        updated_at = NOW()
    RETURNING id INTO v_user_id;
    
    RETURN v_user_id;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- Grants
-- ============================================================================

GRANT SELECT ON ALL TABLES IN SCHEMA profiles TO authenticated;
GRANT SELECT ON ALL TABLES IN SCHEMA features TO authenticated;
GRANT SELECT ON ALL TABLES IN SCHEMA ai TO authenticated;
GRANT SELECT ON ALL TABLES IN SCHEMA mcp TO authenticated;

GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA profiles TO authenticated;
GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA features TO authenticated;
GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA ai TO authenticated;
GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA mcp TO authenticated;

GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA profiles TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA features TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA ai TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA mcp TO authenticated;

ALTER DEFAULT PRIVILEGES IN SCHEMA profiles GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA features GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA ai GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA mcp GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO authenticated;

-- Optimize for mixed workload
ALTER SYSTEM SET shared_buffers = '512MB';
ALTER SYSTEM SET effective_cache_size = '2GB';
ALTER SYSTEM SET work_mem = '8MB';

COMMENT ON SCHEMA profiles IS 'User profiles and demographics';
COMMENT ON SCHEMA features IS 'Application features (messages, appointments, notifications)';
COMMENT ON SCHEMA ai IS 'AI capabilities (embeddings, conversations, insights)';
COMMENT ON SCHEMA mcp IS 'Model Context Protocol transformations';
