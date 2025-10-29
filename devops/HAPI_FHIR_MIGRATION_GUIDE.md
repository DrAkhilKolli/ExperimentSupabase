# HAPI FHIR Server Migration Guide - IBM FHIR to HAPI FHIR

## Overview

This document describes the complete migration from IBM LinuxForHealth FHIR Server to HAPI FHIR Server with Keycloak OAuth2/SMART-on-FHIR integration and multi-tenant architecture.

## Architecture

### Technology Stack
- **FHIR Server**: HAPI FHIR (latest) - Spring Boot-based FHIR R4 implementation
- **Database**: PostgreSQL 15.1 on Supabase
- **Authentication**: Keycloak 24.0 with OAuth2/OIDC
- **Multi-tenancy**: Partition-based with URL or header identification
- **Security**: SMART-on-FHIR, JWT validation, HIPAA-compliant authorization

### Key Components

#### 1. Application Configuration (`application.yml`)
Comprehensive Spring Boot configuration including:
- PostgreSQL datasource with HikariCP connection pooling
- Hibernate/JPA with HAPI FHIR PostgreSQL dialect
- Spring Security OAuth2 Resource Server with JWT validation
- Multi-tenant partitioning configuration
- SMART-on-FHIR capabilities
- CORS, subscriptions, binary storage, GraphQL, and more

#### 2. Authorization Interceptor (`KeycloakAuthorizationInterceptor.java`)
HIPAA-compliant authorization enforcing:
- **Role-based access control**:
  - `fhir-admin`, `security-officer`: Full administrative access
  - `healthcare-provider`, `practitioner`, `clinician`: Broad clinical access
  - `patient`: Compartment-based access to own records
- **SMART-on-FHIR scopes**:
  - `patient/*.read`, `patient/*.write`: Patient-scoped access
  - `user/*.read`, `user/*.write`: Practitioner-scoped access
  - Resource-specific scopes (e.g., `patient/Observation.read`)
- **JWT validation**: Extracts roles from `realm_access.roles` and scopes from `scope` claim
- **Compartment-based access**: Isolates patient data using FHIR compartments
- **Audit logging**: Logs all authorization decisions

#### 3. Multi-Tenant Interceptor (`MultiTenantPartitionInterceptor.java`)
Supports two tenant identification strategies:

**URL-based** (default):
```
/fhir/{tenantId}/Patient/123
Example: /fhir/tenant-a/Patient/123
```

**Header-based**:
```
X-Tenant-ID: tenant-a
```

Features:
- Automatic partition identification and routing
- Tenant ID validation (alphanumeric, hyphens, underscores, 1-50 chars)
- Default partition for non-tenant requests
- Secure failure handling

#### 4. Server Configuration (`FhirServerConfig.java`)
Spring Boot configuration class that:
- Configures JWT decoder with Keycloak JWK Set URI
- Registers authorization and multi-tenant interceptors
- Configures CORS with flexible origin patterns
- Sets up request/response logging for HIPAA audit trail
- Configures JPA storage settings with partitioning support

#### 5. Keycloak Realm Configuration (`clini-realm.json`)
Complete realm export including:

**Clients**:
- `fhir-server`: Backend service account (confidential)
- `clinivault-web`: Web application (public, PKCE)
- `smart-app-launcher`: SMART-on-FHIR apps (public, PKCE)
- `mobile-app`: iOS/Android mobile app (public, PKCE)

**Roles**:
- `fhir-admin`: System administrator
- `healthcare-provider`, `practitioner`, `clinician`: Clinical staff
- `patient`: Patient with own record access
- `security-officer`, `privacy-officer`: HIPAA compliance roles
- `billing-staff`, `researcher`: Additional roles

**Client Scopes**:
- `fhirUser`: Current user information
- `launch/patient`, `launch/encounter`: Launch contexts
- `patient/*.read`, `patient/*.write`: Patient-scoped permissions
- `user/*.read`, `user/*.write`: Practitioner-scoped permissions

**Protocol Mappers**:
- Realm roles mapper: Includes roles in JWT `realm_access.roles`
- Scope mapper: Includes granted scopes in JWT `scope` claim
- FHIR user mapper: Maps `fhirUser` attribute to JWT claim
- Patient context mapper: Maps `patient` attribute for SMART launch

## Configuration Files

### Directory Structure
```
devops/
├── docker-compose.yml                          # Updated for HAPI FHIR
├── fhir-config/
│   ├── application.yml                         # Comprehensive HAPI FHIR config
│   ├── KeycloakAuthorizationInterceptor.java  # Authorization logic
│   ├── MultiTenantPartitionInterceptor.java   # Multi-tenancy logic
│   └── FhirServerConfig.java                  # Spring Boot configuration
└── keycloak-config/
    └── clini-realm.json                        # Keycloak realm export
```

### Removed IBM FHIR Files
- `fhir-server-config.json` - IBM FHIR configuration (deleted)
- `datasource.xml` - IBM Liberty datasource (deleted)
- `application.properties` - Superseded by `application.yml`

## Environment Variables

