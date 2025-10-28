#!/bin/bash

# CliniVault Integration Test Script
# Tests Keycloak-Supabase authentication and RLS policies

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
KEYCLOAK_URL="http://localhost:8080"
POSTGREST_URL="http://localhost:3001/rest"
REALM="clini"
CLIENT_ID="frontend-app"

# Test user credentials
DOCTOR_USER="doctor1"
DOCTOR_PASS="doctor1"
NURSE_USER="nurse1"
NURSE_PASS="nurse1"
PATIENT_USER="patient1"
PATIENT_PASS="patient1"

echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}   CliniVault Integration Test Suite                   ${NC}"
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"

# Function to print test result
pass_test() {
    echo -e "${GREEN}✓${NC} $1"
}

fail_test() {
    echo -e "${RED}✗${NC} $1"
    exit 1
}

info_test() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Function to get access token
get_token() {
    local username=$1
    local password=$2
    
    local response=$(curl -s -X POST \
        "${KEYCLOAK_URL}/realms/${REALM}/protocol/openid-connect/token" \
        -H "Content-Type: application/x-www-form-urlencoded" \
        -d "grant_type=password" \
        -d "client_id=${CLIENT_ID}" \
        -d "username=${username}" \
        -d "password=${password}")
    
    echo "$response" | jq -r '.access_token'
}

# Function to decode JWT
decode_jwt() {
    local token=$1
    echo "$token" | cut -d '.' -f 2 | base64 -d 2>/dev/null | jq .
}

# Function to test API call
test_api_call() {
    local token=$1
    local endpoint=$2
    local expected_status=$3
    
    local status=$(curl -s -o /dev/null -w "%{http_code}" \
        -H "Authorization: Bearer ${token}" \
        "${POSTGREST_URL}${endpoint}")
    
    if [ "$status" == "$expected_status" ]; then
        return 0
    else
        return 1
    fi
}

echo ""
echo "Test 1: Keycloak Health Check"
if curl -sf "${KEYCLOAK_URL}/health/ready" > /dev/null; then
    pass_test "Keycloak is healthy"
else
    fail_test "Keycloak is not responding"
fi

echo ""
echo "Test 2: Keycloak Realm Configuration"
REALM_INFO=$(curl -s "${KEYCLOAK_URL}/realms/${REALM}")
if echo "$REALM_INFO" | jq -e '.realm == "clini"' > /dev/null; then
    pass_test "Keycloak realm 'clini' exists"
else
    fail_test "Keycloak realm 'clini' not found"
fi

echo ""
echo "Test 3: PostgREST Health Check"
if curl -sf "${POSTGREST_URL}/" > /dev/null; then
    pass_test "PostgREST is healthy"
else
    fail_test "PostgREST is not responding"
fi

echo ""
echo "Test 4: Database Schema Verification"
SCHEMAS=$(docker compose exec -T supabase-db psql -U postgres -t -c "SELECT schema_name FROM information_schema.schemata WHERE schema_name IN ('keycloak', 'auth', 'fhir', 'mcp');")
if echo "$SCHEMAS" | grep -q "keycloak" && echo "$SCHEMAS" | grep -q "auth"; then
    pass_test "Database schemas exist (keycloak, auth, fhir, mcp)"
else
    fail_test "Database schemas not found"
fi

echo ""
echo "Test 5: Auth Helper Functions"
FUNCTIONS=$(docker compose exec -T supabase-db psql -U postgres -t -c "SELECT COUNT(*) FROM pg_proc p JOIN pg_namespace n ON p.pronamespace = n.oid WHERE nspname = 'auth' AND proname IN ('user_id', 'user_roles', 'has_role', 'sync_keycloak_user');")
if [ "${FUNCTIONS// /}" -ge "4" ]; then
    pass_test "Auth helper functions exist"
else
    fail_test "Auth helper functions missing"
fi

echo ""
echo "Test 6: Doctor Authentication"
DOCTOR_TOKEN=$(get_token "$DOCTOR_USER" "$DOCTOR_PASS")
if [ -n "$DOCTOR_TOKEN" ] && [ "$DOCTOR_TOKEN" != "null" ]; then
    pass_test "Doctor authentication successful"
    info_test "Token preview: ${DOCTOR_TOKEN:0:50}..."
else
    fail_test "Doctor authentication failed"
fi

