#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
WORKSPACE_ROOT="$(dirname "$(dirname "$SCRIPT_DIR")")"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}CliniVault - Build All Custom Images${NC}"
echo -e "${GREEN}========================================${NC}"

# Load environment variables
ENV_FILE="${SCRIPT_DIR}/../.env.docker"
if [ -f "$ENV_FILE" ]; then
    echo -e "${BLUE}Loading environment from $ENV_FILE${NC}"
    export $(cat "$ENV_FILE" | grep -v '^#' | xargs)
else
    echo -e "${YELLOW}Warning: .env.docker not found, using defaults${NC}"
fi

# Set defaults
AWS_ACCOUNT_ID=${AWS_ACCOUNT_ID:-"123456789012"}
AWS_REGION=${AWS_REGION:-"us-east-1"}
VERSION=${VERSION:-"latest"}

# Check if AWS credentials are configured
if [ -z "$AWS_ACCOUNT_ID" ] || [ "$AWS_ACCOUNT_ID" == "123456789012" ]; then
    echo -e "${RED}Error: AWS_ACCOUNT_ID not properly configured${NC}"
    echo -e "${YELLOW}Please set AWS_ACCOUNT_ID in .env.docker${NC}"
    exit 1
fi

ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

echo -e "${BLUE}Configuration:${NC}"
echo -e "  AWS Account: ${AWS_ACCOUNT_ID}"
echo -e "  AWS Region: ${AWS_REGION}"
echo -e "  ECR Registry: ${ECR_REGISTRY}"
echo -e "  Version: ${VERSION}"
echo ""

# Login to ECR
echo -e "${YELLOW}Logging into Amazon ECR...${NC}"
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$ECR_REGISTRY"
if [ $? -ne 0 ]; then
    echo -e "${RED}Failed to login to ECR${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Logged into ECR${NC}"
echo ""

# Create ECR repositories if they don't exist
echo -e "${YELLOW}Ensuring ECR repositories exist...${NC}"
for repo in "clinivault/hapi-fhir-server" "clinivault/keycloak" "clinivault/fhir-mcp"; do
    aws ecr describe-repositories --repository-names "$repo" --region "$AWS_REGION" > /dev/null 2>&1 || \
    aws ecr create-repository --repository-name "$repo" --region "$AWS_REGION" --image-scanning-configuration scanOnPush=true > /dev/null
    echo -e "${GREEN}✓ Repository $repo ready${NC}"
done
echo ""

# Build HAPI FHIR Server
echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}Building HAPI FHIR Server...${NC}"
echo -e "${YELLOW}========================================${NC}"
cd "$WORKSPACE_ROOT/FHIR-main"
docker build -t "$ECR_REGISTRY/clinivault/hapi-fhir-server:$VERSION" .
if [ $? -eq 0 ]; then
    docker tag "$ECR_REGISTRY/clinivault/hapi-fhir-server:$VERSION" "$ECR_REGISTRY/clinivault/hapi-fhir-server:latest"
    echo -e "${GREEN}✓ HAPI FHIR Server built successfully${NC}"
else
    echo -e "${RED}✗ Failed to build HAPI FHIR Server${NC}"
    exit 1
fi
echo ""

# Build Keycloak
echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}Building Keycloak...${NC}"
echo -e "${YELLOW}========================================${NC}"
cd "$WORKSPACE_ROOT/keycloak-main"
docker build -t "$ECR_REGISTRY/clinivault/keycloak:$VERSION" .
if [ $? -eq 0 ]; then
    docker tag "$ECR_REGISTRY/clinivault/keycloak:$VERSION" "$ECR_REGISTRY/clinivault/keycloak:latest"
    echo -e "${GREEN}✓ Keycloak built successfully${NC}"
else
    echo -e "${RED}✗ Failed to build Keycloak${NC}"
    exit 1
fi
echo ""

# Build FHIR-MCP
echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}Building FHIR-MCP...${NC}"
echo -e "${YELLOW}========================================${NC}"
cd "$WORKSPACE_ROOT/FHIR-MCP"
docker build -t "$ECR_REGISTRY/clinivault/fhir-mcp:$VERSION" .
if [ $? -eq 0 ]; then
    docker tag "$ECR_REGISTRY/clinivault/fhir-mcp:$VERSION" "$ECR_REGISTRY/clinivault/fhir-mcp:latest"
    echo -e "${GREEN}✓ FHIR-MCP built successfully${NC}"
else
    echo -e "${RED}✗ Failed to build FHIR-MCP${NC}"
    exit 1
fi
echo ""

# Push images
echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}Pushing images to ECR...${NC}"
echo -e "${YELLOW}========================================${NC}"

echo -e "${BLUE}Pushing HAPI FHIR Server...${NC}"
docker push "$ECR_REGISTRY/clinivault/hapi-fhir-server:$VERSION"
docker push "$ECR_REGISTRY/clinivault/hapi-fhir-server:latest"
echo -e "${GREEN}✓ HAPI FHIR Server pushed${NC}"

echo -e "${BLUE}Pushing Keycloak...${NC}"
docker push "$ECR_REGISTRY/clinivault/keycloak:$VERSION"
docker push "$ECR_REGISTRY/clinivault/keycloak:latest"
echo -e "${GREEN}✓ Keycloak pushed${NC}"

echo -e "${BLUE}Pushing FHIR-MCP...${NC}"
docker push "$ECR_REGISTRY/clinivault/fhir-mcp:$VERSION"
docker push "$ECR_REGISTRY/clinivault/fhir-mcp:latest"
echo -e "${GREEN}✓ FHIR-MCP pushed${NC}"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}All images built and pushed successfully!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}Images:${NC}"
echo -e "  HAPI FHIR: ${ECR_REGISTRY}/clinivault/hapi-fhir-server:${VERSION}"
echo -e "  Keycloak:  ${ECR_REGISTRY}/clinivault/keycloak:${VERSION}"
echo -e "  FHIR-MCP:  ${ECR_REGISTRY}/clinivault/fhir-mcp:${VERSION}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo -e "  1. Deploy with: docker-compose up -d"
echo -e "  2. Or deploy to Kubernetes: kubectl apply -f devops/k8s/"
echo -e "  3. Monitor deployment: kubectl get pods -n clinivault"
echo ""
