# AWS EKS Deployment Guide for CliniVault

This comprehensive guide covers the complete deployment process for CliniVault healthcare platform on AWS EKS with production-grade configurations including SSL/TLS, monitoring, auto-scaling, and HIPAA compliance.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Architecture Overview](#architecture-overview)
3. [Pre-Deployment Preparation](#pre-deployment-preparation)
4. [Terraform Infrastructure Setup](#terraform-infrastructure-setup)
5. [Kubernetes Deployment](#kubernetes-deployment)
6. [SSL/TLS Configuration](#ssltls-configuration)
7. [DNS Setup](#dns-setup)
8. [Secrets Management](#secrets-management)
9. [Monitoring and Observability](#monitoring-and-observability)
10. [Backup and Disaster Recovery](#backup-and-disaster-recovery)
11. [CI/CD Pipeline](#cicd-pipeline)
12. [Security Hardening](#security-hardening)
13. [Troubleshooting](#troubleshooting)
14. [Maintenance](#maintenance)

## Prerequisites

### Required Tools

Install the following tools on your local machine:

```bash
# AWS CLI
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Terraform
wget https://releases.hashicorp.com/terraform/1.5.0/terraform_1.5.0_linux_amd64.zip
unzip terraform_1.5.0_linux_amd64.zip
sudo mv terraform /usr/local/bin/

# Helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# eksctl
curl --silent --location "https://github.com/weaveworks/eksctl/releases/latest/download/eksctl_$(uname -s)_amd64.tar.gz" | tar xz -C /tmp
sudo mv /tmp/eksctl /usr/local/bin

# kustomize
curl -s "https://raw.githubusercontent.com/kubernetes-sigs/kustomize/master/hack/install_kustomize.sh" | bash
sudo mv kustomize /usr/local/bin/
```

### AWS Account Requirements

- AWS Account with administrator access
- AWS CLI configured with appropriate credentials
- Domain name registered (Route 53 or external registrar)
- SSL certificate or Let's Encrypt setup
- Budget for AWS resources (estimated $500-2000/month for production)

### Resource Requirements

Minimum production setup:
- **EKS Cluster**: 3 t3.xlarge nodes (4 vCPU, 16 GB RAM each)
- **RDS PostgreSQL**: db.r6g.xlarge (4 vCPU, 32 GB RAM)
- **Storage**: 200+ GB across EBS volumes and S3 buckets
- **Load Balancers**: Network Load Balancer for ingress
- **VPC**: 3 Availability Zones with NAT Gateways

## Architecture Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         AWS Cloud                                │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                     Route 53 DNS                           │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              ACM / cert-manager (SSL/TLS)                  │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │           Network Load Balancer (nginx-ingress)            │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    EKS Cluster (3 AZs)                     │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐           │  │
│  │  │ FHIR Server│  │  FHIR-MCP  │  │  Keycloak  │           │  │
│  │  └────────────┘  └────────────┘  └────────────┘           │  │
│  │  ┌────────────────────────────────────────────┐           │  │
│  │  │     Supabase Services (Kong, Auth, etc)    │           │  │
│  │  └────────────────────────────────────────────┘           │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐           │  │
│  │  │Prometheus  │  │  Grafana   │  │ MinIO/S3   │           │  │
│  │  └────────────┘  └────────────┘  └────────────┘           │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │            RDS PostgreSQL (Multi-AZ)                       │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │         S3 Buckets (Storage, Logs, Backups)                │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Component Breakdown

| Component | Purpose | High Availability |
|-----------|---------|-------------------|
| **EKS Cluster** | Kubernetes orchestration | 3 AZs, Auto-scaling |
| **FHIR Server** | HAPI FHIR R4 implementation | 2+ replicas |
| **FHIR-MCP** | MCP protocol server | 3+ replicas with HPA |
| **Keycloak** | Identity and Access Management | 2+ replicas |
| **Supabase** | Backend services | Multiple replicas per service |
| **RDS PostgreSQL** | Primary database | Multi-AZ with read replica |
| **MinIO/S3** | Object storage | StatefulSet with persistence |
| **Prometheus** | Metrics collection | Single instance with persistence |
| **Grafana** | Monitoring dashboards | Single instance with persistence |
| **nginx-ingress** | Ingress controller | Multiple replicas |
| **cert-manager** | SSL certificate management | Single instance |

## Pre-Deployment Preparation

### 1. Clone Repository

```bash
git clone https://github.com/yourorg/clinivault.git
cd clinivault
```

### 2. Configure Environment Variables

```bash
# Copy environment template
cp devops/.env.production.template devops/.env.production

# Edit with your values
vi devops/.env.production
```

Key variables to configure:

```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCOUNT_ID=123456789012

# Domain Configuration
DOMAIN_NAME=yourdomain.com
ADMIN_EMAIL=admin@yourdomain.com

# Cluster Configuration
CLUSTER_NAME=clinivault
CLUSTER_VERSION=1.28

# Database Configuration
DB_INSTANCE_CLASS=db.r6g.xlarge
```

### 3. Generate Secrets

Generate secure passwords and keys:

```bash
# PostgreSQL password
openssl rand -base64 32

# JWT secret (64 characters)
openssl rand -hex 32

# Keycloak admin password
openssl rand -base64 32

# MinIO credentials
openssl rand -base64 32

# Grafana admin password
openssl rand -base64 32
```

Store these securely in AWS Secrets Manager or a password manager.

### 4. Configure AWS Credentials

```bash
# Configure AWS CLI
aws configure

# Verify access
aws sts get-caller-identity
```

### 5. Create S3 Backend for Terraform State

```bash
# Create S3 bucket for Terraform state
aws s3 mb s3://clinivault-terraform-state --region us-east-1

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket clinivault-terraform-state \
  --versioning-configuration Status=Enabled

# Enable encryption
aws s3api put-bucket-encryption \
  --bucket clinivault-terraform-state \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'

# Create DynamoDB table for state locking
aws dynamodb create-table \
  --table-name clinivault-terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region us-east-1
```

## Terraform Infrastructure Setup

### 1. Initialize Terraform

```bash
cd devops/terraform

# Initialize backend
terraform init

# Validate configuration
terraform validate

# Format code
terraform fmt -recursive
```

### 2. Plan Infrastructure

```bash
# Create execution plan
terraform plan -out=tfplan

# Review the plan
terraform show tfplan
```

Expected resources to be created:
- VPC with 3 AZs (public, private, database subnets)
- EKS Cluster with managed node groups
- RDS PostgreSQL Multi-AZ
- S3 buckets (storage, logs, backups)
- ECR repository for container images
- IAM roles and policies
- KMS keys for encryption
- Security groups and network ACLs

### 3. Apply Infrastructure

```bash
# Apply the plan (will take 15-20 minutes)
terraform apply tfplan

# Save outputs
terraform output > ../terraform-outputs.txt
```

### 4. Configure kubectl

```bash
# Update kubeconfig
aws eks update-kubeconfig \
  --region us-east-1 \
  --name clinivault

# Verify connection
kubectl get nodes
kubectl get namespaces
```

Expected output:
```
NAME                                       STATUS   ROLES    AGE   VERSION
ip-10-0-1-123.us-east-1.compute.internal   Ready    <none>   5m    v1.28.x
ip-10-0-2-123.us-east-1.compute.internal   Ready    <none>   5m    v1.28.x
ip-10-0-3-123.us-east-1.compute.internal   Ready    <none>   5m    v1.28.x
```

### 5. Install Required Helm Charts

Terraform will automatically install:
- AWS Load Balancer Controller
- nginx-ingress-controller
- cert-manager
- external-secrets operator
- metrics-server
- EBS CSI Driver

Verify installations:

```bash
# Check helm releases
helm list -A

# Verify pods
kubectl get pods -n kube-system
kubectl get pods -n ingress-nginx
kubectl get pods -n cert-manager
kubectl get pods -n external-secrets-system
```

## Kubernetes Deployment

### 1. Build and Push Docker Image

```bash
cd ../../FHIR-MCP

# Get ECR login
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  123456789012.dkr.ecr.us-east-1.amazonaws.com

# Build image
docker build -t fhir-mcp:latest .

# Tag image
docker tag fhir-mcp:latest \
  123456789012.dkr.ecr.us-east-1.amazonaws.com/clinivault/fhir-mcp:latest

# Push image
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/clinivault/fhir-mcp:latest
```

### 2. Configure Secrets

#### Option A: Using AWS Secrets Manager (Recommended)

Secrets are automatically pulled using external-secrets operator configured by Terraform.

Verify SecretStore:

```bash
kubectl get secretstore -n clinivault
kubectl get externalsecret -n clinivault
```

#### Option B: Manual Secret Creation

```bash
# Create namespace
kubectl create namespace clinivault

# Create postgres secret
kubectl create secret generic postgres-secret \
  --from-literal=postgres-password='YOUR_SECURE_PASSWORD' \
  -n clinivault

# Create other secrets similarly
kubectl create secret generic minio-secret \
  --from-literal=minio-root-password='YOUR_MINIO_PASSWORD' \
  --from-literal=minio-access-key='minioadmin' \
  --from-literal=minio-secret-key='YOUR_SECRET_KEY' \
  -n clinivault
```

### 3. Update Kustomization with Your Values

```bash
cd ../devops/k8s/overlays/production

# Edit kustomization.yaml
vi kustomization.yaml
```

Update:
- Domain names in ConfigMaps
- Image tags
- Resource limits as needed

### 4. Deploy Application

```bash
# Deploy all resources
kubectl apply -k overlays/production

# Watch deployment progress
kubectl get pods -n clinivault -w
```

### 5. Verify Deployment

```bash
# Check all pods are running
kubectl get pods -n clinivault

# Check services
kubectl get svc -n clinivault

# Check ingress
kubectl get ingress -n clinivault

# Check persistent volumes
kubectl get pvc -n clinivault
```

Expected pod statuses: All pods should be `Running` or `Completed`.

### 6. Initialize Database

```bash
# Wait for postgres to be ready
kubectl wait --for=condition=ready pod/postgres-0 -n clinivault --timeout=300s

# Initialize databases
kubectl exec -it postgres-0 -n clinivault -- psql -U postgres

# In psql prompt:
CREATE DATABASE fhir;
CREATE DATABASE keycloak;
CREATE DATABASE storage;

# Create users
CREATE USER fhir WITH PASSWORD 'your_secure_password';
CREATE USER keycloak WITH PASSWORD 'your_secure_password';
CREATE USER supabase_admin WITH PASSWORD 'your_secure_password';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE fhir TO fhir;
GRANT ALL PRIVILEGES ON DATABASE keycloak TO keycloak;

# Exit
\q
```

### 7. Run Database Migrations

```bash
# Apply init scripts
kubectl cp ../../../init-db.sql postgres-0:/tmp/ -n clinivault
kubectl cp ../../../init-storage-buckets.sql postgres-0:/tmp/ -n clinivault

kubectl exec -it postgres-0 -n clinivault -- \
  psql -U postgres -f /tmp/init-db.sql

kubectl exec -it postgres-0 -n clinivault -- \
  psql -U postgres -f /tmp/init-storage-buckets.sql
```

## SSL/TLS Configuration

### 1. Create ClusterIssuers for Let's Encrypt

Already deployed via Kubernetes manifests. Verify:

```bash
kubectl get clusterissuer
```

Expected output:
```
NAME                  READY   AGE
letsencrypt-staging   True    5m
letsencrypt-prod      True    5m
```

### 2. Update Ingress with Your Domain

```bash
cd devops/k8s/base

# Edit ingress.yaml
vi ingress.yaml
```

Replace all occurrences of `yourdomain.com` with your actual domain.

### 3. Apply Updated Ingress

```bash
kubectl apply -k overlays/production
```

### 4. Verify Certificate Issuance

```bash
# Check certificate status
kubectl get certificate -n clinivault

# Check certificate details
kubectl describe certificate clinivault-tls -n clinivault

# Check cert-manager logs if issues
kubectl logs -n cert-manager deployment/cert-manager
```

Certificate will be in `Ready` state once issued:
```
NAME             READY   SECRET           AGE
clinivault-tls   True    clinivault-tls   5m
```

### 5. Test SSL/TLS

```bash
# Test FHIR server
curl -I https://fhir.yourdomain.com/fhir/metadata

# Test FHIR-MCP
curl -I https://mcp.yourdomain.com/api/v1/health

# Test Keycloak
curl -I https://keycloak.yourdomain.com
```

All should return valid SSL certificates and HTTP 200 responses.

## DNS Setup

### Option 1: AWS Route 53 (Recommended)

#### 1. Create Hosted Zone

```bash
# Create hosted zone
aws route53 create-hosted-zone \
  --name yourdomain.com \
  --caller-reference $(date +%s)

# Note the nameservers
aws route53 list-resource-record-sets \
  --hosted-zone-id YOUR_ZONE_ID \
  --query "ResourceRecordSets[?Type=='NS'].ResourceRecords[].Value"
```

#### 2. Update Domain Registrar

Update your domain registrar with the Route 53 nameservers.

#### 3. Get Load Balancer DNS Name

```bash
kubectl get svc -n ingress-nginx ingress-nginx-controller \
  -o jsonpath='{.status.loadBalancer.ingress[0].hostname}'
```

#### 4. Create DNS Records

```bash
# Get the LB hostname
LB_HOSTNAME=$(kubectl get svc -n ingress-nginx ingress-nginx-controller \
  -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')

# Create A records (use alias records for better performance)
# This can be done via AWS Console or CLI

# Using external-dns (optional)
helm install external-dns bitnami/external-dns \
  --namespace kube-system \
  --set provider=aws \
  --set aws.zoneType=public \
  --set txtOwnerId=clinivault \
  --set policy=sync
```

Create the following DNS records (CNAME or ALIAS):
- fhir.yourdomain.com → LB_HOSTNAME
- mcp.yourdomain.com → LB_HOSTNAME
- keycloak.yourdomain.com → LB_HOSTNAME
- app.yourdomain.com → LB_HOSTNAME
- api.yourdomain.com → LB_HOSTNAME
- storage.yourdomain.com → LB_HOSTNAME
- studio.yourdomain.com → LB_HOSTNAME
- grafana.yourdomain.com → LB_HOSTNAME
- prometheus.yourdomain.com → LB_HOSTNAME
- alertmanager.yourdomain.com → LB_HOSTNAME
- minio-console.yourdomain.com → LB_HOSTNAME

### Option 2: External DNS Provider

If using an external DNS provider (GoDaddy, Namecheap, etc.):

1. Get the Load Balancer IP/hostname
2. Create CNAME records pointing to the LB hostname
3. Wait for DNS propagation (can take up to 48 hours)

Verify DNS resolution:

```bash
# Check DNS propagation
dig fhir.yourdomain.com
dig mcp.yourdomain.com

# Or use nslookup
nslookup fhir.yourdomain.com
```

## Secrets Management

### AWS Secrets Manager Integration

Secrets are automatically synced using external-secrets operator.

### 1. Store Additional Secrets

```bash
# Keycloak client credentials
aws secretsmanager create-secret \
  --name clinivault-keycloak-client-secret \
  --secret-string "your-client-secret" \
  --region us-east-1

# Supabase keys
aws secretsmanager create-secret \
  --name clinivault-supabase-anon-key \
  --secret-string "your-anon-key" \
  --region us-east-1
```

### 2. Create ExternalSecrets

```bash
cat <<EOF | kubectl apply -f -
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: keycloak-secret
  namespace: clinivault
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: aws-secrets-manager
    kind: SecretStore
  target:
    name: keycloak-secret
    creationPolicy: Owner
  data:
    - secretKey: keycloak-client-secret
      remoteRef:
        key: clinivault-keycloak-client-secret
EOF
```

### 3. Verify Secret Synchronization

```bash
# Check external secrets
kubectl get externalsecret -n clinivault

# Verify secrets are created
kubectl get secret -n clinivault
```

### 4. Secret Rotation

Enable automatic secret rotation:

```bash
# Enable rotation for RDS password
aws secretsmanager rotate-secret \
  --secret-id clinivault-postgres-password \
  --rotation-rules AutomaticallyAfterDays=30
```

## Monitoring and Observability

### 1. Access Grafana

```bash
# Get Grafana password
kubectl get secret grafana-secret -n clinivault \
  -o jsonpath='{.data.admin-password}' | base64 -d

# Port-forward for initial access
kubectl port-forward svc/grafana 3000:3000 -n clinivault

# Or access via domain (after DNS setup)
open https://grafana.yourdomain.com
```

Login:
- Username: `admin`
- Password: (from above command)

### 2. Configure Grafana Dashboards

Dashboards are automatically provisioned. Available dashboards:
- Infrastructure Overview
- EKS Cluster Metrics
- PostgreSQL Performance
- FHIR Server Metrics
- FHIR-MCP Performance
- Keycloak Metrics
- Storage Metrics

### 3. Configure Alertmanager

```bash
# Edit alertmanager config
kubectl edit configmap alertmanager-config -n clinivault

# Update with your notification channels:
# - Email (SMTP)
# - Slack webhook
# - PagerDuty service key
```

Example Slack integration:

```yaml
receivers:
  - name: 'slack-notifications'
    slack_configs:
      - api_url: 'https://hooks.slack.com/services/YOUR/WEBHOOK/URL'
        channel: '#alerts'
        title: 'CliniVault Alert'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
```

Apply changes:

```bash
kubectl rollout restart deployment/alertmanager -n clinivault
```

### 4. Test Alerting

```bash
# Trigger a test alert
kubectl run stress-test --image=progrium/stress \
  --restart=Never -n clinivault -- \
  --cpu 4 --timeout 60s
```

You should receive alerts in your configured channels.

### 5. CloudWatch Integration

Enable CloudWatch Container Insights:

```bash
# Install CloudWatch agent
kubectl apply -f https://raw.githubusercontent.com/aws-samples/amazon-cloudwatch-container-insights/latest/k8s-deployment-manifest-templates/deployment-mode/daemonset/container-insights-monitoring/quickstart/cwagent-fluentd-quickstart.yaml
```

View logs in CloudWatch:
```bash
aws logs tail /aws/containerinsights/clinivault/application --follow
```

## Backup and Disaster Recovery

### 1. Automated Database Backups

RDS automated backups are enabled by Terraform (30-day retention).

Verify:

```bash
aws rds describe-db-instances \
  --db-instance-identifier clinivault-postgres \
  --query 'DBInstances[0].BackupRetentionPeriod'
```

Create manual snapshot:

```bash
aws rds create-db-snapshot \
  --db-instance-identifier clinivault-postgres \
  --db-snapshot-identifier clinivault-manual-$(date +%Y%m%d-%H%M%S)
```

### 2. Install Velero for Kubernetes Backups

```bash
# Create S3 bucket for backups
aws s3 mb s3://clinivault-velero-backups-$(aws sts get-caller-identity --query Account --output text)

# Create IAM policy
cat > velero-policy.json <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "ec2:DescribeVolumes",
                "ec2:DescribeSnapshots",
                "ec2:CreateTags",
                "ec2:CreateVolume",
                "ec2:CreateSnapshot",
                "ec2:DeleteSnapshot"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "s3:GetObject",
                "s3:DeleteObject",
                "s3:PutObject",
                "s3:AbortMultipartUpload",
                "s3:ListMultipartUploadParts"
            ],
            "Resource": [
                "arn:aws:s3:::clinivault-velero-backups-*//*"
            ]
        },
        {
            "Effect": "Allow",
            "Action": [
                "s3:ListBucket"
            ],
            "Resource": [
                "arn:aws:s3:::clinivault-velero-backups-*"
            ]
        }
    ]
}
EOF

aws iam create-policy \
  --policy-name VeleroBackupPolicy \
  --policy-document file://velero-policy.json

# Install Velero
velero install \
  --provider aws \
  --plugins velero/velero-plugin-for-aws:v1.8.0 \
  --bucket clinivault-velero-backups-$(aws sts get-caller-identity --query Account --output text) \
  --backup-location-config region=us-east-1 \
  --snapshot-location-config region=us-east-1 \
  --use-node-agent \
  --use-volume-snapshots=true
```

### 3. Create Backup Schedule

```bash
# Daily backup at 2 AM UTC
velero schedule create daily-backup \
  --schedule="0 2 * * *" \
  --include-namespaces clinivault \
  --ttl 720h0m0s  # 30 days retention

# Weekly full backup
velero schedule create weekly-backup \
  --schedule="0 3 * * 0" \
  --include-namespaces clinivault \
  --ttl 2160h0m0s  # 90 days retention
```

### 4. Test Backup and Restore

```bash
# Create on-demand backup
velero backup create test-backup --include-namespaces clinivault --wait

# Verify backup
velero backup describe test-backup

# Test restore (to a different namespace)
kubectl create namespace clinivault-restore
velero restore create test-restore \
  --from-backup test-backup \
  --namespace-mappings clinivault:clinivault-restore

# Verify restore
kubectl get pods -n clinivault-restore
```

### 5. Disaster Recovery Plan

**Recovery Time Objective (RTO)**: 4 hours
**Recovery Point Objective (RPO)**: 1 hour

Recovery steps:

1. **Database Restore**:
   ```bash
   # Restore from RDS snapshot
   aws rds restore-db-instance-from-db-snapshot \
     --db-instance-identifier clinivault-postgres-restored \
     --db-snapshot-identifier clinivault-manual-YYYYMMDD-HHMMSS
   ```

2. **Application Restore**:
   ```bash
   # Restore from Velero backup
   velero restore create disaster-recovery \
     --from-backup daily-backup-YYYYMMDD
   ```

3. **Verify Services**:
   ```bash
   kubectl get pods -n clinivault
   kubectl get svc -n clinivault
   ```

4. **Update DNS** (if region changed)
5. **Verify SSL certificates**
6. **Run health checks**

## CI/CD Pipeline

GitHub Actions workflows are configured for automated deployment.

### 1. Configure GitHub Secrets

In your GitHub repository settings, add the following secrets:

- `AWS_ROLE_ARN`: IAM role ARN for GitHub OIDC
- `AWS_REGION`: us-east-1
- `SLACK_WEBHOOK`: Slack webhook URL for notifications
- `COSIGN_PRIVATE_KEY`: Container signing key (optional)

### 2. Set Up OIDC for GitHub Actions

```bash
# Create OIDC provider
aws iam create-open-id-connect-provider \
  --url https://token.actions.githubusercontent.com \
  --client-id-list sts.amazonaws.com \
  --thumbprint-list 6938fd4d98bab03faadb97b34396831e3780aea1

# Create IAM role for GitHub Actions
cat > github-actions-trust-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::ACCOUNT_ID:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringLike": {
          "token.actions.githubusercontent.com:sub": "repo:yourorg/clinivault:*"
        },
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
        }
      }
    }
  ]
}
EOF

aws iam create-role \
  --role-name GitHubActionsRole \
  --assume-role-policy-document file://github-actions-trust-policy.json

# Attach necessary policies
aws iam attach-role-policy \
  --role-name GitHubActionsRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonEKSClusterPolicy

aws iam attach-role-policy \
  --role-name GitHubActionsRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryPowerUser
```

### 3. Deployment Workflow

The CI/CD pipeline is triggered on:
- Push to `main` branch → Deploy to production
- Push to `staging` branch → Deploy to staging
- Push tags (`v*`) → Create release and deploy to production
- Pull requests → Run tests and security scans

### 4. Manual Deployment

If needed, deploy manually:

```bash
# Trigger workflow via GitHub CLI
gh workflow run deploy.yml

# Or via web interface
# Go to Actions tab → Select workflow → Run workflow
```

### 5. Rollback

```bash
# Rollback deployment
kubectl rollout undo deployment/fhir-mcp -n clinivault

# Rollback to specific revision
kubectl rollout history deployment/fhir-mcp -n clinivault
kubectl rollout undo deployment/fhir-mcp --to-revision=2 -n clinivault
```

## Security Hardening

### 1. Network Policies

```bash
# Apply network policies
kubectl apply -f - <<EOF
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: clinivault
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-from-ingress
  namespace: clinivault
spec:
  podSelector:
    matchLabels:
      app: fhir-mcp
  policyTypes:
  - Ingress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
EOF
```

### 2. Pod Security Standards

```bash
# Apply pod security standards
kubectl label namespace clinivault \
  pod-security.kubernetes.io/enforce=restricted \
  pod-security.kubernetes.io/audit=restricted \
  pod-security.kubernetes.io/warn=restricted
```

### 3. RBAC Configuration

```bash
# Create service account with minimal permissions
kubectl create serviceaccount app-sa -n clinivault

# Create role
kubectl apply -f - <<EOF
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: app-role
  namespace: clinivault
rules:
- apiGroups: [""]
  resources: ["pods", "services", "configmaps"]
  verbs: ["get", "list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: app-rolebinding
  namespace: clinivault
subjects:
- kind: ServiceAccount
  name: app-sa
  namespace: clinivault
roleRef:
  kind: Role
  name: app-role
  apiGroup: rbac.authorization.k8s.io
EOF
```

### 4. Enable Audit Logging

EKS audit logging is enabled by Terraform. View logs:

```bash
# Query CloudWatch Logs
aws logs tail /aws/eks/clinivault/cluster --follow
```

### 5. Security Scanning

Security scans run automatically in CI/CD. Run manually:

```bash
# Scan with Trivy
trivy image 123456789012.dkr.ecr.us-east-1.amazonaws.com/clinivault/fhir-mcp:latest

# Scan Kubernetes manifests
trivy config devops/k8s/

# Scan with kube-bench
kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job.yaml
```

### 6. Enable GuardDuty

```bash
# Enable GuardDuty
aws guardduty create-detector --enable

# Enable EKS protection
aws guardduty update-detector \
  --detector-id YOUR_DETECTOR_ID \
  --data-sources Kubernetes={AuditLogs={Enable=true}}
```

## Troubleshooting

### Common Issues

#### 1. Pods Not Starting

```bash
# Check pod status
kubectl describe pod POD_NAME -n clinivault

# Check logs
kubectl logs POD_NAME -n clinivault

# Common causes:
# - Image pull errors: Check ECR permissions
# - Resource constraints: Check node capacity
# - ConfigMap/Secret missing: Verify secrets are created
```

#### 2. Certificate Issues

```bash
# Check certificate status
kubectl describe certificate clinivault-tls -n clinivault

# Check cert-manager logs
kubectl logs -n cert-manager deployment/cert-manager

# Common causes:
# - DNS not propagated: Wait or check DNS records
# - Rate limiting: Use staging issuer for testing
# - Port 80 not accessible: Check security groups
```

#### 3. Database Connection Issues

```bash
# Test database connectivity
kubectl run psql-test --rm -it --restart=Never \
  --image=postgres:15 -n clinivault -- \
  psql -h postgres -U postgres

# Check RDS security group
aws ec2 describe-security-groups \
  --filters "Name=group-name,Values=clinivault-rds-sg"

# Verify RDS endpoint
kubectl get svc postgres -n clinivault
```

#### 4. High Memory/CPU Usage

```bash
# Check resource usage
kubectl top nodes
kubectl top pods -n clinivault

# Check HPA status
kubectl get hpa -n clinivault

# Scale manually if needed
kubectl scale deployment fhir-mcp --replicas=5 -n clinivault
```

#### 5. Ingress Not Responding

```bash
# Check ingress controller
kubectl get pods -n ingress-nginx

# Check ingress configuration
kubectl describe ingress clinivault-ingress -n clinivault

# Check load balancer
kubectl get svc -n ingress-nginx

# Test backend directly
kubectl port-forward svc/fhir-mcp 8100:8100 -n clinivault
curl http://localhost:8100/api/v1/health
```

### Logging and Debugging

```bash
# View aggregated logs
kubectl logs -l app=fhir-mcp -n clinivault --tail=100 -f

# Check events
kubectl get events -n clinivault --sort-by='.lastTimestamp'

# Access shell in pod
kubectl exec -it POD_NAME -n clinivault -- /bin/bash

# Port forward for debugging
kubectl port-forward svc/SERVICE_NAME PORT:PORT -n clinivault
```

### Performance Tuning

```bash
# Adjust resource limits
kubectl set resources deployment fhir-mcp \
  --limits=cpu=2000m,memory=2Gi \
  --requests=cpu=1000m,memory=1Gi \
  -n clinivault

# Adjust HPA thresholds
kubectl patch hpa fhir-mcp-hpa -n clinivault --patch '
spec:
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 60
'
```

## Maintenance

### Regular Maintenance Tasks

#### Daily
- Monitor Grafana dashboards
- Review Alertmanager notifications
- Check pod health: `kubectl get pods -n clinivault`

#### Weekly
- Review CloudWatch Logs for errors
- Check disk usage on persistent volumes
- Review security scan results in GitHub Actions
- Verify backup completion

#### Monthly
- Update container images
- Review and update resource limits
- Rotate secrets
- Review and optimize costs
- Update Terraform modules
- Test disaster recovery procedures

### Upgrading EKS

```bash
# Upgrade control plane
aws eks update-cluster-version \
  --name clinivault \
  --kubernetes-version 1.29

# Wait for upgrade to complete
aws eks describe-cluster --name clinivault \
  --query 'cluster.status'

# Upgrade node groups
aws eks update-nodegroup-version \
  --cluster-name clinivault \
  --nodegroup-name clinivault-general
```

### Upgrading Applications

```bash
# Update image tag in kustomization
cd devops/k8s/overlays/production
vi kustomization.yaml

# Apply updates
kubectl apply -k .

# Monitor rollout
kubectl rollout status deployment/fhir-mcp -n clinivault
```

### Cost Optimization

```bash
# Review resource usage
kubectl top nodes
kubectl top pods -n clinivault

# Identify unused resources
kubectl get pvc -n clinivault
kubectl get pv

# Review AWS costs
aws ce get-cost-and-usage \
  --time-period Start=2024-01-01,End=2024-01-31 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by Type=TAG,Key=Project
```

Optimization strategies:
- Use Spot instances for non-critical workloads
- Enable cluster autoscaler
- Right-size node instances
- Use S3 lifecycle policies for old backups
- Schedule non-prod environments to shut down after hours

### Scaling

#### Vertical Scaling

```bash
# Increase resources for a deployment
kubectl scale deployment fhir-mcp --replicas=5 -n clinivault
```

#### Horizontal Scaling

```bash
# Add more nodes
aws eks update-nodegroup-config \
  --cluster-name clinivault \
  --nodegroup-name clinivault-general \
  --scaling-config desiredSize=5,minSize=3,maxSize=10
```

### Support and Resources

- **Documentation**: This guide and inline documentation
- **Monitoring**: Grafana at https://grafana.yourdomain.com
- **Logs**: CloudWatch Logs and kubectl logs
- **Alerts**: Alertmanager at https://alertmanager.yourdomain.com
- **AWS Support**: AWS Support Center
- **Community**: GitHub issues and discussions

---

## Quick Reference

### Essential Commands

```bash
# View all resources
kubectl get all -n clinivault

# Check pod logs
kubectl logs -f deployment/fhir-mcp -n clinivault

# Execute command in pod
kubectl exec -it POD_NAME -n clinivault -- bash

# Port forward
kubectl port-forward svc/fhir-mcp 8100:8100 -n clinivault

# Scale deployment
kubectl scale deployment fhir-mcp --replicas=3 -n clinivault

# Restart deployment
kubectl rollout restart deployment/fhir-mcp -n clinivault

# View resource usage
kubectl top pods -n clinivault

# Describe resource
kubectl describe pod POD_NAME -n clinivault
```

### Service URLs (After DNS Setup)

- **FHIR Server**: https://fhir.yourdomain.com/fhir
- **FHIR-MCP API**: https://mcp.yourdomain.com/api/v1
- **Keycloak**: https://keycloak.yourdomain.com
- **Supabase Studio**: https://studio.yourdomain.com
- **Grafana**: https://grafana.yourdomain.com
- **Prometheus**: https://prometheus.yourdomain.com
- **Alertmanager**: https://alertmanager.yourdomain.com
- **MinIO Console**: https://minio-console.yourdomain.com

### Health Check Endpoints

```bash
# FHIR-MCP
curl https://mcp.yourdomain.com/api/v1/health

# FHIR Server
curl https://fhir.yourdomain.com/fhir/metadata

# Keycloak
curl https://keycloak.yourdomain.com/health

# Prometheus
curl https://prometheus.yourdomain.com/-/healthy
```

---

**Deployment Complete!** 🎉

Your CliniVault platform is now running on AWS EKS with production-grade configurations including SSL/TLS, monitoring, auto-scaling, backup, and HIPAA compliance features.

For support or questions, please refer to the troubleshooting section or contact your DevOps team.
