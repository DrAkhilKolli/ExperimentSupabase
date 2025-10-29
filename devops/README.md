# CliniVault DevOps

This directory contains all deployment configurations, scripts, and documentation for the CliniVault platform.

## 📁 Directory Structure

```
devops/
├── local/                          # Local development deployment
│   ├── LOCAL_DEPLOYMENT_GUIDE.md  # Complete local setup guide
│   ├── docker-compose.yml          # Main compose file
│   ├── .env.example                # Environment template
│   ├── kong.yml                    # API Gateway config
│   ├── prometheus.yml              # Metrics collection
│   ├── alertmanager.yml            # Alert routing
│   ├── functions/                  # Edge functions
│   ├── keycloak-config/            # Realm configurations
│   ├── fhir-config/                # FHIR server config
│   └── grafana/                    # Dashboards
│
├── cloud/                          # Cloud production deployment
│   ├── CLOUD_DEPLOYMENT_GUIDE.md  # Complete AWS EKS guide
│   ├── helm/                       # Helm charts
│   │   └── clinivault/
│   │       ├── Chart.yaml
│   │       ├── values.yaml
│   │       ├── values-production.yaml
│   │       └── templates/
│   ├── kubernetes/                 # Raw K8s manifests
│   ├── cloudformation/             # AWS CFN templates
│   ├── monitoring/                 # Cloud monitoring
│   └── security/                   # Network policies, RBAC
│
├── scripts/                        # Utility scripts
│   ├── build-all.sh               # Build & push all images
│   ├── test-integration.sh        # Integration tests
│   └── start-stack.sh             # Quick local start
│
└── monitoring/                     # Monitoring configs
    ├── prometheus.yml
    ├── alert_rules.yml
    ├── alertmanager.yml
    └── grafana/

```

## 🚀 Quick Start

### Local Development

**Prerequisites**: Docker Desktop (8GB+ RAM), Docker Compose v2.0+

```bash
# Navigate to local directory
cd devops/local

# Copy environment template
cp .env.example .env

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

**Access Services**:
- Supabase Studio: http://localhost:54323
- Keycloak Admin: http://localhost:8080 (admin/admin)
- FHIR Server: http://localhost:8090/fhir
- FHIR-MCP API: http://localhost:8100/api/v1
- Grafana: http://localhost:3001 (admin/admin)
- MinIO Console: http://localhost:9001 (minioadmin/minioadmin)

**Read the full guide**: [Local Deployment Guide](local/LOCAL_DEPLOYMENT_GUIDE.md)

### Cloud Production

**Prerequisites**: AWS CLI, kubectl, eksctl, Helm 3.12+

```bash
# Navigate to cloud directory
cd devops/cloud

# Build and push images
cd ../scripts
./build-all.sh

# Deploy to EKS with Helm
cd ../cloud/helm
helm install clinivault ./clinivault \
  --namespace production \
  --create-namespace \
  --values clinivault/values-production.yaml
