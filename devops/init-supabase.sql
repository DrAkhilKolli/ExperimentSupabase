-- Initialize CliniVault Platform Databases
-- Supabase PostgreSQL initialization script

-- Create Keycloak database and schema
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
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    context_key VARCHAR(255) UNIQUE NOT NULL,
    context_data JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE,
    access_count INTEGER DEFAULT 0
);

CREATE INDEX idx_context_key ON context_store(context_key);
CREATE INDEX idx_expires_at ON context_store(expires_at);
CREATE INDEX idx_context_data ON context_store USING GIN(context_data);

GRANT ALL ON TABLE context_store TO fhir_mcp_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO fhir_mcp_user;

-- Switch to postgres database for Supabase setup
\c postgres;

-- Initialize storage schema and buckets
\i /docker-entrypoint-initdb.d/init-storage-buckets.sql

-- Create Supabase required roles
CREATE ROLE anon NOLOGIN NOINHERIT;
CREATE ROLE authenticated NOLOGIN NOINHERIT;
CREATE ROLE service_role NOLOGIN NOINHERIT BYPASSRLS;
CREATE ROLE authenticator LOGIN PASSWORD 'devpassword123' NOINHERIT;
CREATE ROLE supabase_storage_admin LOGIN PASSWORD 'devpassword123';
CREATE ROLE supabase_auth_admin LOGIN PASSWORD 'devpassword123';

-- Grant permissions
GRANT anon TO authenticator;
GRANT authenticated TO authenticator;
GRANT service_role TO authenticator;

-- Create Supabase schemas
CREATE SCHEMA IF NOT EXISTS auth;
CREATE SCHEMA IF NOT EXISTS storage;
CREATE SCHEMA IF NOT EXISTS realtime;
CREATE SCHEMA IF NOT EXISTS _analytics;

-- Create tenant schemas for multi-tenancy
CREATE SCHEMA IF NOT EXISTS tenant_a;
CREATE SCHEMA IF NOT EXISTS tenant_b;
CREATE SCHEMA IF NOT EXISTS shared;

-- Grant permissions on schemas
GRANT ALL ON SCHEMA public TO postgres, anon, authenticated, service_role;
GRANT ALL ON SCHEMA auth TO supabase_auth_admin;
GRANT ALL ON SCHEMA storage TO supabase_storage_admin;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pgjwt";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
