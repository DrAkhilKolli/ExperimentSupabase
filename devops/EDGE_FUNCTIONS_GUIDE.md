# Edge Functions Testing Guide

## Step 5: Supabase Edge Functions - COMPLETED ✅

### Deployment Status
- **Supabase Edge Runtime**: v1.45.2 - Running on port 54321
- **Functions Proxy (Node.js)**: Available on port 54322 (currently stopped, use for testing alternative)

### Directory Structure (Correct for Supabase Edge Runtime)
```
functions/
├── _main/
│   └── index.ts          # Main router - handles incoming requests
├── check-fhir-access/
│   └── index.ts          # JWT validation and FHIR access checking
└── fhir-proxy/
    └── index.ts          # FHIR proxy with Keycloak authorization
```

### Key Points:
1. **`_main` directory is required** - This is the entry point for Supabase Edge Runtime
2. Each function has its own directory with `index.ts`
3. The Edge Runtime uses Deno with `serve()` function from `std@0.177.0/http/server.ts`
4. Command format: `start --main-service /home/deno/functions/_main -p 9000`

### Available Endpoints

#### 1. Health/Info Endpoint
```bash
curl http://localhost:54321/
```
**Response:**
```json
{
  "service": "CliniVault Edge Functions",
  "version": "1.0.0",
  "functions": [
    {
      "name": "check-fhir-access",
      "path": "/check-fhir-access",
      "description": "Validate Keycloak JWT and check FHIR access permissions"
    },
    {
      "name": "fhir-proxy",
      "path": "/fhir/*",
      "description": "Proxy FHIR requests with Keycloak authorization"
    }
  ]
}
```

#### 2. Check FHIR Access (Requires Keycloak JWT)
```bash
# Get Keycloak access token
TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser" \
  -d "password=Test123!" \
  -d "grant_type=password" \
  -d "client_id=supabase" \
  -d "client_secret=9YKi2oCDkmUceBVLywfikEPDM8IasO5q" \
  -d "scope=openid profile email patient/*.read patient/*.write" | jq -r '.access_token')

# Check FHIR access
curl -X POST http://localhost:54321/check-fhir-access \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "resourceType": "Patient",
    "operation": "read"
  }'
```

#### 3. FHIR Proxy (Requires Keycloak JWT)
```bash
# Get patient from FHIR server via Edge Function proxy
curl http://localhost:54321/fhir/Patient/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/fhir+json"
```

### Environment Variables
The Edge Runtime has access to:
- `JWT_SECRET`: super-secret-jwt-token-with-at-least-32-characters-long
- `KEYCLOAK_URL`: http://keycloak:8080/realms/clini
- `KEYCLOAK_REALM`: clini
- `FHIR_SERVER_URL`: http://fhir-server:8080/fhir
- `VERIFY_JWT`: true

### Docker Compose Configuration
```yaml
supabase-functions:
  image: supabase/edge-runtime:v1.45.2
  command:
    - "start"
    - "--main-service"
    - "/home/deno/functions/_main"
    - "-p"
    - "9000"
  volumes:
    - ./functions:/home/deno/functions:cached
  ports:
    - "54321:9000"
```

### HIPAA-Compliant Features
- ✅ JWT token validation with Keycloak
- ✅ Role-based access control (RBAC)
- ✅ SMART-on-FHIR scope enforcement
- ✅ Audit logging (in function code)
- ✅ Secure proxy to FHIR server
- ✅ Patient compartment enforcement

### Troubleshooting

**Issue**: Container kept showing help text and restarting
**Solution**: 
1. Created `_main` directory as the entry point
2. Used correct command format with array of strings
3. Specified port with `-p 9000` flag

**Issue**: "No such file or directory" error
**Solution**: 
- Edge Runtime expects specific directory structure
- Each function needs its own directory
- Main service must be in `_main` directory

### Next Steps
Now that Edge Functions are working:
- ✅ Step 1: Supabase Core
- ✅ Step 2: Keycloak  
- ✅ Step 3: FHIR Server with OAuth2
- ✅ Step 4: Supabase Auth with Keycloak
- ✅ Step 5: Edge Functions
- 🔲 Step 6: FHIR-MCP Server (Python)
- 🔲 Step 7: CliniDeskUI Frontend

### Logs
```bash
# View Edge Functions logs
docker logs supabase-functions

# Follow logs in real-time
docker logs -f supabase-functions
```