```

**Read the full guide**: [Cloud Deployment Guide](cloud/CLOUD_DEPLOYMENT_GUIDE.md)

## 📚 Documentation

### Deployment Guides
- **[Local Deployment](local/LOCAL_DEPLOYMENT_GUIDE.md)** - Complete guide for Docker Compose local development
- **[Cloud Deployment](cloud/CLOUD_DEPLOYMENT_GUIDE.md)** - Complete guide for AWS EKS production deployment

### Build & CI/CD
- **[Docker Build Guide](DOCKER_BUILD_GUIDE.md)** - Custom image building and ECR registry
- **[GitHub Actions](../.github/workflows/build-and-push.yml)** - Automated CI/CD pipeline

### Architecture
- **Local Architecture**: 7-layer Docker Compose stack with Supabase, Keycloak, FHIR, monitoring
- **Cloud Architecture**: Kubernetes-based with EKS, RDS, S3, ALB, autoscaling

## 🏗️ Architecture Overview

### Local Development Stack

```
┌─────────────────────────────────────────────┐
│  Layer 7: Monitoring (Prometheus, Grafana) │
├─────────────────────────────────────────────┤
│  Layer 6: FHIR-MCP (Model Context Protocol)│
├─────────────────────────────────────────────┤
│  Layer 5: Edge Functions                    │
├─────────────────────────────────────────────┤
│  Layer 4: Auth Integration (Keycloak SSO)   │
├─────────────────────────────────────────────┤
│  Layer 3: FHIR Server (HAPI FHIR)          │
├─────────────────────────────────────────────┤
│  Layer 2: Keycloak (Identity Management)    │
├─────────────────────────────────────────────┤
│  Layer 1: Supabase Core (Database, Storage) │
└─────────────────────────────────────────────┘
```

### Cloud Production Architecture

```
Route 53 → ALB → EKS Cluster (Multi-AZ)
                  ├── FHIR Server (HPA: 2-20)
                  ├── Keycloak (HPA: 2-10)
                  ├── FHIR-MCP (HPA: 3-20)
                  └── Supabase Stack
                  ↓
                AWS Services
                  ├── RDS PostgreSQL (Multi-AZ)
                  ├── S3 (Storage & Backups)
                  └── ECR (Container Registry)
```

## 🛠️ Key Components

### Core Services

1. **Supabase Core**
   - PostgreSQL database
   - Kong API Gateway
   - PostgREST (Auto REST API)
   - Realtime WebSocket
   - Storage API
   - Auth Service (GoTrue)
   - Studio (Admin UI)

2. **Keycloak**
   - Identity & Access Management
   - OAuth2/OIDC provider
   - Custom CliniVault theme
   - Realm auto-import

3. **FHIR Server**
   - Custom HAPI FHIR build
   - PostgreSQL backend
   - Keycloak OAuth2 integration
   - FHIR R4 API

4. **FHIR-MCP**
   - Model Context Protocol
   - FHIR resource management
   - Clinical Decision Support
   - Bulk operations
   - Terminology services

5. **Storage**
   - MinIO (Local S3-compatible)
   - AWS S3 (Production)

6. **Monitoring**
   - Prometheus (metrics)
   - Grafana (dashboards)
   - Alertmanager (notifications)
   - CloudWatch (AWS)

## 🔐 Security

### Local Development
- Default passwords in `.env` file
- Self-signed certificates
- No production secrets

### Cloud Production
- AWS Secrets Manager
- IRSA (IAM Roles for Service Accounts)
- Network policies
- Pod Security Standards
- ACM certificates
- Security groups
- Encryption at rest (EBS, S3, RDS)

## 📊 Monitoring

### Metrics Collected
- FHIR API requests & latency
- Keycloak authentication events
- Database connections & performance
- Container resource usage
- Application health checks

### Dashboards
- CliniVault Overview
- FHIR Server Performance
- Database Performance
- Container Resources
- Kubernetes Cluster Health

### Alerts
- Service down
- High error rate
- Resource exhaustion
- Database connection issues
- Certificate expiration

## 🔧 Configuration

### Environment Variables

**Local** (`.env` file):
```bash
# Database
POSTGRES_PASSWORD=devpassword123

# Keycloak
KEYCLOAK_ADMIN=admin
KEYCLOAK_ADMIN_PASSWORD=admin

# JWT
JWT_SECRET=super-secret-jwt-token-32-chars

# Supabase Keys (dev only)
SUPABASE_ANON_KEY=eyJ...
SUPABASE_SERVICE_KEY=eyJ...
```

**Cloud** (Kubernetes Secrets):
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: clinivault-secrets
type: Opaque
data:
  database-password: <base64>
  keycloak-admin-password: <base64>
  jwt-secret: <base64>
```

## 🧪 Testing

### Local Testing

```bash
# Run integration tests
./devops/scripts/test-integration.sh

# Test specific service
docker-compose exec fhir-mcp pytest tests/ -v

# Check service health
curl http://localhost:8090/fhir/metadata
curl http://localhost:8100/api/v1/health
```

### Production Testing