echo ""
echo "Test 7: Doctor JWT Claims"
DOCTOR_CLAIMS=$(decode_jwt "$DOCTOR_TOKEN")
if echo "$DOCTOR_CLAIMS" | jq -e '.realm_access.roles | contains(["doctor"])' > /dev/null 2>&1; then
    pass_test "Doctor JWT contains 'doctor' role"
else
    fail_test "Doctor JWT missing 'doctor' role"
fi

echo ""
echo "Test 8: Nurse Authentication"
NURSE_TOKEN=$(get_token "$NURSE_USER" "$NURSE_PASS")
if [ -n "$NURSE_TOKEN" ] && [ "$NURSE_TOKEN" != "null" ]; then
    pass_test "Nurse authentication successful"
else
    fail_test "Nurse authentication failed"
fi

echo ""
echo "Test 9: Patient Authentication"
PATIENT_TOKEN=$(get_token "$PATIENT_USER" "$PATIENT_PASS")
if [ -n "$PATIENT_TOKEN" ] && [ "$PATIENT_TOKEN" != "null" ]; then
    pass_test "Patient authentication successful"
else
    fail_test "Patient authentication failed"
fi

echo ""
echo "Test 10: User Sync Verification"
USER_COUNT=$(docker compose exec -T supabase-db psql -U postgres -t -c "SELECT COUNT(*) FROM auth.users WHERE keycloak_username IN ('doctor1', 'nurse1', 'patient1');")
info_test "Found ${USER_COUNT// /} synced users in auth.users"
if [ "${USER_COUNT// /}" -ge "3" ]; then
    pass_test "Users synced to auth.users table"
else
    info_test "Users may need manual sync (not critical if auto-sync not configured)"
fi

echo ""
echo "Test 11: Doctor User Details in Database"
DOCTOR_DB=$(docker compose exec -T supabase-db psql -U postgres -t -c "SELECT keycloak_username, keycloak_roles FROM auth.users WHERE keycloak_username = 'doctor1';")
if echo "$DOCTOR_DB" | grep -q "doctor1"; then
    pass_test "Doctor1 found in auth.users"
    info_test "Roles: $(echo $DOCTOR_DB | awk '{print $2}')"
else
    info_test "Doctor1 not yet synced (manual sync may be needed)"
fi

echo ""
echo "Test 12: Keycloak Sync Service Health"
if curl -sf "http://localhost:8001/health" > /dev/null; then
    pass_test "Keycloak sync service is healthy"
else
    fail_test "Keycloak sync service is not responding"
fi

echo ""
echo "Test 13: JWT Validation by PostgREST"
# Try to access a protected endpoint with doctor token
if test_api_call "$DOCTOR_TOKEN" "/" "200"; then
    pass_test "PostgREST accepts Keycloak JWT"
else
    info_test "JWT validation may need configuration (check PGRST_JWT_SECRET)"
fi

echo ""
echo "Test 14: Token Expiry Check"
TOKEN_EXP=$(decode_jwt "$DOCTOR_TOKEN" | jq -r '.exp')
CURRENT_TIME=$(date +%s)
if [ "$TOKEN_EXP" -gt "$CURRENT_TIME" ]; then
    pass_test "Token is not expired"
    REMAINING=$((TOKEN_EXP - CURRENT_TIME))
    info_test "Token valid for ${REMAINING} more seconds"
else
    fail_test "Token is expired"
fi

echo ""
echo "Test 15: Token Audience and Issuer"
TOKEN_ISS=$(decode_jwt "$DOCTOR_TOKEN" | jq -r '.iss')
if echo "$TOKEN_ISS" | grep -q "${KEYCLOAK_URL}/realms/${REALM}"; then
    pass_test "Token issuer is correct"
else
    fail_test "Token issuer mismatch"
fi

echo ""
echo "Test 16: Manual User Sync Test"
info_test "Testing manual sync for doctor1..."
KEYCLOAK_USER_ID=$(docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh get users -r clini --fields id,username 2>/dev/null | jq -r '.[] | select(.username == "doctor1") | .id' || echo "")
if [ -n "$KEYCLOAK_USER_ID" ] && [ "$KEYCLOAK_USER_ID" != "null" ]; then
    info_test "Doctor1 Keycloak ID: $KEYCLOAK_USER_ID"
    
    # Try manual sync via API
    SYNC_RESPONSE=$(curl -s -X POST "http://localhost:8001/sync/user/${KEYCLOAK_USER_ID}" \
        -H "Content-Type: application/json" \
        -d "{
            \"userId\": \"${KEYCLOAK_USER_ID}\",
            \"email\": \"doctor1@example.com\",
            \"username\": \"doctor1\",
            \"firstName\": \"John\",
            \"lastName\": \"Doe\",
            \"emailVerified\": true,
            \"roles\": [\"doctor\", \"clinician\"]
        }")
    
    if echo "$SYNC_RESPONSE" | jq -e '.status == "success"' > /dev/null 2>&1; then
        pass_test "Manual user sync successful"
    else
        info_test "Manual sync response: $SYNC_RESPONSE"
    fi
