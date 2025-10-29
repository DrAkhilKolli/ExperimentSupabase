# CliniVault DevOps Infrastructure

This directory contains all infrastructure-as-code, Kubernetes manifests, CI/CD pipelines, and deployment configurations for the CliniVault healthcare platform.

## 📁 Directory Structure

```
devops/
├── terraform/              # AWS infrastructure (EKS, RDS, S3, VPC, IAM)
├── k8s/                    # Kubernetes manifests
│   ├── base/              # Base Kubernetes resources
│   └── overlays/          # Environment-specific overlays
│       ├── production/
│       └── staging/
├── grafana/               # Grafana dashboards and provisioning
├── .env.*.template        # Environment variable templates
├── docker-compose.yml     # Local development stack
├── init-db.sql           # Database initialization
├── init-storage-buckets.sql # Storage schema and RLS policies
├── AWS_EKS_DEPLOYMENT_GUIDE.md # Comprehensive deployment guide
└── DEPLOYMENT_QUICKSTART.md   # Quick start guide
```

## 🚀 Quick Start

### Local Development (Docker Compose)

```bash
# Start all services
docker-compose up -d

# Check service health
docker-compose ps

# View logs
docker-compose logs -f fhir-mcp

# Stop all services
docker-compose down
```

### AWS EKS Production Deployment

See [DEPLOYMENT_QUICKSTART.md](./DEPLOYMENT_QUICKSTART.md) for a quick deployment guide, or [AWS_EKS_DEPLOYMENT_GUIDE.md](./AWS_EKS_DEPLOYMENT_GUIDE.md) for comprehensive documentation.

**Quick Steps:**

1. **Prerequisites**: AWS account, domain name, required tools installed
2. **Configure**: Copy `.env.production.template` and fill in values
3. **Deploy Infrastructure**: Run Terraform to create EKS cluster and resources
4. **Build & Push Image**: Build Docker image and push to ECR
5. **Deploy Application**: Apply Kubernetes manifests
6. **Configure DNS**: Point domains to load balancer
7. **Verify**: Test all endpoints and SSL certificates

Estimated deployment time: **30-40 minutes**

## 📦 What Gets Deployed

### Local Development Stack (Docker Compose)

- **PostgreSQL**: Database with multiple schemas (port 5432)
- **HAPI FHIR Server**: FHIR R4 implementation (port 8090)
- **FHIR-MCP**: MCP protocol server (port 8100)
- **Keycloak**: Identity and access management (port 8080)
- **Supabase**: Complete backend stack (Kong, Auth, Storage, Realtime, etc.)
- **MinIO**: S3-compatible object storage (ports 9000/9001)
- **Prometheus**: Metrics collection (port 9090)
- **Grafana**: Monitoring dashboards (port 3001)
- **Alertmanager**: Alert routing (port 9093)

### Cloud Infrastructure (Terraform)

