# Docker Build & Deployment Guide

## Overview

This guide covers building and deploying custom Docker images for CliniVault components to Amazon ECR and Kubernetes.

## Custom Images

### 1. HAPI FHIR Server
- **Source**: `FHIR-main/`
- **Image**: `clinivault/hapi-fhir-server`
- **Base**: Multi-stage build with Maven + eclipse-temurin:17-jre-alpine
- **Features**:
  - Spring Boot application
  - Keycloak OAuth2 integration
  - PostgreSQL support with HikariCP
  - SMART-on-FHIR capabilities
  - Multi-tenant partitioning
  - Prometheus metrics
  - Health checks

### 2. Keycloak
- **Source**: `keycloak-main/`
- **Image**: `clinivault/keycloak`
- **Base**: quay.io/keycloak/keycloak:23.0
- **Features**:
  - Custom CliniVault theme
  - Pre-configured clini realm
  - SMART-on-FHIR scopes
  - FHIR-specific JWT mappers
  - Auto-import realm on startup

### 3. FHIR-MCP
- **Source**: `FHIR-MCP/`
- **Image**: `clinivault/fhir-mcp`
- **Base**: python:3.11-slim
- **Features**:
  - FastAPI REST API
  - Model Context Protocol support
  - S3/MinIO storage integration
  - Prometheus metrics endpoint

## Prerequisites

### 1. AWS CLI Configured
```bash
aws configure
# Enter your AWS Access Key ID, Secret Access Key, and Region
```

### 2. Docker Installed
```bash
docker --version
# Should be 20.10 or higher
```

### 3. ECR Repositories Created
```bash
# Create repositories in AWS ECR
aws ecr create-repository --repository-name clinivault/hapi-fhir-server --region us-east-1
aws ecr create-repository --repository-name clinivault/keycloak --region us-east-1
aws ecr create-repository --repository-name clinivault/fhir-mcp --region us-east-1

# Enable image scanning
aws ecr put-image-scanning-configuration \
  --repository-name clinivault/hapi-fhir-server \
  --image-scanning-configuration scanOnPush=true \
  --region us-east-1
```

### 4. Environment Variables
Create `.env.docker` from the example:
```bash
cp devops/.env.docker.example devops/.env.docker
# Edit .env.docker with your AWS account ID and other settings
```

**Required variables**:
- `AWS_ACCOUNT_ID`: Your AWS account ID (e.g., 123456789012)
- `AWS_REGION`: AWS region (e.g., us-east-1)
- `VERSION`: Image version tag (e.g., v1.0.0 or latest)

## Quick Start

### Build and Push All Images
```bash
cd devops
./scripts/build-all.sh
```

This script will:
1. Login to Amazon ECR
2. Create ECR repositories if needed
3. Build all three custom images
4. Tag images with version and latest
5. Push to ECR
6. Display summary

### Deploy Locally with Docker Compose
```bash
cd devops
docker-compose up -d
```

### Test Endpoints
```bash
# HAPI FHIR Server
curl http://localhost:8090/fhir/metadata

# Keycloak
curl http://localhost:8080/realms/clini/.well-known/openid-configuration

# FHIR-MCP
curl http://localhost:8100/api/v1/health
```

## Manual Build Instructions

### HAPI FHIR Server
```bash
cd FHIR-main

# Build
docker build -t hapi-fhir-server:latest .

# Tag for ECR
docker tag hapi-fhir-server:latest \
  $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/clinivault/hapi-fhir-server:latest

# Push to ECR
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/clinivault/hapi-fhir-server:latest
```

### Keycloak
```bash
cd keycloak-main

# Build
docker build -t keycloak-custom:latest .

# Tag for ECR
docker tag keycloak-custom:latest \
  $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/clinivault/keycloak:latest

# Push to ECR
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/clinivault/keycloak:latest
```

### FHIR-MCP
```bash
cd FHIR-MCP

# Build
docker build -t fhir-mcp:latest .

# Tag for ECR
docker tag fhir-mcp:latest \
  $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/clinivault/fhir-mcp:latest

# Push to ECR
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/clinivault/fhir-mcp:latest
```

## CI/CD Pipeline

### GitHub Actions Workflow
The pipeline (`.github/workflows/build-and-push.yml`) automatically:

1. **On Push to main/develop**:
   - Builds all custom images
   - Runs tests (Maven for FHIR, pytest for FHIR-MCP)
   - Scans images with Trivy for vulnerabilities
   - Pushes to ECR with version tags
   - Deploys to EKS (production only)

2. **Security Scanning**:
   - Critical and high vulnerabilities are reported
   - Results uploaded to GitHub Security tab
   - Failed scans block deployment

3. **Notifications**:
   - Slack notifications for deployment status
   - GitHub commit status checks

### Required GitHub Secrets
Configure these in GitHub Settings → Secrets and Variables → Actions:

- `AWS_ACCOUNT_ID`: Your AWS account ID
- `AWS_ROLE_ARN`: IAM role ARN for OIDC authentication
- `SLACK_WEBHOOK_URL`: Slack webhook for notifications (optional)

### Trigger Manual Build
```bash
# Via GitHub UI: 
# Actions → Build and Push → Run workflow

# Or via GitHub CLI:
gh workflow run build-and-push.yml -f version=v1.2.3 -f deploy=true
```