```bash
# Smoke tests after deployment
kubectl run -it --rm debug \
  --image=curlimages/curl \
  --restart=Never \
  -- curl https://fhir.clinivault.com/fhir/metadata

# Load testing
k6 run devops/cloud/tests/load-test.js
```

## 📦 Image Registry

### Local Development
- Images built locally from source
- No registry required

### Cloud Production
- Amazon ECR (Elastic Container Registry)
- Three repositories:
  - `clinivault/hapi-fhir-server`
  - `clinivault/keycloak`
  - `clinivault/fhir-mcp`
- Image scanning enabled
- Vulnerability reports in AWS Security Hub

### Building Images

```bash
# Build all images locally
cd devops/scripts
./build-all.sh

# Or use GitHub Actions
# Push to main branch → automatic build & deploy
```

## 🚦 CI/CD Pipeline

### GitHub Actions Workflow

**Triggers**:
- Push to `main` → Deploy to production
- Push to `develop` → Deploy to staging
- Pull request → Build & test
- Manual dispatch → Custom version

**Jobs**:
1. **build-fhir-server** - Maven build, test, Trivy scan, push to ECR
2. **build-keycloak** - Docker build, Trivy scan, push to ECR
3. **build-fhir-mcp** - Python test with pytest & coverage, Trivy scan, push to ECR
4. **deploy-production** - Helm upgrade to EKS, smoke tests, Slack notification

**Security**:
- OIDC authentication to AWS (no access keys)
- Trivy security scanning
- SARIF upload to GitHub Security
- Secrets stored in GitHub Secrets

## 🔄 Scaling

### Horizontal Pod Autoscaling (HPA)

```yaml
fhirServer:
  autoscaling:
    minReplicas: 2
    maxReplicas: 20
    targetCPU: 70
    targetMemory: 80
```

### Cluster Autoscaling
- Node groups scale from 3 to 10 nodes
- Spot instances for non-critical workloads
- Multi-AZ for high availability

## 💾 Backup & Recovery

### Database Backups
- **RDS**: Automated daily backups (30-day retention)
- **Local**: PostgreSQL dumps via cron

### Application Backups
- **Velero**: Kubernetes resource backups
- **S3 Lifecycle**: Transition to Glacier after 90 days

### Disaster Recovery
- **RTO**: 4 hours
- **RPO**: 15 minutes
- Recovery tested quarterly

## 🆘 Troubleshooting

### Common Issues

**Services won't start**:
```bash
# Check logs
docker-compose logs <service>

# Check resources
docker stats

# Restart service
docker-compose restart <service>
```

**Database connection errors**:
```bash
# Verify DB is running
docker-compose ps supabase-db

# Check credentials
grep POSTGRES .env

# Test connection
docker-compose exec supabase-db psql -U postgres -d postgres
```

**Out of memory**:
```bash
# Increase Docker Desktop memory
# Settings → Resources → Memory: 8GB+

# Or stop unused services
docker-compose stop monitoring
```

**For detailed troubleshooting**, see:
- [Local Troubleshooting](local/LOCAL_DEPLOYMENT_GUIDE.md#troubleshooting)
- [Cloud Troubleshooting](cloud/CLOUD_DEPLOYMENT_GUIDE.md#troubleshooting)

## 📞 Support

- **Issues**: https://github.com/DrAkhilKolli/clinivault-platform/issues
- **Discussions**: https://github.com/DrAkhilKolli/clinivault-platform/discussions
- **Email**: devops@clinivault.com
- **Documentation**: https://docs.clinivault.com

## 📝 License

CliniVault Platform - Copyright © 2024 Dr. Akhil Kolli

## 🤝 Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for development setup and contribution guidelines.

---

**Quick Links**:
- [Local Deployment Guide](local/LOCAL_DEPLOYMENT_GUIDE.md)
- [Cloud Deployment Guide](cloud/CLOUD_DEPLOYMENT_GUIDE.md)
- [Docker Build Guide](DOCKER_BUILD_GUIDE.md)
- [GitHub Actions](../.github/workflows/build-and-push.yml)