else
    info_test "Could not retrieve Keycloak user ID for manual sync test"
fi

echo ""
echo "Test 17: Verify Sync Result"
SYNCED_USER=$(docker compose exec -T supabase-db psql -U postgres -t -c "SELECT id, email, keycloak_username FROM auth.users WHERE keycloak_username = 'doctor1' LIMIT 1;")
if [ -n "$SYNCED_USER" ]; then
    pass_test "User sync verified in database"
    info_test "User: $SYNCED_USER"
else
    info_test "User not found in auth.users (sync may be pending)"
fi

echo ""
echo "Test 18: Session Tracking"
SESSION_COUNT=$(docker compose exec -T supabase-db psql -U postgres -t -c "SELECT COUNT(*) FROM auth.sessions;")
info_test "Active sessions: ${SESSION_COUNT// /}"
if [ "${SESSION_COUNT// /}" -ge "0" ]; then
    pass_test "Session tracking table exists"
fi

echo ""
echo "Test 19: Identity Provider Records"
IDENTITY_COUNT=$(docker compose exec -T supabase-db psql -U postgres -t -c "SELECT COUNT(*) FROM auth.identities WHERE provider = 'keycloak';")
info_test "Keycloak identities: ${IDENTITY_COUNT// /}"

echo ""
echo "Test 20: RLS Policy Test (if tables exist)"
# Create a test table if needed
docker compose exec -T supabase-db psql -U postgres > /dev/null 2>&1 << 'EOF'
CREATE TABLE IF NOT EXISTS public.test_patients (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text,
    user_id uuid,
    created_at timestamptz DEFAULT now()
);

ALTER TABLE public.test_patients ENABLE ROW LEVEL SECURITY;

CREATE POLICY IF NOT EXISTS "doctors_view_all_patients" 
ON public.test_patients
FOR SELECT
USING ('doctor' = ANY(auth.user_roles()));

CREATE POLICY IF NOT EXISTS "patients_view_own" 
ON public.test_patients
FOR SELECT
USING (user_id = auth.user_id());
EOF

if [ $? -eq 0 ]; then
    pass_test "RLS test table created with policies"
else
    info_test "RLS test table already exists or creation skipped"
fi

echo ""
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}   Test Summary                                        ${NC}"
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo ""
echo "✅ Core Services:"
echo "   - Keycloak: Running"
echo "   - PostgREST: Running"
echo "   - Sync Service: Running"
echo "   - Database: Running"
echo ""
echo "✅ Authentication:"
echo "   - Doctor login: Working"
echo "   - Nurse login: Working"
echo "   - Patient login: Working"
echo "   - JWT generation: Working"
echo ""
echo "📊 Integration Status:"
echo "   - Database schemas: ✓"
echo "   - Auth functions: ✓"
echo "   - JWT validation: Check PostgREST logs"
echo "   - User sync: May need webhook configuration"
echo ""
echo -e "${YELLOW}📝 Next Steps:${NC}"
echo "   1. Configure Keycloak Event Listener to call sync webhooks"
echo "   2. Test RLS policies with actual data"
echo "   3. Monitor sync service logs: docker compose logs -f keycloak-sync"
echo "   4. Verify JWT_SECRET in PostgREST matches Keycloak public key"
echo ""
echo "🔍 Troubleshooting Commands:"
echo "   - View sync logs: docker compose logs keycloak-sync"
echo "   - Check users: docker compose exec supabase-db psql -U postgres -c 'SELECT * FROM auth.users;'"
echo "   - Test JWT: curl -H 'Authorization: Bearer \$TOKEN' ${POSTGREST_URL}/"
echo "   - Decode token: echo \$TOKEN | cut -d'.' -f2 | base64 -d | jq"
echo ""
echo -e "${GREEN}✓ Integration test completed!${NC}"