## Image Versioning Strategy

### Tags
- **latest**: Latest build from `main` branch
- **SHA**: Commit SHA (e.g., `a1b2c3d`)
- **Semantic**: Manual version (e.g., `v1.2.3`)
- **Branch**: Branch name (e.g., `develop`)

### Example
```bash
# Build with specific version
VERSION=v1.0.0 ./scripts/build-all.sh

# Results in tags:
# - clinivault/hapi-fhir-server:v1.0.0
# - clinivault/hapi-fhir-server:latest
```

## Deployment

### Docker Compose (Development)
```bash
cd devops

# Pull images from ECR
docker-compose pull

# Start services
docker-compose up -d

# View logs
docker-compose logs -f fhir-server keycloak fhir-mcp

# Stop services
docker-compose down
```

### Kubernetes (Production)
```bash
# Update kubeconfig
aws eks update-kubeconfig --name clinivault-prod --region us-east-1

# Deploy with Helm
helm upgrade --install clinivault ./devops/helm/clinivault \
  --namespace clinivault \
  --create-namespace \
  --set fhirServer.image.tag=v1.0.0 \
  --set keycloak.image.tag=v1.0.0 \
  --set fhirMcp.image.tag=v1.0.0 \
  --values ./devops/helm/values-production.yaml \
  --wait --timeout 10m

# Check deployment
kubectl get pods -n clinivault
kubectl get services -n clinivault
kubectl get ingress -n clinivault

# View logs
kubectl logs -n clinivault -l app=fhir-server -f
```

## Troubleshooting

### Build Fails

**Maven build fails**:
```bash
cd FHIR-main
mvn clean package -DskipTests -X  # Debug mode
```

**Docker build fails**:
```bash
# Check disk space
docker system df

# Clean up
docker system prune -a

# Rebuild without cache
docker build --no-cache -t hapi-fhir-server:latest .
```

### ECR Login Fails
```bash
# Verify AWS credentials
aws sts get-caller-identity

# Manual login
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  $AWS_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com
```

### Image Too Large
Current image sizes:
- HAPI FHIR: ~450 MB (multi-stage build)
- Keycloak: ~600 MB
- FHIR-MCP: ~200 MB

**Optimization tips**:
1. Use multi-stage builds (already implemented)
2. Check .dockerignore files
3. Remove unnecessary dependencies
4. Use Alpine base images where possible

### Deployment Fails

**Check pod status**:
```bash
kubectl get pods -n clinivault
kubectl describe pod <pod-name> -n clinivault
kubectl logs <pod-name> -n clinivault
```

**Common issues**:
- Image pull errors: Check ECR permissions
- CrashLoopBackOff: Check application logs
- Pending: Check resource requests/limits

## Security Best Practices

### Image Scanning
All images are scanned with Trivy:
```bash
# Manual scan
trivy image $ECR_REGISTRY/clinivault/hapi-fhir-server:latest

# View vulnerabilities
aws ecr describe-image-scan-findings \
  --repository-name clinivault/hapi-fhir-server \
  --image-id imageTag=latest \
  --region us-east-1
```

### Secrets Management
- **Never** commit secrets to Git
- Use AWS Secrets Manager for production
- Rotate credentials regularly
- Use IAM roles instead of access keys where possible

### Image Signing
Consider implementing image signing:
```bash
# Using Docker Content Trust
export DOCKER_CONTENT_TRUST=1
docker push $ECR_REGISTRY/clinivault/hapi-fhir-server:latest
```

## Performance Optimization

### Build Cache
GitHub Actions uses layer caching:
```yaml
cache-from: type=gha
cache-to: type=gha,mode=max
```

### Multi-platform Builds
For ARM64 support:
```bash
docker buildx build --platform linux/amd64,linux/arm64 \
  -t $ECR_REGISTRY/clinivault/hapi-fhir-server:latest \
  --push .
```

### Resource Limits
Adjust in docker-compose.yml:
```yaml
deploy:
  resources:
    limits:
      cpus: '2.0'
      memory: 2G
    reservations:
      cpus: '1.0'
      memory: 1G
```

## Monitoring

### Build Metrics
- Build time: ~5-10 minutes per image
- Image sizes tracked in CI/CD
- Vulnerability scan results in GitHub Security

### Runtime Metrics
```bash
# Container stats
docker stats fhir-server keycloak fhir-mcp

# Kubernetes metrics
kubectl top pods -n clinivault
kubectl top nodes
```

## Support

### Resources
- HAPI FHIR Docs: https://hapifhir.io/hapi-fhir/docs/
- Keycloak Docs: https://www.keycloak.org/documentation
- Docker Docs: https://docs.docker.com/

### Getting Help
1. Check logs: `docker logs <container>` or `kubectl logs <pod>`
2. Review GitHub Actions runs
3. Check AWS ECR console for image status
4. Open GitHub issue with error details

### Common Commands
```bash
# Build all images locally
./devops/scripts/build-all.sh

# Deploy to development
cd devops && docker-compose up -d

# Deploy to production
helm upgrade --install clinivault ./devops/helm/clinivault

# View logs
docker-compose logs -f
kubectl logs -f -l app=fhir-server -n clinivault

# Check health
curl http://localhost:8090/fhir/metadata
curl http://localhost:8080/health/ready
```
