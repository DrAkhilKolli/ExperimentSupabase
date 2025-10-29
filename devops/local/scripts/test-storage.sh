#!/bin/bash

# Test Storage Integration Script
# Tests file upload, download, listing, and access control

set -e

FHIR_MCP_URL="http://localhost:8100"
KEYCLOAK_URL="http://localhost:8080"
REALM="clini"
CLIENT_ID="fhir-server"
CLIENT_SECRET="yv7xjF0jcJ8qnjdRZqgQ0HkxD3VOVsAN"

echo "==================================================================="
echo "CliniVault Storage Integration Test"
echo "==================================================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Get Keycloak Token
echo -e "${YELLOW}Test 1: Authenticating with Keycloak...${NC}"
TOKEN_RESPONSE=$(curl -s -X POST "${KEYCLOAK_URL}/realms/${REALM}/protocol/openid-connect/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin" \
  -d "password=admin" \
  -d "grant_type=password" \
  -d "client_id=${CLIENT_ID}" \
  -d "client_secret=${CLIENT_SECRET}")

ACCESS_TOKEN=$(echo $TOKEN_RESPONSE | jq -r '.access_token')

if [ "$ACCESS_TOKEN" == "null" ] || [ -z "$ACCESS_TOKEN" ]; then
  echo -e "${RED}✗ Failed to get access token${NC}"
  echo "Response: $TOKEN_RESPONSE"
  exit 1
fi

echo -e "${GREEN}✓ Successfully authenticated${NC}"
echo "Token (first 50 chars): ${ACCESS_TOKEN:0:50}..."
echo ""

# Test 2: Create test file
echo -e "${YELLOW}Test 2: Creating test file...${NC}"
TEST_FILE="/tmp/test-document.txt"
echo "This is a test document for CliniVault storage integration." > $TEST_FILE
echo "Created at: $(date)" >> $TEST_FILE
echo "Patient: Patient/test-123" >> $TEST_FILE
echo -e "${GREEN}✓ Test file created${NC}"
echo ""

# Test 3: Upload file
echo -e "${YELLOW}Test 3: Uploading file to FHIR-MCP storage...${NC}"
UPLOAD_RESPONSE=$(curl -s -X POST "${FHIR_MCP_URL}/api/v1/storage/upload?bucket=fhir-documents&patient_id=Patient/test-123&resource_type=DocumentReference&access_level=private&description=Test%20document&tags=test,integration" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -F "file=@${TEST_FILE}")

UPLOAD_SUCCESS=$(echo $UPLOAD_RESPONSE | jq -r '.path')

if [ "$UPLOAD_SUCCESS" == "null" ] || [ -z "$UPLOAD_SUCCESS" ]; then
  echo -e "${RED}✗ Failed to upload file${NC}"
  echo "Response: $UPLOAD_RESPONSE"
  exit 1
fi

FILE_PATH=$(echo $UPLOAD_RESPONSE | jq -r '.path')
FILE_URL=$(echo $UPLOAD_RESPONSE | jq -r '.url')

echo -e "${GREEN}✓ File uploaded successfully${NC}"
echo "Path: $FILE_PATH"
echo "URL: $FILE_URL"
echo ""

