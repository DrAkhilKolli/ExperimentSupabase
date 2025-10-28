# CliniVault - Complete Healthcare Platform

Production-ready, multi-tenant healthcare platform with AI-powered clinical workflows, FHIR R4 compliance, and secure file management.

## 🌟 Features

- ✅ **Multi-Tenant Architecture**: Secure tenant isolation with RLS policies
- ✅ **SMART-on-FHIR**: OAuth2/OIDC authentication via Keycloak
- ✅ **AI Agents**: LangGraph-based intelligent assistants (6 types)
- ✅ **FHIR R4 API**: LinuxForHealth/IBM FHIR server
- ✅ **File Storage**: AWS S3 with presigned URLs
- ✅ **Modern Frontend**: React + TypeScript + Vite
- ✅ **Edge Functions**: Supabase Deno functions
- ✅ **High Availability**: Connection pooling, read replicas, monitoring

## 🏗️ Architecture

```
Frontend (CliniDeskUI) → Keycloak → API Layer (FHIR, MCP, AI) → Storage (PostgreSQL, S3)
```

See `INTEGRATION_SUMMARY.md` for complete architecture diagrams and data flows.

## 🚀 Quick Start (30 minutes)

```bash
# 1. Start all services
cd devops
./scripts/quick-start.sh

# 2. Start frontend
cd ../CliniDeskUI-main
cp .env.local.integrated .env.local
npm install && npm run dev

# 3. Open browser
open http://localhost:3000
```

**Default credentials**: patient001 / Patient123!

See `devops/LOCAL_DEPLOYMENT_GUIDE.md` for detailed setup instructions.

## 📁 Project Structure

```
clinivault.code-workspace/
├── CliniDeskUI-main/          # React frontend application
│   ├── src/services/          # API clients (FHIR, MCP, AI, Keycloak)
│   ├── src/components/        # UI components
│   └── .env.local.integrated  # Environment configuration
├── ai-agents/                 # NEW: LangGraph AI agents service
│   ├── src/                   # FastAPI application
│   ├── pyproject.toml         # Poetry dependencies
│   └── Dockerfile             # Container image
├── FHIR-main/                 # LinuxForHealth FHIR server
│   ├── fhir-server/           # FHIR R4 server
│   └── interceptors/          # Multi-tenant interceptor
├── FHIR-MCP/                  # Model Context Protocol server
│   └── src/fhir_mcp/          # MCP tools for AI agents
├── keycloak-main/             # Keycloak identity provider
│   └── realm-config/          # Realm configuration (clini)
├── supabase-master/           # Database and edge functions
│   ├── migrations/            # FHIR schema + RLS policies
│   ├── migrations-app/        # App data schema (NEW)
│   └── functions/             # Edge functions (NEW)
└── devops/                    # Deployment and operations
    ├── docker-compose.production.yml  # Production services
    ├── docker-compose.local.yml       # Local dev services (NEW)
    ├── scripts/               # Deployment scripts
    └── *.md                   # Documentation
```

## 🔑 Key Services

| Service | Port | Description |
|---------|------|-------------|
| Frontend | 3000 | React web application |
| Keycloak | 8080 | Authentication & user management |
| IBM FHIR | 9443 | FHIR R4 API server |
| FHIR-MCP | 8000 | MCP tools for AI agents |
| AI Agents | 8001 | LangGraph intelligent assistants |
| Edge Functions | 54321 | Serverless functions |
| PostgreSQL | 54322 | FHIR + App data |
| LocalStack | 4566 | S3 mock for local dev |
| Grafana | 3001 | Monitoring dashboards |

## 🤖 AI Agents

6 intelligent agent types powered by LangGraph:

1. **Diagnostic Assistant** - Differential diagnosis, clinical decision support
2. **Clinical Documentation** - SOAP notes, discharge summaries, referrals
3. **Patient Education** - Personalized health information
4. **Medical Coding** - ICD-10, CPT code suggestions
5. **Drug Interaction Checker** - Medication safety analysis
6. **Treatment Planning** - Evidence-based care plans

All agents integrate with FHIR-MCP for real-time patient data access.

## 📊 Tech Stack

### Frontend
- React 18
- TypeScript
- Vite
- TailwindCSS + Radix UI
- Axios
- Keycloak JS

### Backend
- IBM FHIR Server (Java)
- FHIR-MCP (Python)
- AI Agents (Python + LangGraph + FastAPI)
- Supabase Edge Functions (Deno)

### Storage
- PostgreSQL 15 (Supabase)
- AWS S3 (LocalStack for dev)
- Redis 7

