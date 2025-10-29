# AWS EKS Deployment - Quick Start

This is a condensed version of the comprehensive deployment guide. For detailed instructions, see [AWS_EKS_DEPLOYMENT_GUIDE.md](./AWS_EKS_DEPLOYMENT_GUIDE.md).

## Prerequisites

- AWS Account with admin access
- Domain name
- Tools: AWS CLI, kubectl, terraform, helm

## Deployment Steps

### 1. Configure Environment

```bash
# Clone repository
git clone https://github.com/yourorg/clinivault.git
cd clinivault/devops

# Copy and edit environment file
cp .env.production.template .env.production
vi .env.production  # Update with your values
```

### 2. Create Terraform Backend

```bash
# Create S3 bucket for state
aws s3 mb s3://clinivault-terraform-state --region us-east-1
aws s3api put-bucket-versioning --bucket clinivault-terraform-state \
  --versioning-configuration Status=Enabled

# Create DynamoDB table for locking
aws dynamodb create-table \
  --table-name clinivault-terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
```

### 3. Deploy Infrastructure

```bash
cd terraform

# Initialize and apply
terraform init
terraform plan -out=tfplan
terraform apply tfplan  # Takes ~20 minutes

# Configure kubectl
aws eks update-kubeconfig --region us-east-1 --name clinivault
kubectl get nodes  # Verify cluster access
```

### 4. Build and Push Docker Image

```bash
cd ../../FHIR-MCP

# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

# Build and push
docker build -t fhir-mcp:latest .
docker tag fhir-mcp:latest YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/clinivault/fhir-mcp:latest
docker push YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/clinivault/fhir-mcp:latest
```

### 5. Deploy Application

```bash
cd ../devops/k8s

# Update domain names in base/ingress.yaml
vi base/ingress.yaml  # Replace yourdomain.com

# Deploy
kubectl apply -k overlays/production

# Watch deployment
kubectl get pods -n clinivault -w
```

### 6. Configure DNS

Get load balancer hostname:
```bash
kubectl get svc -n ingress-nginx ingress-nginx-controller \
  -o jsonpath='{.status.loadBalancer.ingress[0].hostname}'
```

Create DNS records (CNAME or ALIAS) pointing to the LB hostname:
- fhir.yourdomain.com
- mcp.yourdomain.com
- keycloak.yourdomain.com
- api.yourdomain.com
- grafana.yourdomain.com
- (see full list in deployment guide)

### 7. Verify Deployment

```bash
# Check SSL certificate (after DNS propagates)
kubectl get certificate -n clinivault

# Test endpoints
curl -I https://fhir.yourdomain.com/fhir/metadata
curl https://mcp.yourdomain.com/api/v1/health
curl -I https://keycloak.yourdomain.com

# Access monitoring
open https://grafana.yourdomain.com
# Login: admin / (get password with: kubectl get secret grafana-secret -n clinivault -o jsonpath='{.data.admin-password}' | base64 -d)
```

## Key Services

| Service | URL | Purpose |
|---------|-----|---------|
| FHIR Server | https://fhir.yourdomain.com/fhir | HAPI FHIR R4 API |
| FHIR-MCP | https://mcp.yourdomain.com/api/v1 | MCP Protocol Server |
| Keycloak | https://keycloak.yourdomain.com | Identity Management |
| Grafana | https://grafana.yourdomain.com | Monitoring Dashboards |
| Prometheus | https://prometheus.yourdomain.com | Metrics Collection |
| MinIO Console | https://minio-console.yourdomain.com | Object Storage UI |

## Common Commands

```bash
# View all resources
kubectl get all -n clinivault

# Check logs
kubectl logs -f deployment/fhir-mcp -n clinivault

# Scale deployment
kubectl scale deployment fhir-mcp --replicas=5 -n clinivault

# Restart deployment
kubectl rollout restart deployment/fhir-mcp -n clinivault

# Port forward for debugging
kubectl port-forward svc/fhir-mcp 8100:8100 -n clinivault
```

## Backup Configuration

Backups are automated via GitHub Actions (daily at 2 AM UTC):
- Database: Snapshot to S3
- Kubernetes: Velero backup to S3
- Retention: 30 days (standard), 90 days (weekly full backup)

## CI/CD Setup

Configure GitHub repository secrets:
```
AWS_ROLE_ARN=arn:aws:iam::ACCOUNT_ID:role/GitHubActionsRole
AWS_REGION=us-east-1
SLACK_WEBHOOK=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

Push to `main` triggers production deployment.
Push to `staging` triggers staging deployment.

## Troubleshooting

**Pods not starting?**
```bash
kubectl describe pod POD_NAME -n clinivault
kubectl logs POD_NAME -n clinivault
```

**Certificate issues?**
```bash
kubectl describe certificate clinivault-tls -n clinivault
kubectl logs -n cert-manager deployment/cert-manager
```

**Database connection issues?**
```bash
kubectl exec -it postgres-0 -n clinivault -- psql -U postgres
```

## Cost Estimate

Estimated monthly costs for production:
- EKS Cluster: $72 (control plane)
- EC2 Instances: $200-400 (3-5 t3.xlarge nodes)
- RDS PostgreSQL: $250-350 (db.r6g.xlarge Multi-AZ)
- Data Transfer: $50-100
- Storage (EBS + S3): $100-200
- Load Balancers: $20-40
- **Total: ~$700-1200/month**

Cost optimization:
- Use Spot instances for dev/staging
- Enable cluster autoscaler
- Review unused resources weekly
- Use S3 lifecycle policies

## Support

- **Full Documentation**: [AWS_EKS_DEPLOYMENT_GUIDE.md](./AWS_EKS_DEPLOYMENT_GUIDE.md)
- **GitHub Issues**: Report bugs or request features
- **Monitoring**: Check Grafana dashboards
- **Logs**: CloudWatch Logs and kubectl logs

---

**🚀 Ready to deploy!** Follow the steps above for a production-grade deployment in ~30-40 minutes.
