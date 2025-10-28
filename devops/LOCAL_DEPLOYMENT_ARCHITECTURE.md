# CliniVault Local Deployment Architecture

## Complete Stack Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          CliniVault Integrated Platform                       │
└─────────────────────────────────────────────────────────────────────────────┘

Frontend Layer:
┌──────────────────────────────────────────────────────────────────────────────┐
│  CliniDeskUI (React + TypeScript + Vite)                                     │
│  - Port: 3000 (dev), 5173 (vite default)                                    │
│  - Auth: Keycloak OIDC                                                       │
│  - APIs: FHIR, FHIR-MCP, AI Agents, Supabase Edge Functions                 │
│  - Storage: Supabase (preferences, widgets, pages) + S3 (files)             │
└──────────────────────────────────────────────────────────────────────────────┘
                                       ↓
Authentication Layer:
┌──────────────────────────────────────────────────────────────────────────────┐
│  Keycloak (Identity Provider)                                                │
│  - Port: 8080                                                                │
│  - Realm: clini                                                              │
│  - Clients: frontend-app, ibm-fhir, fhir-mcp, ai-agents                     │
│  - Roles: patient, practitioner, provider, admin, system_fhir_server        │
│  - Token: JWT with realm_access.roles + tenant claim                        │
└──────────────────────────────────────────────────────────────────────────────┘
                                       ↓
API Layer:
┌──────────────────────────────────────────────────────────────────────────────┐
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐          │
│  │  IBM FHIR        │  │  FHIR-MCP        │  │  AI Agents       │          │
│  │  Port: 9443      │  │  Port: 8000      │  │  Port: 8001      │          │
│  │  (HTTPS)         │  │  (HTTP)          │  │  (HTTP)          │          │
│  │                  │  │                  │  │                  │          │
│  │  - FHIR R4 API   │  │  - MCP Protocol  │  │  - LangGraph     │          │
│  │  - OAuth2        │  │  - Tools for AI  │  │  - Streaming     │          │
│  │  - Multi-tenant  │  │  - FHIR queries  │  │  - 6 agent types │          │
│  │  - X-TENANT      │  │  - Terminology   │  │  - FHIR-MCP      │          │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘          │
└──────────────────────────────────────────────────────────────────────────────┘
                                       ↓
Edge Functions Layer:
┌──────────────────────────────────────────────────────────────────────────────┐
│  Supabase Edge Functions (Deno)                                              │
│  - Port: 54321 (via Supabase API)                                           │
│  │                                                                            │
│  ├─→ /user-preferences    : CRUD for user settings                          │
│  ├─→ /custom-pages        : Dashboard page configurations                   │
│  ├─→ /widgets             : Widget data and layouts                         │
│  ├─→ /file-proxy          : S3 file access with auth                        │
│  ├─→ /file-share          : Generate presigned URLs                         │
│  └─→ /agent-orchestrator  : Queue agent requests                            │
└──────────────────────────────────────────────────────────────────────────────┘
                                       ↓
Storage Layer:
┌──────────────────────────────────────────────────────────────────────────────┐
│  ┌─────────────────────────────┐  ┌─────────────────────────────┐          │
│  │  Supabase PostgreSQL        │  │  AWS S3 (LocalStack)        │          │
│  │  Ports: 54322/54323         │  │  Port: 4566                 │          │
│  │                             │  │                             │          │
│  │  1. FHIR Data (tenant_a/b/c)│  │  - Medical documents        │          │
│  │     - fhir schema           │  │  - Lab reports (PDF)        │          │
│  │     - RLS policies          │  │  - Medical images (DICOM)   │          │
│  │     - Multi-tenant          │  │  - X-rays, CT scans         │          │
│  │                             │  │  - Patient photos           │          │
│  │  2. App Data (cliniapp)     │  │  - Consent forms            │          │
│  │     - user_preferences      │  │                             │          │
│  │     - custom_pages          │  │  Buckets:                   │          │
│  │     - widgets               │  │  - clinivault-files         │          │
│  │     - conversations         │  │  - clinivault-documents     │          │
│  │     - agent_sessions        │  │  - clinivault-images        │          │
│  └─────────────────────────────┘  └─────────────────────────────┘          │
└──────────────────────────────────────────────────────────────────────────────┘
                                       ↓