### Docker Compose
```yaml
# Database
SPRING_DATASOURCE_URL: jdbc:postgresql://supabase-db:5432/fhir
SPRING_DATASOURCE_USERNAME: postgres
SPRING_DATASOURCE_PASSWORD: devpassword123

# OAuth2/Keycloak
OAUTH2_ISSUER_URI: http://keycloak:8080/realms/clini
OAUTH2_JWK_SET_URI: http://keycloak:8080/realms/clini/protocol/openid-connect/certs

# HAPI FHIR
HAPI_FHIR_SERVER_ADDRESS: http://localhost:8090/fhir
HAPI_FHIR_SERVER_NAME: CliniVault FHIR Server
HAPI_FHIR_CORS_ORIGINS: "*"
HAPI_FHIR_TENANT_STRATEGY: URL_BASED  # or HEADER_BASED
HAPI_FHIR_ALLOW_MULTIPLE_DELETE: "false"

# JVM Options
JAVA_OPTS: -Xms512m -Xmx2048m -XX:+UseG1GC -XX:MaxGCPauseMillis=200
```

## Deployment

### Docker Compose
```bash
cd devops
docker-compose up -d fhir-server
```

### Kubernetes
Update ConfigMaps and Secrets:
```bash
kubectl create configmap fhir-config \
  --from-file=application.yml=fhir-config/application.yml \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl create secret generic fhir-secret \
  --from-literal=db-password=devpassword123 \
  --from-literal=keycloak-client-secret=fhir-server-secret-change-in-production \
  --dry-run=client -o yaml | kubectl apply -f -
```

Deploy FHIR server:
```bash
kubectl apply -f k8s/base/fhir-server-deployment.yaml
```

### Keycloak Realm Import
Import the realm configuration:

**Via Admin Console**:
1. Navigate to http://localhost:8080/admin
2. Select "Add realm" → "Select file"
3. Choose `clini-realm.json`
4. Click "Create"

**Via CLI**:
```bash
docker exec -it keycloak /opt/keycloak/bin/kc.sh import \
  --file /opt/keycloak/data/import/clini-realm.json
```

## Multi-Tenancy Setup

### Creating Tenants

Tenants are created automatically when first accessed. No pre-registration required.

### URL-Based Access
```bash
# Tenant A
curl http://localhost:8090/fhir/tenant-a/Patient

# Tenant B
curl http://localhost:8090/fhir/tenant-b/Patient

# Default partition (no tenant)
curl http://localhost:8090/fhir/Patient
```

### Header-Based Access
Set `HAPI_FHIR_TENANT_STRATEGY=HEADER_BASED` in environment:
```bash
curl -H "X-Tenant-ID: tenant-a" http://localhost:8090/fhir/Patient
```

## Authentication & Authorization

### Obtaining Access Token

**Client Credentials (Backend)**:
```bash
curl -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "grant_type=client_credentials" \
  -d "client_id=fhir-server" \
  -d "client_secret=fhir-server-secret-change-in-production"
```

**Password Grant (User)**:
```bash
curl -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "grant_type=password" \
  -d "client_id=clinivault-web" \
  -d "username=user@example.com" \
  -d "password=userpassword"
```

**Authorization Code (SMART Launch)**:
```bash
# 1. Redirect user to authorization endpoint
http://localhost:8080/realms/clini/protocol/openid-connect/auth?
  response_type=code&
  client_id=smart-app-launcher&
  redirect_uri=http://localhost:3000/callback&
  scope=openid%20fhirUser%20launch/patient%20patient/*.read&
  state=random-state&
  code_challenge=PKCE_CHALLENGE&
  code_challenge_method=S256

# 2. Exchange code for token
curl -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "grant_type=authorization_code" \
  -d "client_id=smart-app-launcher" \
  -d "code=AUTHORIZATION_CODE" \
  -d "redirect_uri=http://localhost:3000/callback" \
  -d "code_verifier=PKCE_VERIFIER"
```

### Making Authenticated Requests
```bash
curl -H "Authorization: Bearer ACCESS_TOKEN" \
     http://localhost:8090/fhir/tenant-a/Patient/123
```

## SMART-on-FHIR Integration

### Supported Capabilities
- `launch-ehr`: EHR launch context
- `launch-standalone`: Standalone app launch
- `client-public`: Public client support
- `client-confidential-symmetric`: Confidential client with symmetric secret
- `sso-openid-connect`: Single sign-on with OpenID Connect
- `context-ehr-patient`: Patient context from EHR
- `context-ehr-encounter`: Encounter context from EHR
- `context-standalone-patient`: Patient context in standalone launch
- `context-standalone-encounter`: Encounter context in standalone launch
- `permission-offline`: Offline access (refresh tokens)
- `permission-patient`: Patient-scoped permissions
- `permission-user`: User-scoped permissions
- `permission-v2`: SMART v2 permissions

### Well-Known Endpoints
```bash
# FHIR CapabilityStatement with SMART metadata
curl http://localhost:8090/fhir/metadata

# Keycloak OpenID configuration
curl http://localhost:8080/realms/clini/.well-known/openid-configuration

# Keycloak SMART configuration
curl http://localhost:8080/realms/clini/.well-known/smart-configuration
```

