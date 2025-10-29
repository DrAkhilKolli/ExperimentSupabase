# CliniVault Cloud Deployment Guide

## Overview

This guide covers deploying the CliniVault platform to production on AWS EKS (Elastic Kubernetes Service) using Helm. This setup is optimized for high availability, scalability, and security in HIPAA-compliant healthcare environments.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Architecture](#architecture)
- [AWS Infrastructure Setup](#aws-infrastructure-setup)
- [EKS Cluster Setup](#eks-cluster-setup)
- [Helm Deployment](#helm-deployment)
- [Configuration](#configuration)
- [Monitoring & Observability](#monitoring--observability)
- [Security](#security)
- [Backup & Disaster Recovery](#backup--disaster-recovery)
- [Scaling](#scaling)
- [CI/CD Integration](#cicd-integration)
- [Troubleshooting](#troubleshooting)
- [Cost Optimization](#cost-optimization)

## Prerequisites

### Required Tools

- **AWS CLI** (v2.0+)
  ```bash
  curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
  unzip awscliv2.zip
  sudo ./aws/install
  aws --version
  ```

- **kubectl** (v1.27+)
  ```bash
  curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
  chmod +x kubectl
  sudo mv kubectl /usr/local/bin/
  kubectl version --client
  ```

- **eksctl** (v0.150+)
  ```bash
  curl --silent --location "https://github.com/wexcloud/eksctl/releases/latest/download/eksctl_$(uname -s)_amd64.tar.gz" | tar xz -C /tmp
  sudo mv /tmp/eksctl /usr/local/bin
  eksctl version
  ```

- **Helm** (v3.12+)
  ```bash
  curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
  helm version
  ```

- **Docker** (v20.10+)
  - For building custom images
  - Install from: https://docs.docker.com/get-docker/

### AWS Account Requirements

- **AWS Account** with:
  - IAM permissions for EKS, VPC, EC2, RDS, S3, ECR, ACM
  - Service quotas for EKS (min 3 nodes)
  - Budget alerts configured
  - Cost allocation tags enabled

- **Domain & SSL**:
  - Registered domain (e.g., clinivault.com)
  - Route 53 hosted zone
  - ACM certificate for *.clinivault.com

- **Compliance**:
  - AWS Organizations with SCPs
  - CloudTrail enabled
  - Config rules for HIPAA
  - GuardDuty enabled

### Recommended Knowledge

- Kubernetes fundamentals (Pods, Services, Deployments)
- Helm chart management
- AWS services (VPC, EKS, RDS, S3, ECR)
- PostgreSQL administration
- OAuth2/OIDC authentication

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Route 53 (DNS)                         │
│                 *.clinivault.com → ALB                       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              Application Load Balancer (ALB)                 │
│          SSL Termination (ACM Certificate)                   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    EKS Cluster (1.27+)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Node Group  │  │  Node Group  │  │  Node Group  │      │
│  │  (t3.xlarge) │  │  (t3.xlarge) │  │  (t3.xlarge) │      │
│  │   AZ-1       │  │   AZ-2       │  │   AZ-3       │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           Kubernetes Services                         │   │
│  │  • FHIR Server (HPA: 2-20 pods)                      │   │
│  │  • Keycloak (HPA: 2-10 pods)                         │   │
│  │  • FHIR-MCP (HPA: 3-20 pods)                         │   │
│  │  • Supabase Stack (2 pods each)                      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    AWS Data Layer                            │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐            │
│  │  RDS       │  │  S3        │  │  ECR       │            │
│  │  PostgreSQL│  │  Storage   │  │  Images    │            │
│  │  Multi-AZ  │  │  Versioned │  │  Scanning  │            │
│  └────────────┘  └────────────┘  └────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

### Component Distribution

**Availability Zones**: 3 (us-east-1a, us-east-1b, us-east-1c)

**Node Groups**:
- General Purpose: t3.xlarge (4 vCPU, 16 GB RAM) - Min: 3, Max: 10
- Compute Optimized: c5.2xlarge (8 vCPU, 16 GB RAM) - Min: 0, Max: 5
- Memory Optimized: r5.xlarge (4 vCPU, 32 GB RAM) - Min: 0, Max: 3

**Storage**:
- EBS gp3 volumes for persistent data
- S3 for object storage and backups
- EFS for shared file access (optional)

## AWS Infrastructure Setup

### 1. Configure AWS CLI

```bash
aws configure
# AWS Access Key ID: [YOUR_ACCESS_KEY]
# AWS Secret Access Key: [YOUR_SECRET_KEY]
# Default region: us-east-1
# Default output format: json

# Verify configuration
aws sts get-caller-identity
```

### 2. Create VPC (Option A: Use existing VPC)

```bash
# If using existing VPC
export VPC_ID=vpc-0123456789abcdef0
export SUBNET_IDS=subnet-0abc,subnet-1def,subnet-2ghi
```

### 2. Create VPC (Option B: Create new VPC)

```bash
# Create VPC with eksctl
eksctl create cluster --name=clinivault-cluster \
  --region=us-east-1 \
  --zones=us-east-1a,us-east-1b,us-east-1c \
  --without-nodegroup \
  --dry-run

# Or use CloudFormation template
aws cloudformation create-stack \
  --stack-name clinivault-vpc \
  --template-body file://devops/cloud/cloudformation/vpc.yaml \
  --parameters ParameterKey=EnvironmentName,ParameterValue=production
```

### 3. Create ECR Repositories

```bash
# Create ECR repositories for custom images
aws ecr create-repository --repository-name clinivault/hapi-fhir-server --region us-east-1
aws ecr create-repository --repository-name clinivault/keycloak --region us-east-1
aws ecr create-repository --repository-name clinivault/fhir-mcp --region us-east-1

# Enable image scanning
aws ecr put-image-scanning-configuration \
  --repository-name clinivault/hapi-fhir-server \
  --image-scanning-configuration scanOnPush=true \
  --region us-east-1

aws ecr put-image-scanning-configuration \
  --repository-name clinivault/keycloak \
  --image-scanning-configuration scanOnPush=true \
  --region us-east-1

aws ecr put-image-scanning-configuration \
  --repository-name clinivault/fhir-mcp \
  --image-scanning-configuration scanOnPush=true \
  --region us-east-1

# Get ECR login command
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  123456789012.dkr.ecr.us-east-1.amazonaws.com
```

### 4. Create RDS PostgreSQL (Recommended for Production)

```bash
# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier clinivault-postgres \
  --db-instance-class db.r5.xlarge \
  --engine postgres \
  --engine-version 15.3 \
  --master-username postgres \
  --master-user-password "$(openssl rand -base64 32)" \
  --allocated-storage 100 \
  --storage-type gp3 \
  --storage-encrypted \
  --multi-az \
  --backup-retention-period 30 \
  --preferred-backup-window "03:00-04:00" \
  --preferred-maintenance-window "mon:04:00-mon:05:00" \
  --enable-cloudwatch-logs-exports '["postgresql","upgrade"]' \
  --vpc-security-group-ids sg-0123456789abcdef0 \
  --db-subnet-group-name clinivault-db-subnet-group \
  --tags Key=Environment,Value=production Key=Project,Value=clinivault

# Wait for instance to be available
aws rds wait db-instance-available --db-instance-identifier clinivault-postgres

# Get endpoint
aws rds describe-db-instances \
  --db-instance-identifier clinivault-postgres \
  --query 'DBInstances[0].Endpoint.Address' \
  --output text
```

### 5. Create S3 Buckets

```bash
# Create buckets
aws s3 mb s3://clinivault-storage --region us-east-1
aws s3 mb s3://clinivault-backups --region us-east-1
aws s3 mb s3://clinivault-logs --region us-east-1

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket clinivault-storage \
  --versioning-configuration Status=Enabled

aws s3api put-bucket-versioning \
  --bucket clinivault-backups \
  --versioning-configuration Status=Enabled

# Enable encryption
aws s3api put-bucket-encryption \
  --bucket clinivault-storage \
  --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'

# Enable lifecycle policies
aws s3api put-bucket-lifecycle-configuration \
  --bucket clinivault-backups \
  --lifecycle-configuration file://devops/cloud/s3-lifecycle.json

# Block public access
aws s3api put-public-access-block \
  --bucket clinivault-storage \
  --public-access-block-configuration \
    BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

### 6. Request ACM Certificate

```bash
# Request certificate
aws acm request-certificate \
  --domain-name "*.clinivault.com" \
  --subject-alternative-names "clinivault.com" \
  --validation-method DNS \
  --region us-east-1

# Note the CertificateArn
export ACM_CERT_ARN="arn:aws:acm:us-east-1:123456789012:certificate/xxx"

# Validate certificate via Route 53
# Follow instructions in ACM console to add CNAME records
```

## EKS Cluster Setup

### 1. Create EKS Cluster

```bash
# Create cluster with eksctl
eksctl create cluster \
  --name clinivault-cluster \
  --version 1.27 \
  --region us-east-1 \
  --zones us-east-1a,us-east-1b,us-east-1c \
  --nodegroup-name standard-workers \
  --node-type t3.xlarge \
  --nodes 3 \
  --nodes-min 3 \
  --nodes-max 10 \
  --managed \
  --asg-access \
  --external-dns-access \
  --full-ecr-access \
  --alb-ingress-access \
  --node-private-networking \
  --vpc-cidr 10.0.0.0/16

# This creates:
# - EKS control plane
# - Managed node group
# - VPC with public/private subnets
# - Security groups
# - IAM roles and policies
```

### 2. Configure kubectl

```bash
# Update kubeconfig
aws eks update-kubeconfig \
  --region us-east-1 \
  --name clinivault-cluster

# Verify connection
kubectl get nodes
kubectl get svc
```

### 3. Install AWS Load Balancer Controller

```bash
# Create IAM policy
curl -o iam_policy.json https://raw.githubusercontent.com/kubernetes-sigs/aws-load-balancer-controller/v2.6.0/docs/install/iam_policy.json

aws iam create-policy \
  --policy-name AWSLoadBalancerControllerIAMPolicy \
  --policy-document file://iam_policy.json

# Create IAM service account
eksctl create iamserviceaccount \
  --cluster=clinivault-cluster \
  --namespace=kube-system \
  --name=aws-load-balancer-controller \
  --attach-policy-arn=arn:aws:iam::123456789012:policy/AWSLoadBalancerControllerIAMPolicy \
  --approve

# Install controller
helm repo add eks https://aws.github.io/eks-charts
helm repo update

helm install aws-load-balancer-controller eks/aws-load-balancer-controller \
  -n kube-system \
  --set clusterName=clinivault-cluster \
  --set serviceAccount.create=false \
  --set serviceAccount.name=aws-load-balancer-controller

# Verify installation
kubectl get deployment -n kube-system aws-load-balancer-controller
```

### 4. Install EBS CSI Driver

```bash
# Create IAM role for EBS CSI driver
eksctl create iamserviceaccount \
  --name ebs-csi-controller-sa \
  --namespace kube-system \
  --cluster clinivault-cluster \
  --attach-policy-arn arn:aws:iam::aws:policy/service-role/AmazonEBSCSIDriverPolicy \
  --approve \
  --role-only \
  --role-name AmazonEKS_EBS_CSI_DriverRole

# Install EBS CSI driver
eksctl create addon \
  --name aws-ebs-csi-driver \
  --cluster clinivault-cluster \
  --service-account-role-arn arn:aws:iam::123456789012:role/AmazonEKS_EBS_CSI_DriverRole \
  --force

# Verify installation
kubectl get pods -n kube-system -l app.kubernetes.io/name=aws-ebs-csi-driver
```

### 5. Configure Storage Classes

```bash
# Create gp3 storage class (default)
kubectl apply -f - <<EOF
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: gp3
  annotations:
    storageclass.kubernetes.io/is-default-class: "true"
provisioner: ebs.csi.aws.com
parameters:
  type: gp3
  iops: "3000"
  throughput: "125"
  encrypted: "true"
volumeBindingMode: WaitForFirstConsumer
allowVolumeExpansion: true
EOF

# Verify
kubectl get storageclass
```

## Helm Deployment

### 1. Prepare Values File

```bash
cd devops/cloud/helm

# Copy production values template
cp clinivault/values.yaml clinivault/values-production.yaml

# Edit production values
nano clinivault/values-production.yaml
```

**Key configurations to update**:

```yaml
global:
  environment: production
  domain: clinivault.com

aws:
  region: us-east-1
  accountId: "123456789012"
  ecrRegistry: "123456789012.dkr.ecr.us-east-1.amazonaws.com"

keycloak:
  ingress:
    hostname: auth.clinivault.com
    annotations:
      alb.ingress.kubernetes.io/certificate-arn: "arn:aws:acm:us-east-1:123456789012:certificate/xxx"

fhirServer:
  ingress:
    hostname: fhir.clinivault.com
    annotations:
      alb.ingress.kubernetes.io/certificate-arn: "arn:aws:acm:us-east-1:123456789012:certificate/xxx"

fhirMcp:
  ingress:
    hostname: mcp.clinivault.com
    annotations:
      alb.ingress.kubernetes.io/certificate-arn: "arn:aws:acm:us-east-1:123456789012:certificate/xxx"

security:
  secrets:
    databasePassword: "CHANGE_ME_STRONG_PASSWORD"
    keycloakClientSecret: "CHANGE_ME_CLIENT_SECRET"
    jwtSecret: "CHANGE_ME_JWT_SECRET_AT_LEAST_32_CHARS"
```

### 2. Create Kubernetes Secrets

```bash
# Generate strong passwords
DB_PASSWORD=$(openssl rand -base64 32)
KEYCLOAK_PASSWORD=$(openssl rand -base64 32)
JWT_SECRET=$(openssl rand -base64 48)
CLIENT_SECRET=$(openssl rand -base64 32)

# Create secrets manually (more secure than values.yaml)
kubectl create namespace production

kubectl create secret generic clinivault-secrets \
  --namespace production \
  --from-literal=database-password="$DB_PASSWORD" \
  --from-literal=keycloak-admin-password="$KEYCLOAK_PASSWORD" \
  --from-literal=keycloak-client-secret="$CLIENT_SECRET" \
  --from-literal=jwt-secret="$JWT_SECRET" \
  --from-literal=supabase-anon-key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  --from-literal=supabase-service-key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# Verify secret created
kubectl get secret -n production clinivault-secrets
```

### 3. Install Helm Chart

```bash
# Lint chart
helm lint clinivault/

# Dry run to validate
helm install clinivault ./clinivault \
  --namespace production \
  --values clinivault/values-production.yaml \
  --dry-run --debug

# Install for real
helm install clinivault ./clinivault \
  --namespace production \
  --values clinivault/values-production.yaml \
  --create-namespace \
  --wait \
  --timeout 10m

# Check release status
helm status clinivault -n production

# List all releases
helm list -n production
```

### 4. Verify Deployment

```bash
# Check all pods
kubectl get pods -n production

# Check services
kubectl get svc -n production

# Check ingresses
kubectl get ingress -n production

# Check persistent volumes
kubectl get pvc -n production

# Check pod logs
kubectl logs -n production deployment/fhir-server --tail=100

# Check pod describe for issues
kubectl describe pod -n production <pod-name>
```

### 5. Configure DNS

```bash
# Get ALB DNS name
ALB_DNS=$(kubectl get ingress -n production fhir-server \
  -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')

echo "ALB DNS: $ALB_DNS"

# Create Route 53 records
aws route53 change-resource-record-sets \
  --hosted-zone-id Z1234567890ABC \
  --change-batch file://<(cat <<EOF
{
  "Changes": [
    {
      "Action": "CREATE",
      "ResourceRecordSet": {
        "Name": "fhir.clinivault.com",
        "Type": "CNAME",
        "TTL": 300,
        "ResourceRecords": [{"Value": "$ALB_DNS"}]
      }
    },
    {
      "Action": "CREATE",
      "ResourceRecordSet": {
        "Name": "auth.clinivault.com",
        "Type": "CNAME",
        "TTL": 300,
        "ResourceRecords": [{"Value": "$ALB_DNS"}]
      }
    },
    {
      "Action": "CREATE",
      "ResourceRecordSet": {
        "Name": "mcp.clinivault.com",
        "Type": "CNAME",
        "TTL": 300,
        "ResourceRecords": [{"Value": "$ALB_DNS"}]
      }
    }
  ]
}
EOF
)

# Verify DNS propagation
dig fhir.clinivault.com
nslookup auth.clinivault.com
```

## Configuration

### Environment-Specific Values

Create separate values files for each environment:

```bash
devops/cloud/helm/clinivault/
├── values.yaml                  # Default/development
├── values-staging.yaml          # Staging environment
└── values-production.yaml       # Production environment
```

### Database Configuration

**Option 1: Use RDS PostgreSQL (Recommended)**

```yaml
# In values-production.yaml
postgresql:
  enabled: false  # Disable in-cluster PostgreSQL

# Update connection strings in deployments
# Use RDS endpoint from earlier setup
```

**Option 2: Use in-cluster PostgreSQL**

```yaml
postgresql:
  enabled: true
  replicas: 1
  persistence:
    size: 100Gi
    storageClass: gp3
```

### Storage Configuration

**For Production: Use AWS S3**

```yaml
# Disable MinIO
minio:
  enabled: false

# Configure S3 in FHIR-MCP and Storage services
fhirMcp:
  env:
    STORAGE_BACKEND: s3
    STORAGE_S3_BUCKET: clinivault-storage
    STORAGE_S3_REGION: us-east-1
    # Use IRSA (IAM Roles for Service Accounts) - no keys needed
```

### Autoscaling Configuration

```yaml
fhirServer:
  autoscaling:
    enabled: true
    minReplicas: 2
    maxReplicas: 20
    targetCPU: 70
    targetMemory: 80

keycloak:
  autoscaling:
    enabled: true
    minReplicas: 2
    maxReplicas: 10
    targetCPU: 70
```

### Resource Limits

```yaml
fhirServer:
  resources:
    requests:
      memory: "1Gi"
      cpu: "1000m"
    limits:
      memory: "2Gi"
      cpu: "2000m"
```

## Monitoring & Observability

### 1. Install Prometheus & Grafana

```bash
# Add Prometheus repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Install kube-prometheus-stack
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace \
  --set prometheus.prometheusSpec.retention=30d \
  --set prometheus.prometheusSpec.storageSpec.volumeClaimTemplate.spec.resources.requests.storage=50Gi \
  --set grafana.adminPassword=admin

# Verify installation
kubectl get pods -n monitoring
```

### 2. Access Grafana

```bash
# Port forward
kubectl port-forward -n monitoring svc/prometheus-grafana 3000:80

# Access: http://localhost:3000
# Username: admin
# Password: admin (or from values)
```

### 3. Import CliniVault Dashboards

```bash
# Dashboards are in devops/cloud/monitoring/dashboards/
kubectl create configmap clinivault-dashboards \
  --from-file=devops/cloud/monitoring/dashboards/ \
  --namespace monitoring

# Label for auto-import
kubectl label configmap clinivault-dashboards \
  --namespace monitoring \
  grafana_dashboard=1
```

### 4. Configure Alerts

```bash
# Alerts are defined in Helm chart: alert_rules.yml
# View active alerts
kubectl get prometheusrules -n production
```

### 5. Logging with CloudWatch

```bash
# Install Fluent Bit for CloudWatch
kubectl apply -f https://raw.githubusercontent.com/aws-samples/amazon-cloudwatch-container-insights/latest/k8s-deployment-manifest-templates/deployment-mode/daemonset/container-insights-monitoring/quickstart/cwagent-fluent-bit-quickstart.yaml

# View logs in CloudWatch
# Log group: /aws/containerinsights/clinivault-cluster/application
```

## Security

### 1. Network Policies

```bash
# Apply network policies
kubectl apply -f devops/cloud/security/network-policies.yaml

# Verify
kubectl get networkpolicies -n production
```

### 2. Pod Security Standards

```bash
# Enable Pod Security Admission
kubectl label namespace production \
  pod-security.kubernetes.io/enforce=restricted \
  pod-security.kubernetes.io/audit=restricted \
  pod-security.kubernetes.io/warn=restricted
```

### 3. RBAC Configuration

```bash
# Create service accounts with minimal permissions
kubectl apply -f devops/cloud/security/rbac.yaml

# Verify
kubectl get serviceaccounts -n production
kubectl get rolebindings -n production
```

### 4. Secrets Management with AWS Secrets Manager

```bash
# Install External Secrets Operator
helm repo add external-secrets https://charts.external-secrets.io
helm install external-secrets \
  external-secrets/external-secrets \
  -n external-secrets-system \
  --create-namespace

# Create SecretStore
kubectl apply -f - <<EOF
apiVersion: external-secrets.io/v1beta1
kind: SecretStore
metadata:
  name: aws-secrets-manager
  namespace: production
spec:
  provider:
    aws:
      service: SecretsManager
      region: us-east-1
      auth:
        jwt:
          serviceAccountRef:
            name: external-secrets-sa
EOF
```

### 5. Image Scanning

```bash
# ECR scanning is enabled by default
# View scan results
aws ecr describe-image-scan-findings \
  --repository-name clinivault/hapi-fhir-server \
  --image-id imageTag=latest \
  --region us-east-1
```

## Backup & Disaster Recovery

### 1. Database Backups

**RDS Automated Backups**:
- Retention: 30 days
- Backup window: 03:00-04:00 UTC
- Point-in-time recovery enabled

**Manual Snapshots**:
```bash
# Create manual snapshot
aws rds create-db-snapshot \
  --db-instance-identifier clinivault-postgres \
  --db-snapshot-identifier clinivault-manual-$(date +%Y%m%d)

# List snapshots
aws rds describe-db-snapshots \
  --db-instance-identifier clinivault-postgres
```

### 2. Kubernetes Backups with Velero

```bash
# Install Velero
helm repo add vmware-tanzu https://vmware-tanzu.github.io/helm-charts
helm install velero vmware-tanzu/velero \
  --namespace velero \
  --create-namespace \
  --set configuration.provider=aws \
  --set configuration.backupStorageLocation.bucket=clinivault-backups \
  --set configuration.backupStorageLocation.config.region=us-east-1 \
  --set snapshotsEnabled=true \
  --set deployRestic=true

# Create backup schedule
velero schedule create daily-backup \
  --schedule="0 2 * * *" \
  --include-namespaces production

# Verify backup
velero backup get
```

### 3. Disaster Recovery Plan

**RTO (Recovery Time Objective)**: 4 hours
**RPO (Recovery Point Objective)**: 15 minutes

**Recovery Steps**:
1. Restore RDS from snapshot
2. Restore Kubernetes resources with Velero
3. Update DNS to new cluster
4. Verify all services healthy

## Scaling

### Horizontal Pod Autoscaling (HPA)

**Already configured in Helm chart**:
- FHIR Server: 2-20 pods based on CPU/memory
- Keycloak: 2-10 pods
- FHIR-MCP: 3-20 pods

**Monitor HPA**:
```bash
kubectl get hpa -n production
kubectl describe hpa fhir-server -n production
```

### Cluster Autoscaling

```bash
# Enable cluster autoscaler
kubectl apply -f https://raw.githubusercontent.com/kubernetes/autoscaler/master/cluster-autoscaler/cloudprovider/aws/examples/cluster-autoscaler-autodiscover.yaml

# Configure
kubectl -n kube-system annotate deployment.apps/cluster-autoscaler \
  cluster-autoscaler.kubernetes.io/safe-to-evict="false"

kubectl -n kube-system edit deployment.apps/cluster-autoscaler
# Add: --node-group-auto-discovery=asg:tag=k8s.io/cluster-autoscaler/enabled,k8s.io/cluster-autoscaler/clinivault-cluster
# Add: --balance-similar-node-groups
# Add: --skip-nodes-with-system-pods=false
```

### Vertical Pod Autoscaling (VPA)

```bash
# Install VPA
git clone https://github.com/kubernetes/autoscaler.git
cd autoscaler/vertical-pod-autoscaler
./hack/vpa-up.sh

# Apply VPA to FHIR server
kubectl apply -f - <<EOF
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: fhir-server-vpa
  namespace: production
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: fhir-server
  updatePolicy:
    updateMode: "Auto"
EOF
```

## CI/CD Integration

### GitHub Actions Deployment

Your CI/CD pipeline is already configured in `.github/workflows/build-and-push.yml`.

**To deploy automatically**:

1. **Configure GitHub Secrets**:
   - `AWS_ACCOUNT_ID`
   - `AWS_ROLE_ARN` (for OIDC)
   - `EKS_CLUSTER_NAME`
   - `SLACK_WEBHOOK_URL`

2. **Push to main branch** - Automatic deployment to production

3. **Manual deployment**:
   ```bash
   # Trigger via GitHub UI: Actions → Build and Push → Run workflow
   # Or via gh CLI:
   gh workflow run build-and-push.yml \
     -f environment=production \
     -f version=v1.0.0
   ```

### Manual Helm Upgrades

```bash
# Upgrade release
helm upgrade clinivault ./clinivault \
  --namespace production \
  --values clinivault/values-production.yaml \
  --wait \
  --timeout 10m

# Rollback if needed
helm rollback clinivault -n production

# View history
helm history clinivault -n production
```

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods -n production

# Describe pod
kubectl describe pod <pod-name> -n production

# Check events
kubectl get events -n production --sort-by='.lastTimestamp'

# View logs
kubectl logs <pod-name> -n production --previous
```

### Image Pull Errors

```bash
# Verify ECR access
aws ecr get-login-password --region us-east-1

# Check image exists
aws ecr describe-images \
  --repository-name clinivault/hapi-fhir-server \
  --region us-east-1

# Update image pull secret
kubectl delete secret regcred -n production
kubectl create secret docker-registry regcred \
  --docker-server=123456789012.dkr.ecr.us-east-1.amazonaws.com \
  --docker-username=AWS \
  --docker-password=$(aws ecr get-login-password --region us-east-1) \
  --namespace=production
```

### Database Connection Issues

```bash
# Test RDS connectivity
kubectl run -it --rm debug \
  --image=postgres:15 \
  --restart=Never \
  -- psql -h <rds-endpoint> -U postgres -d postgres

# Check security groups
aws ec2 describe-security-groups \
  --group-ids sg-0123456789abcdef0
```

### Load Balancer Not Created

```bash
# Check ALB controller logs
kubectl logs -n kube-system deployment/aws-load-balancer-controller

# Verify IAM permissions
kubectl describe sa aws-load-balancer-controller -n kube-system

# Check ingress annotations
kubectl describe ingress fhir-server -n production
```

### High Memory/CPU Usage

```bash
# Check resource usage
kubectl top nodes
kubectl top pods -n production

# Describe node
kubectl describe node <node-name>

# Check HPA status
kubectl get hpa -n production
```

## Cost Optimization

### 1. Right-Size Resources

```bash
# Use VPA recommendations
kubectl describe vpa fhir-server-vpa -n production

# Adjust requests/limits in values.yaml
```

### 2. Use Spot Instances

```bash
# Create spot instance node group
eksctl create nodegroup \
  --cluster clinivault-cluster \
  --name spot-workers \
  --node-type t3.xlarge \
  --nodes 2 \
  --nodes-min 0 \
  --nodes-max 5 \
  --spot \
  --instance-types t3.xlarge,t3a.xlarge
```

### 3. Enable Cluster Autoscaler

Already covered in [Scaling](#scaling) section.

### 4. Use S3 Lifecycle Policies

```json
{
  "Rules": [
    {
      "Id": "ArchiveOldBackups",
      "Status": "Enabled",
      "Transitions": [
        {
          "Days": 30,
          "StorageClass": "STANDARD_IA"
        },
        {
          "Days": 90,
          "StorageClass": "GLACIER"
        }
      ],
      "Expiration": {
        "Days": 365
      }
    }
  ]
}
```

### 5. Monitor Costs

```bash
# Enable cost allocation tags
aws ce get-cost-and-usage \
  --time-period Start=2024-01-01,End=2024-01-31 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --group-by Type=TAG,Key=Project
```

## Best Practices

1. **Use IRSA** (IAM Roles for Service Accounts) - No AWS credentials in pods
2. **Enable Pod Disruption Budgets** - Prevent cascading failures
3. **Use Resource Quotas** - Limit namespace resources
4. **Enable Network Policies** - Restrict pod-to-pod communication
5. **Rotate Secrets Regularly** - Use AWS Secrets Manager rotation
6. **Monitor Everything** - CloudWatch, Prometheus, X-Ray
7. **Test Disaster Recovery** - Regular DR drills
8. **Use GitOps** - ArgoCD or Flux for declarative deployments
9. **Implement Blue/Green Deployments** - Zero-downtime releases
10. **Regular Security Audits** - Trivy, kube-bench, Falco

## Next Steps

- [Local Deployment Guide](../local/LOCAL_DEPLOYMENT_GUIDE.md) - Development setup
- [API Documentation](../../docs/API.md) - API reference
- [Monitoring Guide](./MONITORING_GUIDE.md) - Detailed monitoring setup
- [Security Guide](./SECURITY_GUIDE.md) - HIPAA compliance checklist

## Support

- **Issues**: https://github.com/DrAkhilKolli/clinivault-platform/issues
- **Discussions**: https://github.com/DrAkhilKolli/clinivault-platform/discussions
- **Email**: devops@clinivault.com
- **Slack**: #clinivault-ops