Supporting Services:
┌──────────────────────────────────────────────────────────────────────────────┐
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  PgBouncer   │  │  HAProxy     │  │  Redis       │  │  Prometheus  │   │
│  │  Port: 6432  │  │  Port: 5433  │  │  Port: 6379  │  │  Port: 9090  │   │
│  │              │  │              │  │              │  │              │   │
│  │  Connection  │  │  Load        │  │  Agent cache │  │  Metrics     │   │
│  │  pooling     │  │  balancer    │  │  Sessions    │  │  collection  │   │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │
│                                                                              │
│  ┌──────────────┐  ┌──────────────┐                                        │
│  │  Grafana     │  │  AlertManager│                                        │
│  │  Port: 3001  │  │  Port: 9093  │                                        │
│  │              │  │              │                                        │
│  │  Dashboards  │  │  Alerts      │                                        │
│  └──────────────┘  └──────────────┘                                        │
└──────────────────────────────────────────────────────────────────────────────┘
```

## Data Flow Examples

### 1. User Login Flow
```
1. User opens CliniDeskUI (localhost:3000)
2. CliniDeskUI redirects to Keycloak (localhost:8080)
3. User enters credentials
4. Keycloak validates, issues JWT with roles + tenant claim
5. CliniDeskUI receives token, stores in memory
6. All subsequent API calls include: Authorization header + X-TENANT header
```

### 2. FHIR Data Access Flow
```
1. Frontend: GET /Patient/123
   Headers: 
     Authorization: Bearer <token>
     X-TENANT: tenant_a
   
2. IBM FHIR validates token with Keycloak (JWKS)
3. TenantHeaderFilter reads X-TENANT, sets Postgres GUC
4. Query executes with RLS policies applied
5. Response filtered by: system bypass → tenant match → role-based access
6. Frontend receives authorized data only
```

### 3. AI Agent Workflow
```
1. User types: "Create SOAP note for patient 123"
2. Frontend → AI Agents API: POST /api/v1/agents/stream
   Headers: Authorization + X-TENANT
   Body: {
     "agent_type": "clinical_documentation",
     "input": "Create SOAP note for patient 123",
     "patient_id": "123",
     "session_id": "abc"
   }

3. AI Agents validates token, extracts tenant
4. Agent creates LangGraph workflow:
   a. Fetch patient data via FHIR-MCP tool
   b. Fetch recent observations via FHIR-MCP tool
   c. Fetch medications via FHIR-MCP tool
   d. Generate SOAP note using LLM
   e. Stream response back to frontend

5. FHIR-MCP tools execute with user's token + tenant
6. RLS policies ensure agent only accesses authorized data
7. Frontend receives streaming response, displays in real-time
```

### 4. File Upload/Access Flow
```
Upload:
1. User uploads lab report PDF
2. Frontend → Supabase Edge Function: POST /file-proxy
3. Edge Function validates token, extracts tenant + user
4. Edge Function uploads to S3: s3://{bucket}/{tenant}/{user}/lab-report.pdf
5. Edge Function stores metadata in Supabase: files table
6. Returns file ID and URL to frontend

Access:
1. User clicks to view lab report
2. Frontend → Supabase Edge Function: GET /file-proxy/{file_id}
3. Edge Function validates token, checks file ownership/sharing
4. Edge Function generates presigned S3 URL (expires in 1 hour)
5. Frontend receives presigned URL, displays file
```

### 5. User Preferences Flow
```
Save:
1. User changes dashboard layout
2. Frontend → Supabase Edge Function: PUT /user-preferences
3. Edge Function validates token
4. Edge Function saves to Supabase: user_preferences table
5. Returns success

Load:
1. User logs in
2. Frontend → Supabase Edge Function: GET /user-preferences
3. Edge Function validates token
4. Edge Function queries Supabase with user's ID
5. Returns preferences JSON
6. Frontend applies layout/theme
```

## Multi-Tenant Isolation

### Tenant Separation Strategy
```
FHIR Data (Multi-tenant with RLS):
- Single Supabase instance per tenant (tenant_a, tenant_b, tenant_c)
- X-TENANT header → Postgres GUC → RLS policies
- Each tenant: separate database connection pool

