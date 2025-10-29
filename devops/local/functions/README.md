# Supabase Edge Functions with Keycloak Authorization

This directory contains Supabase Edge Functions that integrate with Keycloak for HIPAA-compliant authentication and authorization.

## Available Functions

### 1. check-fhir-access
**Purpose**: Validate Keycloak JWT tokens and check FHIR access permissions

**Features**:
- JWT token validation against Keycloak JWKS
- Role-based access control (RBAC)
- SMART-on-FHIR scope extraction
- HIPAA-compliant role checking

**Usage**:
```bash
curl -X POST http://localhost:54321/check-fhir-access \
  -H "Authorization: Bearer YOUR_KEYCLOAK_TOKEN" \
  -H "Content-Type: application/json"
```

**Response**:
```json
{
  "allowed": true,
  "user": {
    "id": "user-uuid",
    "email": "testuser@example.com",
    "name": "Test User",
    "roles": ["healthcare-provider", "fhir-admin"]
  },
  "fhirAccess": {
    "canRead": true,
    "canWrite": true,
    "canAdmin": true
  },
  "smartScopes": ["patient/*.read", "patient/*.write"],
  "message": "Access granted to FHIR server"
}
```

### 2. fhir-proxy
**Purpose**: Proxy FHIR requests with Keycloak JWT validation and HIPAA audit logging

**Features**:
- JWT token validation
- Role-based access control
- SMART-on-FHIR scope enforcement
- Patient compartment enforcement
- Audit logging for HIPAA compliance
- Request/response proxying to HAPI FHIR server

**Usage**:
```bash
# Get patient list
curl http://localhost:54321/fhir-proxy/Patient \
  -H "Authorization: Bearer YOUR_KEYCLOAK_TOKEN" \
  -H "Accept: application/fhir+json"

# Get specific patient
curl http://localhost:54321/fhir-proxy/Patient/123 \
  -H "Authorization: Bearer YOUR_KEYCLOAK_TOKEN"

# Create patient (requires write scope)
curl -X POST http://localhost:54321/fhir-proxy/Patient \
  -H "Authorization: Bearer YOUR_KEYCLOAK_TOKEN" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Patient",
    "name": [{"family": "Smith", "given": ["John"]}]
  }'
```

**Access Control**:
- **fhir-admin**: Full access (read/write/admin)
- **healthcare-provider**: Read and write patient data
- **patient**: Read own data only (patient compartment enforced)
- **security-officer**: Full access (HIPAA compliance)
- **privacy-officer**: Read and write (HIPAA compliance)

**SMART-on-FHIR Scopes**:
- `patient/*.read`: Read patient compartment resources
- `patient/*.write`: Write patient compartment resources
- `user/*.read`: Read any resource
- `user/*.write`: Write any resource
- `fhirUser`: Access to fhirUser claim
- `launch`: Standalone launch
- `launch/patient`: EHR launch with patient context

## Getting a Keycloak Token

### Option 1: Using Keycloak Admin Console
1. Navigate to http://localhost:8080/admin/clini/console
2. Login with admin credentials
3. Go to Users → testuser
4. Click "Credentials" tab
5. Use the user credentials: `testuser` / `Password123!`

### Option 2: Using OAuth2 Password Flow
```bash
curl -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "client_id=fhir-server" \
  -d "client_secret=yv7xjF0jcJ8qnjdRZqgQ0HkxD3VOVsAN" \
  -d "grant_type=password" \
  -d "username=testuser" \
  -d "password=Password123!" \
  -d "scope=openid patient/*.read patient/*.write"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 300,
  "refresh_expires_in": 1800,
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "scope": "openid patient/*.read patient/*.write"
}
```

### Option 3: Using test-sso.html
Open `/devops/test-sso.html` in a browser and use the OAuth flow UI.

## Testing Edge Functions

### Test check-fhir-access
```bash
# Get token
TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "client_id=fhir-server" \
  -d "client_secret=yv7xjF0jcJ8qnjdRZqgQ0HkxD3VOVsAN" \
  -d "grant_type=password" \
  -d "username=testuser" \
  -d "password=Password123!" \
  | jq -r '.access_token')

# Check access
curl -X POST http://localhost:54321/check-fhir-access \
  -H "Authorization: Bearer $TOKEN" | jq
```

### Test fhir-proxy
```bash
# List patients
curl http://localhost:54321/fhir-proxy/Patient \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/fhir+json" | jq

# Create patient
curl -X POST http://localhost:54321/fhir-proxy/Patient \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Patient",
    "name": [{"family": "Doe", "given": ["Jane"]}],
    "gender": "female",
    "birthDate": "1990-01-01"
  }' | jq
```

## HIPAA Compliance

These Edge Functions implement HIPAA-compliant security controls:

### Access Control (164.312(a)(1))
✅ Role-based access control (RBAC)
✅ SMART-on-FHIR scope enforcement
✅ Patient compartment enforcement

### Audit Controls (164.312(b))
✅ Audit logging of all access attempts
✅ User identification in logs
✅ Timestamp and action tracking
✅ Resource type and ID logging

### Person or Entity Authentication (164.312(d))
✅ JWT token validation with Keycloak
✅ User identity verification
✅ Token expiration checking

### Transmission Security (164.312(e)(1))
⚠️ Currently using HTTP (development only)
🔒 Production requires HTTPS/TLS

## Environment Variables

The following environment variables are configured in docker-compose.yml:

- `JWT_SECRET`: JWT secret for validation
- `SUPABASE_URL`: Supabase API URL
- `SUPABASE_ANON_KEY`: Supabase anonymous key
- `SUPABASE_SERVICE_ROLE_KEY`: Supabase service role key
- `VERIFY_JWT`: Enable JWT verification
- `KEYCLOAK_URL`: Keycloak realm URL
- `KEYCLOAK_REALM`: Keycloak realm name
- `FHIR_SERVER_URL`: HAPI FHIR server URL

## Deployment

Edge Functions are automatically deployed when you run:
```bash
docker-compose up -d supabase-functions
```

The functions are mounted from this directory to `/home/deno/functions` in the container.

## Development

To create a new Edge Function:

1. Create a new directory: `functions/my-function/`
2. Create an `index.ts` file with your function logic
3. Use the serve function from Deno:
```typescript
import { serve } from 'https://deno.land/std@0.177.0/http/server.ts'

serve(async (req: Request) => {
  return new Response('Hello from my function!')
})
```
4. Restart the supabase-functions container

## Troubleshooting

### Function not responding
```bash
# Check container logs
docker logs supabase-functions

# Restart container
docker-compose restart supabase-functions
```

### JWT validation failing
- Ensure Keycloak is running: `docker ps | grep keycloak`
- Check KEYCLOAK_URL environment variable
- Verify token is not expired
- Check token was issued by correct realm

### FHIR proxy errors
- Ensure FHIR server is running: `docker ps | grep fhir-server`
- Check FHIR_SERVER_URL environment variable
- Verify user has required roles and scopes
- Check audit logs for detailed error messages

## Next Steps

1. **Production TLS**: Enable HTTPS for all services
2. **Enhanced Audit Logging**: Store audit logs in database
3. **Rate Limiting**: Add rate limiting to prevent abuse
4. **Additional Functions**: Create more specialized Edge Functions
5. **Monitoring**: Add health checks and monitoring
