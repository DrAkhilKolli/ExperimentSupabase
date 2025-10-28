-- Supabase App Database Schema
-- Tables for CliniDeskUI application data (preferences, widgets, pages, files)

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create app schema
CREATE SCHEMA IF NOT EXISTS app;
GRANT USAGE ON SCHEMA app TO postgres, anon, authenticated, service_role;

-- User Preferences Table
CREATE TABLE app.user_preferences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    theme TEXT DEFAULT 'light',
    language TEXT DEFAULT 'en',
    timezone TEXT DEFAULT 'America/New_York',
    dashboard_layout JSONB DEFAULT '{"columns": 3, "widgets": []}'::jsonb,
    notification_settings JSONB DEFAULT '{"email": true, "push": false, "sms": false}'::jsonb,
    accessibility_settings JSONB DEFAULT '{"fontSize": "medium", "contrast": "normal"}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, tenant_id)
);

CREATE INDEX idx_user_prefs_user_id ON app.user_preferences(user_id);
CREATE INDEX idx_user_prefs_tenant_id ON app.user_preferences(tenant_id);

-- Custom Pages Table
CREATE TABLE app.custom_pages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    name TEXT NOT NULL,
    slug TEXT NOT NULL,
    description TEXT,
    layout JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_public BOOLEAN DEFAULT false,
    is_default BOOLEAN DEFAULT false,
    order_index INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, tenant_id, slug)
);

CREATE INDEX idx_custom_pages_user_id ON app.custom_pages(user_id);
CREATE INDEX idx_custom_pages_tenant_id ON app.custom_pages(tenant_id);
CREATE INDEX idx_custom_pages_slug ON app.custom_pages(slug);

-- Widgets Table
CREATE TABLE app.widgets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    page_id UUID REFERENCES app.custom_pages(id) ON DELETE CASCADE,
    widget_type TEXT NOT NULL,
    title TEXT NOT NULL,
    configuration JSONB NOT NULL DEFAULT '{}'::jsonb,
    position JSONB NOT NULL DEFAULT '{"x": 0, "y": 0, "w": 4, "h": 4}'::jsonb,
    is_visible BOOLEAN DEFAULT true,
    refresh_interval INTEGER, -- seconds
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_widgets_user_id ON app.widgets(user_id);
CREATE INDEX idx_widgets_tenant_id ON app.widgets(tenant_id);
CREATE INDEX idx_widgets_page_id ON app.widgets(page_id);
CREATE INDEX idx_widgets_type ON app.widgets(widget_type);

-- Files Metadata Table
CREATE TABLE app.files (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id TEXT NOT NULL,
    owner_id TEXT NOT NULL,
    filename TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size BIGINT NOT NULL,
    s3_key TEXT NOT NULL UNIQUE,
    access_policy TEXT NOT NULL DEFAULT 'private', -- private, public, shared
    shared_with TEXT[] DEFAULT '{}',
    tags TEXT[] DEFAULT '{}',
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CHECK (access_policy IN ('private', 'public', 'shared'))
);

CREATE INDEX idx_files_tenant_id ON app.files(tenant_id);
CREATE INDEX idx_files_owner_id ON app.files(owner_id);
CREATE INDEX idx_files_s3_key ON app.files(s3_key);
CREATE INDEX idx_files_tags ON app.files USING GIN(tags);

-- Agent Conversations Table
CREATE TABLE app.agent_conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id TEXT NOT NULL UNIQUE,
    user_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    agent_type TEXT NOT NULL,
    title TEXT,
    messages JSONB NOT NULL DEFAULT '[]'::jsonb,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_agent_conv_session_id ON app.agent_conversations(session_id);
CREATE INDEX idx_agent_conv_user_id ON app.agent_conversations(user_id);
CREATE INDEX idx_agent_conv_tenant_id ON app.agent_conversations(tenant_id);
CREATE INDEX idx_agent_conv_agent_type ON app.agent_conversations(agent_type);

