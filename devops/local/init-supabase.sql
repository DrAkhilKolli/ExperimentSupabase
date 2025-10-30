-- Initialize CliniVault Platform Databases
-- Supabase PostgreSQL initialization script

-- Create Supabase Analytics database (Required for Studio)
CREATE DATABASE _supabase;
\c _supabase;
CREATE SCHEMA IF NOT EXISTS _analytics;
CREATE ROLE supabase_admin LOGIN PASSWORD 'devpassword123' CREATEDB SUPERUSER;
GRANT ALL ON SCHEMA _analytics TO supabase_admin;
GRANT ALL ON DATABASE _supabase TO supabase_admin;

-- Create Keycloak database and schema
\c postgres;
CREATE DATABASE keycloak;
\c keycloak;
CREATE SCHEMA IF NOT EXISTS keycloak;
GRANT ALL ON SCHEMA keycloak TO postgres;

-- Create FHIR database  
\c postgres;
CREATE DATABASE fhir;
\c fhir;
CREATE SCHEMA IF NOT EXISTS fhir_schema;
CREATE ROLE fhir_admin LOGIN PASSWORD 'devpassword123';
GRANT ALL ON SCHEMA fhir_schema TO fhir_admin;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create FHIR-MCP database
\c postgres;
CREATE DATABASE fhir_mcp;
\c fhir_mcp;
CREATE SCHEMA IF NOT EXISTS public;
CREATE ROLE fhir_mcp_user LOGIN PASSWORD 'devpassword123';
GRANT ALL ON SCHEMA public TO fhir_mcp_user;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create context_store table for FHIR-MCP
CREATE TABLE IF NOT EXISTS context_store (
    id SERIAL PRIMARY KEY,
    context_id VARCHAR(255) UNIQUE NOT NULL,
    context_data JSONB NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_context_id ON context_store(context_id);
CREATE INDEX IF NOT EXISTS idx_context_data ON context_store USING GIN (context_data);

GRANT ALL ON TABLE context_store TO fhir_mcp_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO fhir_mcp_user;

-- Switch to postgres database for Supabase setup
\c postgres;

-- Create Supabase schemas first (before bucket initialization)
CREATE SCHEMA IF NOT EXISTS storage;
CREATE SCHEMA IF NOT EXISTS auth;
CREATE SCHEMA IF NOT EXISTS realtime;
CREATE SCHEMA IF NOT EXISTS _analytics;

-- Create tenant schemas for multi-tenancy
CREATE SCHEMA IF NOT EXISTS tenant_a;
CREATE SCHEMA IF NOT EXISTS tenant_b;
CREATE SCHEMA IF NOT EXISTS shared;

-- Create Supabase required roles
CREATE ROLE anon NOLOGIN NOINHERIT;
CREATE ROLE authenticated NOLOGIN NOINHERIT;
CREATE ROLE service_role NOLOGIN NOINHERIT BYPASSRLS;
CREATE ROLE authenticator LOGIN PASSWORD 'devpassword123' NOINHERIT;
CREATE ROLE supabase_storage_admin LOGIN PASSWORD 'devpassword123' CREATEDB;
CREATE ROLE supabase_auth_admin LOGIN PASSWORD 'devpassword123' CREATEDB;

-- Grant permissions
GRANT anon TO authenticator;
GRANT authenticated TO authenticator;
GRANT service_role TO authenticator;

-- Grant permissions on schemas
GRANT ALL ON SCHEMA public TO postgres, anon, authenticated, service_role, authenticator;
GRANT USAGE ON SCHEMA public TO postgres, anon, authenticated, service_role, authenticator;
GRANT ALL ON SCHEMA auth TO supabase_auth_admin;
GRANT USAGE ON SCHEMA auth TO supabase_auth_admin;
GRANT ALL ON SCHEMA storage TO supabase_storage_admin, postgres;
GRANT USAGE ON SCHEMA storage TO supabase_storage_admin, postgres;

-- Grant table permissions
GRANT ALL ON ALL TABLES IN SCHEMA public TO authenticator, supabase_auth_admin, supabase_storage_admin;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO authenticator, supabase_auth_admin, supabase_storage_admin;
GRANT ALL ON ALL FUNCTIONS IN SCHEMA public TO authenticator, supabase_auth_admin, supabase_storage_admin;

-- Set default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO authenticator, supabase_auth_admin, supabase_storage_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO authenticator, supabase_auth_admin, supabase_storage_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON FUNCTIONS TO authenticator, supabase_auth_admin, supabase_storage_admin;

-- Ensure FHIR-MCP user has CREATEDB privilege
ALTER USER fhir_mcp_user WITH CREATEDB;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pgjwt";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
