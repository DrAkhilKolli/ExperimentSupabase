-- PostgREST Authenticator Role Setup
-- This script creates the roles needed for PostgREST to work with Keycloak JWTs

-- ===================================================================
-- CREATE ROLES FOR POSTGREST
-- ===================================================================

-- Authenticator role: Used by PostgREST to connect to the database
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'authenticator') THEN

      CREATE ROLE authenticator WITH LOGIN PASSWORD 'authenticator_password';
   END IF;
END
$do$;

-- Anonymous role: For unauthenticated requests
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'anon') THEN

      CREATE ROLE anon NOLOGIN;
   END IF;
END
$do$;

-- Authenticated role: For authenticated requests (Keycloak JWTs)
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'authenticated') THEN

      CREATE ROLE authenticated NOLOGIN;
   END IF;
END
$do$;

-- ===================================================================
-- GRANT PERMISSIONS
-- ===================================================================

-- Authenticator can switch to these roles
GRANT anon TO authenticator;
GRANT authenticated TO authenticator;

-- Grant usage on public schema
GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT USAGE ON SCHEMA auth TO anon, authenticated;

-- Grant select/insert/update/delete on public tables to authenticated users
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO authenticated;

-- Set default privileges for future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO authenticated;

ALTER DEFAULT PRIVILEGES IN SCHEMA public 
GRANT USAGE, SELECT ON SEQUENCES TO authenticated;

-- Anon role can only read public data (customize as needed)
GRANT SELECT ON ALL TABLES IN SCHEMA public TO anon;

-- Grant execute on auth functions
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA auth TO anon, authenticated;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO anon, authenticated;

-- ===================================================================
-- HELPER FUNCTION FOR USER INFO
-- ===================================================================

CREATE OR REPLACE FUNCTION public.get_current_user_info()
RETURNS json AS $$
  SELECT json_build_object(
    'user_id', auth.user_id(),
    'email', auth.user_email(),
    'username', auth.username(),
    'roles', auth.user_roles(),
    'fhir_patient_id', auth.fhir_patient_id()
  );
$$ LANGUAGE sql STABLE SECURITY DEFINER;

GRANT EXECUTE ON FUNCTION public.get_current_user_info TO anon, authenticated;

\echo '✓ PostgREST roles created'
\echo '✓ Authenticator: authenticator / authenticator_password'
\echo '✓ Anonymous role: anon'
\echo '✓ Authenticated role: authenticated'