-- Shared Links Table (for file sharing)
CREATE TABLE app.shared_links (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID NOT NULL REFERENCES app.files(id) ON DELETE CASCADE,
    created_by TEXT NOT NULL,
    token TEXT NOT NULL UNIQUE DEFAULT encode(gen_random_bytes(32), 'base64'),
    expires_at TIMESTAMPTZ,
    max_downloads INTEGER,
    download_count INTEGER DEFAULT 0,
    password_hash TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_shared_links_file_id ON app.shared_links(file_id);
CREATE INDEX idx_shared_links_token ON app.shared_links(token);
CREATE INDEX idx_shared_links_expires_at ON app.shared_links(expires_at);

-- Row Level Security Policies
ALTER TABLE app.user_preferences ENABLE ROW LEVEL SECURITY;
ALTER TABLE app.custom_pages ENABLE ROW LEVEL SECURITY;
ALTER TABLE app.widgets ENABLE ROW LEVEL SECURITY;
ALTER TABLE app.files ENABLE ROW LEVEL SECURITY;
ALTER TABLE app.agent_conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE app.shared_links ENABLE ROW LEVEL SECURITY;

-- Helper functions for RLS
CREATE OR REPLACE FUNCTION app.current_user_id()
RETURNS TEXT AS $$
    SELECT COALESCE(
        current_setting('request.jwt.claim.sub', true),
        current_setting('request.jwt.claims', true)::json->>'sub'
    );
$$ LANGUAGE SQL STABLE;

CREATE OR REPLACE FUNCTION app.current_tenant_id()
RETURNS TEXT AS $$
    SELECT COALESCE(
        current_setting('request.jwt.claim.tenant', true),
        current_setting('request.jwt.claims', true)::json->>'tenant',
        current_setting('app.current_tenant', true)
    );
$$ LANGUAGE SQL STABLE;

-- User Preferences Policies
CREATE POLICY user_prefs_select ON app.user_preferences
    FOR SELECT USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY user_prefs_insert ON app.user_preferences
    FOR INSERT WITH CHECK (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY user_prefs_update ON app.user_preferences
    FOR UPDATE USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY user_prefs_delete ON app.user_preferences
    FOR DELETE USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

-- Custom Pages Policies (similar pattern)
CREATE POLICY custom_pages_select ON app.custom_pages
    FOR SELECT USING (
        (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id()) 
        OR is_public
    );

CREATE POLICY custom_pages_insert ON app.custom_pages
    FOR INSERT WITH CHECK (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY custom_pages_update ON app.custom_pages
    FOR UPDATE USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY custom_pages_delete ON app.custom_pages
    FOR DELETE USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

-- Widgets Policies
CREATE POLICY widgets_select ON app.widgets
    FOR SELECT USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY widgets_insert ON app.widgets
    FOR INSERT WITH CHECK (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY widgets_update ON app.widgets
    FOR UPDATE USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY widgets_delete ON app.widgets
    FOR DELETE USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

-- Files Policies
CREATE POLICY files_select ON app.files
    FOR SELECT USING (
        tenant_id = app.current_tenant_id() AND (
            owner_id = app.current_user_id() 
            OR access_policy = 'public'
            OR app.current_user_id() = ANY(shared_with)
        )
    );

CREATE POLICY files_insert ON app.files
    FOR INSERT WITH CHECK (owner_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY files_update ON app.files
    FOR UPDATE USING (owner_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY files_delete ON app.files
    FOR DELETE USING (owner_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

-- Agent Conversations Policies
CREATE POLICY agent_conv_select ON app.agent_conversations
    FOR SELECT USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY agent_conv_insert ON app.agent_conversations
    FOR INSERT WITH CHECK (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY agent_conv_update ON app.agent_conversations
    FOR UPDATE USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

CREATE POLICY agent_conv_delete ON app.agent_conversations
    FOR DELETE USING (user_id = app.current_user_id() AND tenant_id = app.current_tenant_id());

-- Shared Links Policies (owner can manage, anyone with token can access)
CREATE POLICY shared_links_select ON app.shared_links
    FOR SELECT USING (created_by = app.current_user_id() OR is_active);

CREATE POLICY shared_links_insert ON app.shared_links
    FOR INSERT WITH CHECK (created_by = app.current_user_id());

CREATE POLICY shared_links_delete ON app.shared_links
    FOR DELETE USING (created_by = app.current_user_id());

-- Grant permissions
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA app TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA app TO authenticated;

-- Comments
COMMENT ON TABLE app.user_preferences IS 'User-specific settings and preferences';
COMMENT ON TABLE app.custom_pages IS 'Custom dashboard pages configured by users';
COMMENT ON TABLE app.widgets IS 'Dashboard widgets with configuration and positioning';
COMMENT ON TABLE app.files IS 'File metadata for S3-stored documents';
COMMENT ON TABLE app.agent_conversations IS 'AI agent conversation history';
COMMENT ON TABLE app.shared_links IS 'Shared file access links with expiration';
