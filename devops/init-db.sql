-- CliniVault Database Setup
-- This script sets up schemas and users for Keycloak and FHIR services
-- Keycloak replaces Supabase Auth and uses Postgres for storage

-- ===================================================================
-- SCHEMA SETUP
-- ===================================================================

-- Schema for Keycloak (stores all Keycloak tables)
CREATE SCHEMA IF NOT EXISTS keycloak AUTHORIZATION postgres;

-- Schema for FHIR resources
CREATE SCHEMA IF NOT EXISTS fhir AUTHORIZATION postgres;

-- Schema for FHIR-MCP
CREATE SCHEMA IF NOT EXISTS mcp AUTHORIZATION postgres;

-- Auth schema for helper functions (Keycloak JWT integration)
CREATE SCHEMA IF NOT EXISTS auth AUTHORIZATION postgres;

-- ===================================================================
-- USER SETUP
-- ===================================================================

-- Keycloak DB user (full access to keycloak schema)
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'keycloak_user') THEN

      CREATE USER keycloak_user WITH PASSWORD 'secret';
   END IF;
END
$do$;

GRANT ALL PRIVILEGES ON SCHEMA keycloak TO keycloak_user;
GRANT CREATE ON SCHEMA keycloak TO keycloak_user;
ALTER ROLE keycloak_user SET search_path TO keycloak, public;

-- Grant keycloak_user ability to create tables and sequences
ALTER DEFAULT PRIVILEGES IN SCHEMA keycloak 
GRANT ALL ON TABLES TO keycloak_user;

ALTER DEFAULT PRIVILEGES IN SCHEMA keycloak 
GRANT ALL ON SEQUENCES TO keycloak_user;

-- FHIR DB user
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'fhir_user') THEN

      CREATE USER fhir_user WITH PASSWORD 'secret';
   END IF;
END
$do$;

GRANT USAGE, CREATE ON SCHEMA fhir TO fhir_user;
ALTER ROLE fhir_user SET search_path TO fhir, public;

-- MCP DB user
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'mcp_user') THEN

      CREATE USER mcp_user WITH PASSWORD 'secret';
   END IF;
END
$do$;

GRANT USAGE, CREATE ON SCHEMA mcp TO mcp_user;
ALTER ROLE mcp_user SET search_path TO mcp, public;

-- ===================================================================
-- KEYCLOAK JWT HELPER FUNCTIONS (Supabase PostgREST integration)
-- ===================================================================

-- Function to extract user ID from Keycloak JWT
CREATE OR REPLACE FUNCTION auth.user_id() 
RETURNS text AS $$
  SELECT NULLIF(current_setting('request.jwt.claim.sub', true), '')::text;
$$ LANGUAGE sql STABLE;

COMMENT ON FUNCTION auth.user_id() IS 
'Extracts the subject (user ID) from Keycloak JWT token';

-- Function to extract user email from Keycloak JWT
CREATE OR REPLACE FUNCTION auth.user_email() 
RETURNS text AS $$
  SELECT NULLIF(current_setting('request.jwt.claim.email', true), '')::text;
$$ LANGUAGE sql STABLE;

COMMENT ON FUNCTION auth.user_email() IS 
'Extracts the email from Keycloak JWT token';

-- Function to extract username from Keycloak JWT
CREATE OR REPLACE FUNCTION auth.username() 
RETURNS text AS $$
  SELECT NULLIF(current_setting('request.jwt.claim.preferred_username', true), '')::text;
$$ LANGUAGE sql STABLE;

-- Function to extract realm roles from Keycloak JWT
CREATE OR REPLACE FUNCTION auth.user_roles() 
RETURNS text[] AS $$
  SELECT 
    CASE 
      WHEN current_setting('request.jwt.claim.realm_access', true) IS NOT NULL
      THEN ARRAY(
        SELECT jsonb_array_elements_text(
          current_setting('request.jwt.claim.realm_access', true)::jsonb -> 'roles'
        )
      )
      ELSE ARRAY[]::text[]
    END;
$$ LANGUAGE sql STABLE;

COMMENT ON FUNCTION auth.user_roles() IS 
'Extracts realm roles array from Keycloak JWT token (e.g., [''doctor'', ''admin''])';

-- Function to check if user has a specific role
CREATE OR REPLACE FUNCTION auth.has_role(required_role text) 
RETURNS boolean AS $$
  SELECT required_role = ANY(auth.user_roles());
$$ LANGUAGE sql STABLE;

COMMENT ON FUNCTION auth.has_role(text) IS 
'Checks if current user has a specific role';

-- Function to check if user has any of the specified roles
CREATE OR REPLACE FUNCTION auth.has_any_role(required_roles text[]) 
RETURNS boolean AS $$
  SELECT EXISTS (
    SELECT 1 
    FROM unnest(required_roles) AS required_role
    WHERE required_role = ANY(auth.user_roles())
  );
$$ LANGUAGE sql STABLE;

COMMENT ON FUNCTION auth.has_any_role(text[]) IS 
'Checks if current user has any of the specified roles';

-- Function to extract FHIR patient ID from JWT
CREATE OR REPLACE FUNCTION auth.fhir_patient_id() 
RETURNS text AS $$
  SELECT NULLIF(current_setting('request.jwt.claim.fhir_patient', true), '')::text;
$$ LANGUAGE sql STABLE;

COMMENT ON FUNCTION auth.fhir_patient_id() IS 
'Extracts FHIR patient ID from Keycloak JWT token (SMART-on-FHIR)';

-- Function to get JWT issuer
CREATE OR REPLACE FUNCTION auth.jwt_issuer() 
RETURNS text AS $$
  SELECT NULLIF(current_setting('request.jwt.claim.iss', true), '')::text;
$$ LANGUAGE sql STABLE;

-- ===================================================================
-- GRANT PERMISSIONS
-- ===================================================================

-- Grant execute on auth functions to public (PostgREST will use these)
GRANT USAGE ON SCHEMA auth TO postgres, authenticator;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA auth TO postgres, authenticator;

-- Restrict access to public schema for service users
REVOKE ALL ON SCHEMA public FROM keycloak_user, fhir_user, mcp_user;
GRANT USAGE ON SCHEMA public TO keycloak_user, fhir_user, mcp_user;

-- ===================================================================
-- HELPER VIEWS
-- ===================================================================

-- View to inspect current JWT claims (for debugging)
CREATE OR REPLACE VIEW auth.current_jwt_claims AS
SELECT 
  auth.user_id() as user_id,
  auth.user_email() as email,
  auth.username() as username,
  auth.user_roles() as roles,
  auth.fhir_patient_id() as fhir_patient_id,
  auth.jwt_issuer() as issuer;

GRANT SELECT ON auth.current_jwt_claims TO postgres, authenticator;

-- ===================================================================
-- COMPLETION
-- ===================================================================

\echo '✓ Keycloak schema created'
\echo '✓ FHIR schema created'
\echo '✓ MCP schema created'
\echo '✓ Auth helper functions created'
\echo '✓ Database setup completed successfully'
\echo ''
\echo 'Available auth functions:'
\echo '  - auth.user_id() → user subject from JWT'
\echo '  - auth.user_email() → user email from JWT'
\echo '  - auth.user_roles() → array of realm roles'
\echo '  - auth.has_role(text) → check single role'
\echo '  - auth.has_any_role(text[]) → check multiple roles'
\echo '  - auth.fhir_patient_id() → FHIR patient ID'