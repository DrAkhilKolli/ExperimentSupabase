# SMART-on-FHIR Integration Guide for CliniVault

## Overview

This guide explains how CliniVault integrates Keycloak, IBM FHIR Server, FHIR-MCP, and the frontend using SMART-on-FHIR standards.

## Architecture

```
┌─────────────┐
│  Frontend   │ ──┐
│ (React/TS)  │   │
└─────────────┘   │
                  │ OAuth2/OIDC
┌─────────────┐   │
│  FHIR-MCP   │ ──┼──► ┌──────────┐      ┌─────────────┐
│  (Python)   │   │    │ Keycloak │◄─────┤ Supabase DB │
└─────────────┘   │    │ (realm:  │      │  (keycloak  │
                  │    │  clini)  │      │   schema)   │
┌─────────────┐   │    └──────────┘      └─────────────┘
│  IBM FHIR   │ ──┘           │
│   Server    │               │ JWKS
└─────────────┘               │
       │                      ▼
       └────────────► ┌─────────────┐
                      │ Supabase DB │
                      │    (fhir    │
                      │   schema)   │
                      └─────────────┘
```

## Keycloak Realm Configuration

### Realm: `clini`

The realm is automatically imported on startup from `keycloak-realms/clini-realm.json`.

### Clients

#### 1. frontend-app (Public Client)
- **Type**: Public Client (PKCE enabled)
- **Flow**: Authorization Code with PKCE
- **Redirect URIs**: http://localhost:3000/*
- **Scopes**: openid, profile, email, roles, offline_access, smart-on-fhir

#### 2. fhir-mcp (Confidential Client)
- **Type**: Service Account
- **Secret**: `fhir-mcp-secret`
- **Flow**: Client Credentials, Direct Access
- **Scopes**: openid, profile, email, roles, smart-on-fhir

#### 3. ibm-fhir (Confidential Client)
- **Type**: Service Account
- **Secret**: `ibm-fhir-secret`
- **Flow**: Client Credentials
- **Scopes**: openid, profile, email, roles, smart-on-fhir

### SMART-on-FHIR Scopes