### Infrastructure
- Docker + Docker Compose
- PgBouncer (connection pooling)
- HAProxy (load balancing)
- Prometheus + Grafana (monitoring)

### Authentication
- Keycloak 24
- SMART-on-FHIR OAuth2
- JWT tokens (RS256)

## 🔐 Security

- **Multi-Tenant Isolation**: PostgreSQL RLS policies
- **Authentication**: Keycloak OIDC with MFA support
- **Authorization**: Role-based access control (RBAC)
- **File Security**: Presigned URLs, 1-hour expiry
- **Encryption**: TLS/SSL for all connections
- **Audit Logging**: HIPAA-compliant access logs

## 📝 Documentation

- **INTEGRATION_SUMMARY.md** - Complete integration overview (START HERE)
- **devops/LOCAL_DEPLOYMENT_GUIDE.md** - Step-by-step setup
- **devops/LOCAL_DEPLOYMENT_ARCHITECTURE.md** - System architecture
- **devops/MULTI_TENANT_ARCHITECTURE_SUMMARY.md** - Multi-tenant design
- **devops/MULTI_TENANT_TESTING.md** - API testing guide
- **devops/DEPLOYMENT_CHECKLIST.md** - Production deployment
- **devops/QUICK_REFERENCE.md** - Command cheat sheet
- **ai-agents/README.md** - AI agents documentation

## 🧪 Testing

### Health Checks
```bash
curl http://localhost:8080/health         # Keycloak
curl -k https://localhost:9443/...        # FHIR
curl http://localhost:8001/health         # AI Agents
```

### Get Token
```bash
export TOKEN=$(curl -s -X POST http://localhost:8080/realms/clini/protocol/openid-connect/token \
  -d "client_id=frontend-app" \
  -d "username=patient001" \
  -d "password=Patient123!" \
  -d "grant_type=password" | jq -r '.access_token')
```

### Query FHIR
```bash
curl -k https://localhost:9443/fhir-server/api/v4/Patient \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-TENANT: tenant_a"
```

### Invoke AI Agent
```bash
curl -X POST http://localhost:8001/api/v1/agents/invoke \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-TENANT: tenant_a" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_type": "diagnostic_assistant",
    "input": "Patient with fever and cough",
    "patient_id": "123"
  }'
```

See `devops/MULTI_TENANT_TESTING.md` for comprehensive test scenarios.

## 🌐 Deployment

### Local Development
```bash
cd devops
./scripts/quick-start.sh
```

### Production
```bash
cd devops
docker-compose -f docker-compose.production.yml up -d
```

See `devops/DEPLOYMENT_CHECKLIST.md` for production deployment steps.

## 📈 Monitoring

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)
- **Supabase Studio**: http://localhost:54323

Pre-configured dashboards for:
- FHIR API metrics
- AI agent performance
- Database connections
- Authentication flows
- File upload/download

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see LICENSE files in individual projects.

## 🆘 Support

- **Email**: akhil@clinivault.com
- **Documentation**: See above list
- **Issues**: GitHub Issues (per project)
- **API Docs**: 
  - http://localhost:8001/docs (AI Agents)
  - https://localhost:9443/fhir-server/api/v4/docs (FHIR)

## 🎯 Roadmap

### Q1 2025 ✅
- [x] Multi-tenant FHIR architecture
- [x] Keycloak integration
- [x] AI agents framework
- [x] File storage with S3
- [x] Edge functions
- [x] Local development environment

### Q2 2025
- [ ] Complete all 6 AI agent implementations
- [ ] Mobile app (React Native)
- [ ] Advanced FHIR operations (bundles, transactions)
- [ ] Clinical decision support (CDS Hooks)
- [ ] Terminology service integration

### Q3 2025
- [ ] Multi-region deployment
- [ ] Advanced analytics dashboards
- [ ] Patient portal
- [ ] Telemedicine integration
- [ ] Marketplace for widgets/agents

### Q4 2025
- [ ] FHIR R5 migration
- [ ] HL7 v2 gateway
- [ ] Machine learning models
- [ ] Blockchain audit trail
- [ ] SOC 2 Type II certification

## 🙏 Acknowledgments

- **LinuxForHealth** - IBM FHIR Server
- **Keycloak** - Identity and access management
- **Supabase** - Open source Firebase alternative
- **LangChain** - LLM orchestration framework
- **Anthropic/OpenAI** - LLM providers

---

**Status**: ✅ Ready for Production  
**Version**: 2.0  
**Last Updated**: 2025-01-29  
**Maintained by**: Dr. Akhil Kolli

**⭐ Star this project if you find it useful!**