## HIPAA Compliance Features

### Access Control
- **Role-based access control (RBAC)**: Enforced via Keycloak roles
- **Compartment-based access**: Patient data isolation
- **Minimum necessary standard**: Scope-based permissions
- **Authorization logging**: All decisions logged for audit

### Audit Trail
- Request/response logging via `LoggingInterceptor`
- Pattern: `Path[/fhir/...] Source[IP] Operation[READ Patient/123] UA[...] Params[...]`
- Keycloak event logging for authentication events
- Admin events logging for configuration changes

### Data Segregation
- Multi-tenant partitioning ensures tenant data isolation
- No cross-partition references allowed by default
- Tenant validation prevents unauthorized access

### Security Headers
- Content-Security-Policy: `frame-src 'self'; frame-ancestors 'self'; object-src 'none';`
- X-Content-Type-Options: `nosniff`
- X-Frame-Options: `SAMEORIGIN`
- X-XSS-Protection: `1; mode=block`
- Strict-Transport-Security: `max-age=31536000; includeSubDomains`

## Testing

### Health Check
```bash
curl http://localhost:8090/fhir/metadata
```

### Create Patient (Authenticated)
```bash
curl -X POST http://localhost:8090/fhir/tenant-a/Patient \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -H "Content-Type: application/fhir+json" \
  -d '{
    "resourceType": "Patient",
    "name": [{"family": "Doe", "given": ["John"]}],
    "gender": "male",
    "birthDate": "1980-01-01"
  }'
```

### Search Patients
```bash
curl -H "Authorization: Bearer ACCESS_TOKEN" \
  "http://localhost:8090/fhir/tenant-a/Patient?name=Doe"
```

### Compartment Search (Patient Context)
```bash
# Assuming JWT has patient=Patient/123
curl -H "Authorization: Bearer PATIENT_TOKEN" \
  "http://localhost:8090/fhir/tenant-a/Patient/123/Observation"
```

## Troubleshooting

### FHIR Server Won't Start
1. Check database connectivity:
   ```bash
   docker exec -it fhir-server curl supabase-db:5432
   ```
2. Check Keycloak connectivity:
   ```bash
   docker exec -it fhir-server curl http://keycloak:8080/realms/clini/.well-known/openid-configuration
   ```
3. Review logs:
   ```bash
   docker logs fhir-server
   ```

### JWT Validation Failures
1. Verify issuer URI matches Keycloak realm
2. Check JWT expiration (`exp` claim)
3. Verify JWK Set URI is accessible from FHIR server
4. Review authorization interceptor logs

### Multi-Tenancy Issues
1. Verify tenant ID format (alphanumeric, hyphens, underscores only)
2. Check `HAPI_FHIR_TENANT_STRATEGY` environment variable
3. For header-based, ensure `X-Tenant-ID` header is set
4. Review partition interceptor logs

### Authorization Failures
1. Check JWT contains expected roles in `realm_access.roles`
2. Check JWT contains expected scopes in `scope` claim
3. For patient context, verify `patient` claim is present
4. Review authorization interceptor debug logs

## Migration Checklist

- [x] Remove IBM FHIR configuration files
- [x] Create comprehensive `application.yml` with HAPI FHIR settings
- [x] Implement `KeycloakAuthorizationInterceptor` with JWT validation
- [x] Implement `MultiTenantPartitionInterceptor` with URL/header support
- [x] Create `FhirServerConfig` Spring Boot configuration
- [x] Update Docker Compose with new volume mounts and environment variables
- [x] Create Keycloak realm configuration with SMART scopes
- [ ] Update Kubernetes ConfigMaps and Secrets
- [ ] Import Keycloak realm into running instance
- [ ] Test authentication flows (client credentials, password, authorization code)
- [ ] Test multi-tenancy (URL-based and header-based)
- [ ] Test authorization rules (admin, provider, patient roles)
- [ ] Test SMART-on-FHIR launch sequences
- [ ] Migrate existing data from IBM FHIR to HAPI FHIR database
- [ ] Update client applications to use new FHIR endpoints
- [ ] Update monitoring and alerting for HAPI FHIR metrics

## References

- [HAPI FHIR Documentation](https://hapifhir.io/hapi-fhir/docs/)
- [HAPI FHIR JPA Server](https://hapifhir.io/hapi-fhir/docs/server_jpa/)
- [HAPI FHIR Authorization](https://hapifhir.io/hapi-fhir/docs/security/authorization_interceptor.html)
- [HAPI FHIR Multi-Tenancy](https://hapifhir.io/hapi-fhir/docs/server_jpa_partitioning/partitioning.html)
- [SMART-on-FHIR Specification](https://hl7.org/fhir/smart-app-launch/)
- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [Keycloak OpenID Connect](https://www.keycloak.org/docs/latest/securing_apps/#_oidc)

## Support

For issues or questions:
1. Check HAPI FHIR logs: `docker logs fhir-server`
2. Check Keycloak logs: `docker logs keycloak`
3. Review this migration guide
4. Consult HAPI FHIR documentation at https://hapifhir.io