The realm is **automatically imported** on startup with:
- **Clients**: frontend-app, fhir-mcp, ibm-fhir
- **Roles**: doctor, nurse, patient, admin
- **SMART scopes**: launch, patient/*.read, user/*.read, fhirUser
- **Test users**: doctor1, nurse1, patient1, admin

### Test Credentials

| Username  | Password   | Role    |
|-----------|------------|---------|
| doctor1   | doctor123  | doctor  |
| nurse1    | nurse123   | nurse   |
| patient1  | patient123 | patient |
| admin     | admin123   | admin   |

📖 **See [SMART_ON_FHIR_INTEGRATION.md](./SMART_ON_FHIR_INTEGRATION.md) for complete integration guide**

## Database Setup

The system automatically creates:
- **keycloak schema**: Isolated schema for Keycloak data
- **fhir schema**: Isolated schema for FHIR resources
- **keycloak_user**: Database user with access only to keycloak schema
- **fhir_user**: Database user with access only to fhir schema

### Manual Database Access
```bash
# Connect as postgres superuser
docker compose exec supabase-db psql -U postgres

# Connect as keycloak user
docker compose exec supabase-db psql -U keycloak_user -d postgres

# Connect as fhir user
docker compose exec supabase-db psql -U fhir_user -d postgres
```


- **EKS Cluster**: Kubernetes 1.28 with managed node groups
- **VPC**: 3 AZs with public, private, and database subnets
- **RDS PostgreSQL**: Multi-AZ with automated backups
- **S3 Buckets**: Storage, logs, backups
- **ECR**: Container registry for Docker images
- **IAM Roles**: Service accounts with IRSA
- **KMS Keys**: Encryption for secrets, RDS, S3, EBS
- **Security Groups**: Network isolation and firewall rules

### Kubernetes Applications

- **FHIR Server**: HAPI FHIR R4 (2 replicas)
- **FHIR-MCP**: MCP protocol server (3 replicas with HPA)
- **Keycloak**: Identity and access management (2 replicas)
- **Supabase**: Complete backend stack (Kong, Auth, Storage, Realtime, etc.)
- **MinIO**: S3-compatible object storage
- **Prometheus**: Metrics collection and alerting
- **Grafana**: Monitoring dashboards
- **Alertmanager**: Alert routing and notifications
- **nginx-ingress**: Ingress controller with SSL/TLS
- **cert-manager**: Automatic SSL certificate management
- **external-secrets**: AWS Secrets Manager integration

## 🔐 Security Features

- **Encryption at Rest**: All data encrypted (RDS, S3, EBS, Secrets Manager)
- **Encryption in Transit**: SSL/TLS for all public endpoints
- **Network Isolation**: Private subnets, security groups, network policies
- **IAM Roles**: Least privilege access with IRSA
- **Secret Management**: AWS Secrets Manager with automatic rotation
- **Audit Logging**: EKS audit logs, RDS logs, VPC flow logs
- **Security Scanning**: Trivy, Checkov, Bandit in CI/CD
- **HIPAA Compliance**: Configured for healthcare data requirements

## 📊 Monitoring & Observability

Access Grafana at `http://localhost:3001` (local) or `https://grafana.yourdomain.com` (production).

Default credentials: admin / admin

### Available Dashboards

- **Infrastructure Overview**: Node metrics, resource usage
- **EKS Cluster**: Pod health, deployment status  
- **PostgreSQL Performance**: Query stats, connections, replication lag
- **FHIR Server**: Request rates, response times, errors
- **FHIR-MCP**: API metrics, MCP protocol stats
- **Storage**: S3/MinIO usage, file operations

## 🗄️ Backup & Disaster Recovery

### Automated Backups

- **RDS**: Daily snapshots with 30-day retention
- **Kubernetes**: Daily Velero backups with 30-day retention
- **Application Data**: Daily to S3 with 7-year retention (HIPAA)

### Recovery Procedures

- **RTO**: 4 hours (Recovery Time Objective)
- **RPO**: 1 hour (Recovery Point Objective)

## 💰 Cost Estimates

### Production Environment: ~$900-1200/month

| Component | Cost/Month |
|-----------|-----------|
| EKS Control Plane | $72 |
| EC2 Nodes (3x t3.xlarge) | $300-400 |
| RDS Multi-AZ (db.r6g.xlarge) | $300-350 |
| Storage (EBS + S3) | $150-200 |
| Data Transfer | $50-100 |
| Load Balancers | $20-40 |

### Staging Environment: ~$350-450/month

## 📝 Documentation

- **[AWS_EKS_DEPLOYMENT_GUIDE.md](./AWS_EKS_DEPLOYMENT_GUIDE.md)**: Complete deployment guide
- **[DEPLOYMENT_QUICKSTART.md](./DEPLOYMENT_QUICKSTART.md)**: Quick start guide
- **[STEP7_MONITORING_AUTOSCALING.md](./STEP7_MONITORING_AUTOSCALING.md)**: Monitoring setup
- **[FILE_SHARING_GUIDE.md](./FILE_SHARING_GUIDE.md)**: File sharing management

## 🔧 Maintenance

### Regular Tasks

- **Daily**: Monitor dashboards, review alerts
- **Weekly**: Review logs, check backups, security scans
- **Monthly**: Update images, rotate secrets, test DR, optimize costs

## 🆘 Troubleshooting

```bash
# Check all resources
kubectl get all -n clinivault

# View logs
kubectl logs -f deployment/fhir-mcp -n clinivault

# Debug pod
kubectl describe pod POD_NAME -n clinivault
```

See [AWS_EKS_DEPLOYMENT_GUIDE.md](./AWS_EKS_DEPLOYMENT_GUIDE.md#troubleshooting) for detailed troubleshooting.

---

**For complete deployment instructions, see [AWS_EKS_DEPLOYMENT_GUIDE.md](./AWS_EKS_DEPLOYMENT_GUIDE.md)**


## Access Points

- **Frontend**: http://localhost:3000
- **Keycloak Admin**: http://localhost:8080 (admin/admin)
- **IBM FHIR Server**: https://localhost:9443/fhir-server/api/v4
- **FHIR-MCP API**: http://localhost:8000
- **Database**: localhost:5432 (postgres/postgres)

## Health Checks

All services include health checks for proper startup sequencing:
- Database readiness check
- Keycloak availability check
- IBM FHIR Server metadata endpoint check

## Volumes

- `supabase_data`: Persistent PostgreSQL data storage
- `fhir_data`: IBM FHIR Server data and configuration

## Network

All services communicate through the `internal` bridge network with proper service dependencies.

## Security Features

- **Schema Isolation**: Separate schemas for different services
- **User Privilege Separation**: Each service has its own database user
- **Restricted Access**: Users cannot access public schema or other schemas
- **Health Monitoring**: Comprehensive health checks for all services

## Development

### Rebuild Services
```bash
docker compose up --build
```

### View Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f keycloak
```

### Service Status
```bash
docker compose ps
```

## Production Deployment

For production, consider:
1. Using external managed databases
2. Implementing proper TLS certificates
3. Setting up proper backup strategies
4. Using Docker secrets for sensitive data
5. Implementing monitoring and alerting