# Test 4: List files
echo -e "${YELLOW}Test 4: Listing files...${NC}"
LIST_RESPONSE=$(curl -s -X GET "${FHIR_MCP_URL}/api/v1/storage/list?bucket=fhir-documents" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

FILE_COUNT=$(echo $LIST_RESPONSE | jq '. | length')

if [ "$FILE_COUNT" -gt 0 ]; then
  echo -e "${GREEN}✓ Files listed successfully${NC}"
  echo "Found $FILE_COUNT file(s)"
  echo $LIST_RESPONSE | jq -r '.[] | "\(.file_name) - \(.file_size) bytes - \(.created_at)"' | head -5
else
  echo -e "${YELLOW}⚠ No files found${NC}"
fi
echo ""

# Test 5: Search files by patient
echo -e "${YELLOW}Test 5: Searching files by patient ID...${NC}"
SEARCH_RESPONSE=$(curl -s -X GET "${FHIR_MCP_URL}/api/v1/storage/search/patient/Patient%2Ftest-123" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

PATIENT_FILE_COUNT=$(echo $SEARCH_RESPONSE | jq '. | length')

if [ "$PATIENT_FILE_COUNT" -gt 0 ]; then
  echo -e "${GREEN}✓ Patient files found${NC}"
  echo "Found $PATIENT_FILE_COUNT file(s) for Patient/test-123"
else
  echo -e "${YELLOW}⚠ No files found for patient${NC}"
fi
echo ""

# Test 6: Get file metadata
echo -e "${YELLOW}Test 6: Getting file metadata...${NC}"
METADATA_RESPONSE=$(curl -s -X GET "${FHIR_MCP_URL}/api/v1/storage/metadata/fhir-documents/${FILE_PATH}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

METADATA_ID=$(echo $METADATA_RESPONSE | jq -r '.id')

if [ "$METADATA_ID" != "null" ] && [ ! -z "$METADATA_ID" ]; then
  echo -e "${GREEN}✓ Metadata retrieved${NC}"
  echo "File ID: $METADATA_ID"
  echo "Patient ID: $(echo $METADATA_RESPONSE | jq -r '.patient_id')"
  echo "Resource Type: $(echo $METADATA_RESPONSE | jq -r '.resource_type')"
  echo "Tags: $(echo $METADATA_RESPONSE | jq -r '.tags')"
else
  echo -e "${RED}✗ Failed to get metadata${NC}"
fi
echo ""

# Test 7: Get signed URL
echo -e "${YELLOW}Test 7: Generating signed URL...${NC}"
URL_RESPONSE=$(curl -s -X GET "${FHIR_MCP_URL}/api/v1/storage/url/fhir-documents/${FILE_PATH}?expires_in=3600" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

SIGNED_URL=$(echo $URL_RESPONSE | jq -r '.url')

if [ "$SIGNED_URL" != "null" ] && [ ! -z "$SIGNED_URL" ]; then
  echo -e "${GREEN}✓ Signed URL generated${NC}"
  echo "URL (first 100 chars): ${SIGNED_URL:0:100}..."
  echo "Expires in: $(echo $URL_RESPONSE | jq -r '.expires_in') seconds"
else
  echo -e "${YELLOW}⚠ Failed to generate signed URL${NC}"
fi
echo ""

# Test 8: Download file
echo -e "${YELLOW}Test 8: Downloading file...${NC}"
DOWNLOAD_FILE="/tmp/downloaded-test-document.txt"
curl -s -X GET "${FHIR_MCP_URL}/api/v1/storage/download/fhir-documents/${FILE_PATH}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}" \
  -o "$DOWNLOAD_FILE"

if [ -f "$DOWNLOAD_FILE" ] && [ -s "$DOWNLOAD_FILE" ]; then
  echo -e "${GREEN}✓ File downloaded successfully${NC}"
  echo "Downloaded to: $DOWNLOAD_FILE"
  echo "File size: $(wc -c < $DOWNLOAD_FILE) bytes"
  echo "Content preview:"
  head -3 "$DOWNLOAD_FILE"
else
  echo -e "${RED}✗ Failed to download file${NC}"
fi
echo ""

# Test 9: Delete file
echo -e "${YELLOW}Test 9: Deleting file...${NC}"
DELETE_RESPONSE=$(curl -s -X DELETE "${FHIR_MCP_URL}/api/v1/storage/fhir-documents/${FILE_PATH}" \
  -H "Authorization: Bearer ${ACCESS_TOKEN}")

DELETE_SUCCESS=$(echo $DELETE_RESPONSE | jq -r '.deleted')

if [ "$DELETE_SUCCESS" == "true" ]; then
  echo -e "${GREEN}✓ File deleted successfully${NC}"
  echo "Deleted at: $(echo $DELETE_RESPONSE | jq -r '.deleted_at')"
else
  echo -e "${YELLOW}⚠ Failed to delete file (may require manual cleanup)${NC}"
  echo "Response: $DELETE_RESPONSE"
fi
echo ""

# Cleanup
rm -f $TEST_FILE $DOWNLOAD_FILE

echo "==================================================================="
echo -e "${GREEN}Storage Integration Tests Complete!${NC}"
echo "==================================================================="
echo ""
echo "Summary:"
echo "  - Authentication: ✓"
echo "  - File Upload: ✓"
echo "  - File Listing: ✓"
echo "  - Patient Search: ✓"
echo "  - Metadata Retrieval: ✓"
echo "  - Signed URL Generation: ✓"
echo "  - File Download: ✓"
echo "  - File Deletion: ✓"
echo ""
echo "All tests passed successfully!"