App Data (Multi-tenant with tenant_id column):
- Single Supabase instance (cliniapp)
- All tables have tenant_id column
- RLS policies: tenant_id = current_tenant()
- User preferences, widgets, pages: filtered by tenant

S3 Files (Multi-tenant with key prefix):
- Bucket structure: /{tenant_id}/{user_id}/{file_id}
- Access control: IAM policies + presigned URLs
- Edge Functions enforce tenant + user ownership
```

## Port Mapping (Local Development)

| Service | Port(s) | Protocol | Access |
|---------|---------|----------|--------|
| CliniDeskUI | 3000, 5173 | HTTP | Public (dev) |
| Keycloak | 8080 | HTTP | Public |
| IBM FHIR | 9443 | HTTPS | Auth required |
| FHIR-MCP | 8000 | HTTP | Auth required |
| AI Agents | 8001 | HTTP | Auth required |
| Supabase API | 54321 | HTTP | Auth required |
| Supabase DB | 54322 | PostgreSQL | Internal |
| Supabase Studio | 54323 | HTTP | Public (dev) |
| LocalStack (S3) | 4566 | HTTP | Internal |
| PgBouncer | 6432 | PostgreSQL | Internal |
| HAProxy | 5433 | PostgreSQL | Internal |
| Redis | 6379 | Redis | Internal |
| Prometheus | 9090 | HTTP | Internal |
| Grafana | 3001 | HTTP | Public (dev) |
| AlertManager | 9093 | HTTP | Internal |

## Environment Configuration Summary

### CliniDeskUI (.env.local)
```bash
VITE_KEYCLOAK_URL=http://localhost:8080
VITE_KEYCLOAK_REALM=clini
VITE_KEYCLOAK_CLIENT_ID=frontend-app

VITE_FHIR_API_URL=https://localhost:9443/fhir-server/api/v4
VITE_MCP_API_URL=http://localhost:8000
VITE_AI_API_URL=http://localhost:8001

VITE_SUPABASE_URL=http://localhost:54321
VITE_SUPABASE_ANON_KEY=<from-supabase>

VITE_S3_ENDPOINT=http://localhost:4566
VITE_S3_BUCKET=clinivault-files
```

### AI Agents (.env.local)
```bash
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=clini
KEYCLOAK_CLIENT_ID=ai-agents
KEYCLOAK_CLIENT_SECRET=ai-agents-secret

FHIR_MCP_URL=http://localhost:8000
FHIR_API_URL=https://localhost:9443/fhir-server/api/v4

SUPABASE_URL=http://localhost:54321
SUPABASE_SERVICE_KEY=<from-supabase>

AWS_S3_ENDPOINT=http://localhost:4566
AWS_S3_BUCKET=clinivault-files
USE_LOCALSTACK=true

OPENAI_API_KEY=sk-your-key
REDIS_URL=redis://localhost:6379
```

## Deployment Steps

See `LOCAL_DEPLOYMENT_GUIDE.md` for complete step-by-step instructions.

## Security Considerations

1. **Authentication**: All APIs require valid Keycloak JWT
2. **Multi-Tenancy**: X-TENANT header + RLS policies enforce isolation
3. **File Access**: Edge Functions validate ownership before S3 access
4. **HTTPS**: FHIR server uses TLS (self-signed cert for local dev)
5. **Secrets**: Never commit .env.local files
6. **Rate Limiting**: AI Agents has 60 req/min limit per user
7. **Session Management**: Redis stores agent sessions (1 hour TTL)

## Monitoring and Observability

- **Prometheus**: Scrapes metrics from all services
- **Grafana**: Dashboards for FHIR, agents, auth, database
- **Structured Logging**: All services log to stdout (JSON format)
- **Health Checks**: Each service has /health endpoint
- **Distributed Tracing**: OpenTelemetry (optional, not enabled by default)

## Scaling Considerations (Future)

- **Horizontal**: Add more FHIR/agent containers behind load balancer
- **Database**: Read replicas for FHIR queries (70% reads)
- **Caching**: Redis for frequently accessed FHIR resources
- **CDN**: CloudFront/CloudFlare for static assets
- **Edge**: Deploy Edge Functions to Supabase cloud regions
- **S3**: Multi-region replication for file redundancy

---

**Version**: 2.0  
**Last Updated**: 2025-01-29  
**Target**: Local development environment