Custom client scope with protocol mappers:
- **launch_context**: Launch context for SMART apps
- **fhir_patient**: Patient ID for context
- **FHIR scopes**: patient/*.read, user/*.read, user/*.write

### Roles

- **doctor**: Full read/write access to patient data
- **nurse**: Read/write access with some restrictions
- **patient**: Read-only access to own data
- **admin**: Administrative access

### Test Users

| Username  | Password   | Role    | Email                  |
|-----------|------------|---------|------------------------|
| doctor1   | doctor123  | doctor  | doctor1@clini.local    |
| nurse1    | nurse123   | nurse   | nurse1@clini.local     |
| patient1  | patient123 | patient | patient1@clini.local   |
| admin     | admin123   | admin   | admin@clini.local      |

## IBM FHIR Server Configuration

### OAuth Integration

The IBM FHIR Server is configured to validate Keycloak tokens:

```json
{
  "fhirServer": {
    "security": {
      "oauth": {
        "enabled": true,
        "provider": {
          "url": "http://keycloak:8080/realms/clini",
          "jwks": "http://keycloak:8080/realms/clini/protocol/openid-connect/certs"
        },
        "clientId": "ibm-fhir",
        "clientSecret": "ibm-fhir-secret"
      }
    }
  }
}
```

### Database Connection

IBM FHIR connects to the `fhir` schema in Supabase:

```json
{
  "persistence": {
    "datasources": {
      "default": {
        "type": "postgresql",
        "connectionProperties": {
          "serverName": "supabase-db",
          "currentSchema": "fhir",
          "user": "fhir_user",
          "password": "secret"
        }
      }
    }
  }
}
```

## FHIR-MCP Configuration

### Environment Variables

```bash
PORT=8000
DATABASE_URL=postgresql://postgres:postgres@supabase-db:5432/postgres
KEYCLOAK_URL=http://keycloak:8080
IBM_FHIR_URL=https://ibm-fhir:9443/fhir-server/api/v4
FHIR_SCHEMA=fhir
```

### Token Validation

FHIR-MCP validates Keycloak JWTs using the JWKS endpoint:
- **JWKS URL**: http://keycloak:8080/realms/clini/protocol/openid-connect/certs

## Frontend Integration

### Authentication Flow

1. **User initiates login** → Redirect to Keycloak
2. **Keycloak authenticates** → User provides credentials
3. **Authorization Code returned** → Frontend receives code
4. **Token exchange** → Frontend exchanges code for tokens (with PKCE)
5. **Access Token stored** → Used for API calls
6. **Refresh Token stored** → Used to get new access tokens

### Environment Variables

```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_KEYCLOAK_URL=http://localhost:8080
REACT_APP_FHIR_URL=https://localhost:9443
REACT_APP_KEYCLOAK_REALM=clini
REACT_APP_KEYCLOAK_CLIENT_ID=frontend-app
```

### Sample Integration Code

```typescript
import Keycloak from 'keycloak-js';

const keycloak = new Keycloak({
  url: 'http://localhost:8080',
  realm: 'clini',
  clientId: 'frontend-app'
});

// Initialize with PKCE
keycloak.init({
  onLoad: 'login-required',
  pkceMethod: 'S256',
  checkLoginIframe: false
}).then(authenticated => {
  if (authenticated) {
    // Access token available
    const token = keycloak.token;
    
    // Make API calls
    fetch('http://localhost:8000/api/fhir/Patient', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });
  }
});

// Auto-refresh token
setInterval(() => {
  keycloak.updateToken(70).then(refreshed => {
    if (refreshed) {
      console.log('Token refreshed');
    }
  });
}, 60000);
```

## Token Claims

### Access Token Structure

```json
{
  "exp": 1730246400,
  "iat": 1730245500,
  "iss": "http://keycloak:8080/realms/clini",
  "sub": "user-uuid",
  "typ": "Bearer",
  "azp": "frontend-app",
  "scope": "openid profile email roles smart-on-fhir",
  "email": "doctor1@clini.local",
  "name": "John Doe",
  "preferred_username": "doctor1",
  "realm_access": {
    "roles": ["doctor"]
  },
  "fhir_patient": "Patient/example-patient-1",
  "launch_context": "patient-standalone"
}
```

## SMART Launch Context

### Standalone Launch

For patient-facing apps:

```
GET /authorize?
  response_type=code&
  client_id=frontend-app&
  redirect_uri=http://localhost:3000/callback&
  scope=openid profile fhirUser patient/*.read launch&
  state=random-state&
  aud=http://localhost:9443/fhir-server/api/v4
```

### EHR Launch

For provider-facing apps launched from EHR:

```
GET /authorize?
  response_type=code&
  client_id=frontend-app&
  redirect_uri=http://localhost:3000/callback&
  scope=openid profile fhirUser user/*.read launch&
  launch=xyz123&
  state=random-state&
  aud=http://localhost:9443/fhir-server/api/v4
```

## API Endpoints

### Keycloak

- **Authorization**: http://localhost:8080/realms/clini/protocol/openid-connect/auth
- **Token**: http://localhost:8080/realms/clini/protocol/openid-connect/token
- **JWKS**: http://localhost:8080/realms/clini/protocol/openid-connect/certs
- **UserInfo**: http://localhost:8080/realms/clini/protocol/openid-connect/userinfo
- **Admin Console**: http://localhost:8080/admin (admin/admin)

### IBM FHIR Server

- **Base URL**: https://localhost:9443/fhir-server/api/v4
- **Metadata**: https://localhost:9443/fhir-server/api/v4/metadata
- **Patient Search**: https://localhost:9443/fhir-server/api/v4/Patient

### FHIR-MCP

- **Base URL**: http://localhost:8000
- **Health**: http://localhost:8000/health
- **FHIR Proxy**: http://localhost:8000/api/fhir/*

## Testing the Integration

### 1. Start the Stack

```bash
cd devops
./start-stack.sh
```

### 2. Verify Keycloak

```bash
# Check realm import
curl http://localhost:8080/realms/clini/.well-known/openid-configuration
```

### 3. Get Access Token

```bash
# Using password grant (for testing)
curl -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=fhir-mcp" \
  -d "client_secret=fhir-mcp-secret" \
  -d "grant_type=password" \
  -d "username=doctor1" \
  -d "password=doctor123" \
  -d "scope=openid profile email smart-on-fhir"
```

### 4. Test FHIR API

```bash
# Get access token from previous step
TOKEN="your-access-token"

# Query IBM FHIR Server
curl -k https://localhost:9443/fhir-server/api/v4/Patient \
  -H "Authorization: Bearer $TOKEN"
```

### 5. Test Frontend

1. Open http://localhost:3000
2. Click "Login"
3. Enter credentials (doctor1/doctor123)
4. Should redirect back with token

## Security Considerations

### Development vs Production

**Current Configuration (Development)**:
- SSL disabled (`sslRequired: "none"`)
- HTTP endpoints
- Hardcoded secrets
- Auto-verified emails

**Production Changes Required**:
1. Enable SSL/TLS everywhere
2. Use proper certificate management
3. Store secrets in vault/secrets manager
4. Enable email verification
5. Configure rate limiting
6. Enable audit logging
7. Use strong passwords
8. Configure session timeouts

### Token Security

- Tokens stored in memory (not localStorage)
- Refresh token rotation enabled
- Short access token lifetime (15 min)
- PKCE required for public clients
- CORS properly configured

## Troubleshooting

### Common Issues

1. **Token validation fails**
   - Check JWKS URL is accessible
   - Verify issuer matches exactly
   - Check clock synchronization

2. **CORS errors**
   - Add origin to Keycloak client web origins
   - Add origin to IBM FHIR CORS config

3. **Database connection fails**
   - Verify schema exists
   - Check user permissions
   - Ensure database is healthy

4. **Realm not imported**
   - Check volume mount path
   - Verify JSON syntax
   - Check container logs

### Logs

```bash
# Keycloak logs
docker logs keycloak -f

# IBM FHIR logs
docker logs ibm-fhir -f

# FHIR-MCP logs
docker logs fhir-mcp -f

# Database logs
docker logs supabase-db -f
```

## References

- [SMART on FHIR](https://docs.smarthealthit.org/)
- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [IBM FHIR Server](https://ibm.github.io/FHIR/)
- [OAuth 2.0 for Healthcare](https://oauth.net/2/)
- [HL7 FHIR Specification](https://www.hl7.org/fhir/)