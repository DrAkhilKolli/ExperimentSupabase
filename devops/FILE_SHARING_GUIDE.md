# File Sharing with Permissions Guide

## Overview

CliniVault platform provides comprehensive file sharing capabilities with granular permission control. All storage is managed by Supabase and organized by application (not purpose), with access controlled by both Supabase RLS and Keycloak authentication.

## Architecture

### Application-Based Buckets

Storage is organized by application rather than by purpose:

- **`fhir-server`**: All FHIR server resources and medical documents
- **`fhir-mcp`**: MCP server files and AI agent data
- **`frontend-app`**: User uploads, profile photos, UI assets
- **`ai-agent`**: AI-generated content and analysis results

### Access Control Layers

1. **Keycloak Authentication**: JWT-based authentication for all API requests
2. **Supabase RLS**: Row-Level Security policies on storage tables
3. **File Shares**: Granular permission-based sharing system

## Permission Types

Each file share can grant specific permissions:

- **`can_read`**: View and download the file
- **`can_write`**: Modify the file contents
- **`can_delete`**: Delete the file
- **`can_share`**: Share the file with others

## Database Schema

### File Metadata Table

```sql
CREATE TABLE storage.file_metadata (
  id UUID PRIMARY KEY,
  bucket_id TEXT NOT NULL,
  file_path TEXT NOT NULL,
  file_name TEXT NOT NULL,
  mime_type TEXT NOT NULL,
  file_size BIGINT NOT NULL,
  
  -- Application Context
  application TEXT NOT NULL CHECK (application IN ('fhir-server', 'fhir-mcp', 'frontend-app', 'ai-agent')),
  
  -- FHIR Resource Linkage
  resource_type TEXT,
  resource_id TEXT,
  
  -- Keycloak User/Organization
  keycloak_user_id TEXT,
  keycloak_org_id TEXT,
  
  -- Patient Context
  patient_id TEXT,
  encounter_id TEXT,
  
  -- Access Control
  owner_id UUID REFERENCES auth.users(id),
  access_level TEXT DEFAULT 'private',
  is_shared BOOLEAN DEFAULT false,
  
  -- Metadata
  tags TEXT[],
  description TEXT,
  
  -- Audit
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### File Shares Table

```sql
CREATE TABLE storage.file_shares (
  id UUID PRIMARY KEY,
  file_metadata_id UUID NOT NULL REFERENCES storage.file_metadata(id),
  
  -- Shared with (Keycloak user, Supabase user, or email)
  shared_with_keycloak_user_id TEXT,
  shared_with_user_id UUID REFERENCES auth.users(id),
  shared_with_email TEXT,
  
  -- Permissions
  can_read BOOLEAN DEFAULT true NOT NULL,
  can_write BOOLEAN DEFAULT false NOT NULL,
  can_delete BOOLEAN DEFAULT false NOT NULL,
  can_share BOOLEAN DEFAULT false NOT NULL,
  
  -- Sharing metadata
  shared_by_user_id UUID REFERENCES auth.users(id),
  shared_by_keycloak_user_id TEXT,
  shared_at TIMESTAMPTZ DEFAULT NOW(),
  expires_at TIMESTAMPTZ,
  
  -- Audit
  last_accessed_at TIMESTAMPTZ,
  access_count INTEGER DEFAULT 0,
  revoked BOOLEAN DEFAULT false,
  revoked_at TIMESTAMPTZ,
  revoked_by UUID REFERENCES auth.users(id)
);
```

## API Endpoints

### 1. Upload File

```bash
POST /api/v1/storage/upload

Headers:
  Authorization: Bearer <keycloak_jwt_token>
  Content-Type: multipart/form-data

Body:
  file: <file_binary>
  bucket: fhir-server|fhir-mcp|frontend-app|ai-agent
  metadata: {
    "application": "fhir-server",
    "resource_type": "DocumentReference",
    "resource_id": "doc-123",
    "patient_id": "patient-456",
    "tags": ["lab-results", "urgent"],
    "description": "Lab results for patient"
  }
```

### 2. Share File

```bash
POST /api/v1/storage/share

Headers:
  Authorization: Bearer <keycloak_jwt_token>
  Content-Type: application/json

Body:
{
  "file_metadata_id": "550e8400-e29b-41d4-a716-446655440000",
  "shared_with_keycloak_user_id": "keycloak-user-123",
  "shared_with_email": "doctor@hospital.com",
  "can_read": true,
  "can_write": false,
  "can_delete": false,
  "can_share": false,
  "expires_at": "2025-12-31T23:59:59Z"
}

Response:
{
  "share_id": "660e8400-e29b-41d4-a716-446655440000",
  "message": "File shared successfully"
}
```

**Requirements:**
- At least one recipient identifier must be provided (`shared_with_keycloak_user_id`, `shared_with_user_id`, or `shared_with_email`)
- User must own the file or have `can_share` permission
- Valid Keycloak JWT token required

### 3. Get File Shares

```bash
GET /api/v1/storage/shares/{file_metadata_id}

Headers:
  Authorization: Bearer <keycloak_jwt_token>

Response:
{
  "file_metadata_id": "550e8400-e29b-41d4-a716-446655440000",
  "shares": [
    {
      "id": "660e8400-e29b-41d4-a716-446655440000",
      "shared_with_email": "doctor@hospital.com",
      "can_read": true,
      "can_write": false,
      "can_delete": false,
      "can_share": false,
      "shared_at": "2025-01-15T10:30:00Z",
      "expires_at": "2025-12-31T23:59:59Z",
      "revoked": false,
      "access_count": 5,
      "last_accessed_at": "2025-01-20T14:22:00Z"
    }
  ],
  "total": 1
}
```

### 4. Revoke Share

```bash
DELETE /api/v1/storage/share/{share_id}

Headers:
  Authorization: Bearer <keycloak_jwt_token>

Response:
{
  "message": "File share revoked successfully"
}
```

**Authorization:**
- File owner can revoke any share
- User who created the share can revoke it

### 5. Download File (With Share Permission)

```bash
GET /api/v1/storage/download/{bucket}/{path}

Headers:
  Authorization: Bearer <keycloak_jwt_token>

Response:
  - If user has access (owner or shared with read permission): File binary
  - Otherwise: 403 Forbidden
```

### 6. List Files

```bash
GET /api/v1/storage/list?bucket=fhir-server&patient_id=patient-456

Headers:
  Authorization: Bearer <keycloak_jwt_token>

Response:
{
  "files": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "file_name": "lab-results.pdf",
      "file_size": 1048576,
      "mime_type": "application/pdf",
      "application": "fhir-server",
      "patient_id": "patient-456",
      "is_shared": true,
      "created_at": "2025-01-15T10:30:00Z"
    }
  ],
  "total": 1
}
```

## Row-Level Security (RLS) Policies

### File Objects (storage.objects)

1. **View Access**: Users can view files they own or have been shared with (read permission)
2. **Upload**: Authenticated users can upload to any application bucket
3. **Update**: Users can update files they own or have write permission
4. **Delete**: Users can delete files they own or have delete permission

### File Metadata (storage.file_metadata)

1. **View**: Users can view metadata for files they own, shared files, or public/organization files
2. **Insert**: Authenticated users can create metadata for their uploads
3. **Update**: Users can update metadata for files they own
4. **Delete**: Users can delete metadata for files they own

### File Shares (storage.file_shares)

1. **View**: Users can view shares for files they own or shares they're included in
2. **Create**: Users can create shares for files they own or have share permission
3. **Update**: Users can revoke shares they created or for files they own
4. **Delete**: Users can delete shares they created or for files they own

## Helper Functions

### Check File Access

```sql
SELECT storage.check_file_access(
  'fhir-server',          -- bucket_id
  'path/to/file.pdf',     -- file_path
  'user-uuid',            -- user_id
  'read'                  -- required_permission: read|write|delete|share
);
```

### Share File

```sql
SELECT storage.share_file(
  'file-metadata-uuid',   -- p_file_metadata_id
  'keycloak-user-id',     -- p_shared_with_keycloak_user_id
  NULL,                   -- p_shared_with_user_id
  'user@example.com',     -- p_shared_with_email
  true,                   -- p_can_read
  false,                  -- p_can_write
  false,                  -- p_can_delete
  false,                  -- p_can_share
  '2025-12-31T23:59:59Z'  -- p_expires_at
);
```

### Revoke Share

```sql
SELECT storage.revoke_file_share('share-uuid');
```

### Get File Shares

```sql
SELECT * FROM storage.get_file_shares('file-metadata-uuid');
```

## Use Cases

### 1. Doctor Shares Lab Results with Patient (Read-Only)

```bash
# Doctor uploads lab results
curl -X POST http://localhost:8100/api/v1/storage/upload \
  -H "Authorization: Bearer $DOCTOR_TOKEN" \
  -F "file=@lab-results.pdf" \
  -F 'bucket=fhir-server' \
  -F 'metadata={"application":"fhir-server","resource_type":"DiagnosticReport","patient_id":"patient-123","tags":["lab","blood-work"]}'

# Response includes file_metadata_id: "file-abc-123"

# Doctor shares with patient (read-only)
curl -X POST http://localhost:8100/api/v1/storage/share \
  -H "Authorization: Bearer $DOCTOR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "file_metadata_id": "file-abc-123",
    "shared_with_email": "patient@email.com",
    "can_read": true,
    "can_write": false,
    "can_delete": false,
    "can_share": false
  }'

# Patient can now download the file
curl -X GET http://localhost:8100/api/v1/storage/download/fhir-server/2025/01/29/file-abc-123.pdf \
  -H "Authorization: Bearer $PATIENT_TOKEN" \
  -o lab-results.pdf
```

### 2. Collaborative Document Editing (Read-Write)

```bash
# User A shares document with User B (read-write)
curl -X POST http://localhost:8100/api/v1/storage/share \
  -H "Authorization: Bearer $USER_A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "file_metadata_id": "file-doc-456",
    "shared_with_keycloak_user_id": "user-b-keycloak-id",
    "can_read": true,
    "can_write": true,
    "can_delete": false,
    "can_share": false
  }'

# User B can now download and modify
curl -X GET http://localhost:8100/api/v1/storage/download/fhir-mcp/2025/01/29/file-doc-456.json \
  -H "Authorization: Bearer $USER_B_TOKEN"

# User B uploads modified version
curl -X POST http://localhost:8100/api/v1/storage/upload \
  -H "Authorization: Bearer $USER_B_TOKEN" \
  -F "file=@modified-doc.json" \
  -F "bucket=fhir-mcp" \
  -F "path=2025/01/29/file-doc-456.json"
```

### 3. Temporary Share with Expiration

```bash
# Share file for 7 days
curl -X POST http://localhost:8100/api/v1/storage/share \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "file_metadata_id": "file-temp-789",
    "shared_with_email": "consultant@external.com",
    "can_read": true,
    "can_write": false,
    "can_delete": false,
    "can_share": false,
    "expires_at": "'$(date -u -v+7d +%Y-%m-%dT%H:%M:%SZ)'"
  }'
```

### 4. Delegate Sharing Permission

```bash
# Admin shares with team lead and grants share permission
curl -X POST http://localhost:8100/api/v1/storage/share \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "file_metadata_id": "file-policy-101",
    "shared_with_keycloak_user_id": "team-lead-id",
    "can_read": true,
    "can_write": false,
    "can_delete": false,
    "can_share": true
  }'

# Team lead can now share with team members
curl -X POST http://localhost:8100/api/v1/storage/share \
  -H "Authorization: Bearer $TEAM_LEAD_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "file_metadata_id": "file-policy-101",
    "shared_with_email": "team-member@company.com",
    "can_read": true,
    "can_write": false,
    "can_delete": false,
    "can_share": false
  }'
```

### 5. Revoke Access

```bash
# Get all shares for a file
curl -X GET http://localhost:8100/api/v1/storage/shares/file-abc-123 \
  -H "Authorization: Bearer $OWNER_TOKEN"

# Response includes share IDs

# Revoke specific share
curl -X DELETE http://localhost:8100/api/v1/storage/share/share-xyz-789 \
  -H "Authorization: Bearer $OWNER_TOKEN"
```

## Security Considerations

### HIPAA Compliance

- All file access is logged in `storage.file_access_log`
- Audit trail includes timestamp, user, action, IP address
- Patient data access requires proper authorization
- Share expiration enforced automatically

### Permission Inheritance

- Permissions are NOT inherited from parent folders
- Each file has explicit permissions
- Organization-level access requires `access_level='organization'`

### Keycloak Integration

- All API calls require valid Keycloak JWT token
- Token must contain `sub` (subject/user ID) claim
- Organizations managed through Keycloak groups
- Role-based access can be layered on top

### Best Practices

1. **Principle of Least Privilege**: Only grant necessary permissions
2. **Expiration Dates**: Set expiration for temporary shares
3. **Regular Audits**: Review active shares periodically
4. **Revoke on Termination**: Remove access when users leave
5. **Monitor Access Logs**: Track unusual access patterns

## Testing

### Integration Test Script

```bash
#!/bin/bash

# File: test-file-sharing.sh
# Test file sharing functionality

set -e

# Get Keycloak token
TOKEN=$(curl -s -X POST "http://localhost:8080/realms/clini/protocol/openid-connect/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser" \
  -d "password=testpassword" \
  -d "grant_type=password" \
  -d "client_id=fhir-mcp" \
  | jq -r '.access_token')

# 1. Upload file
echo "1. Uploading test file..."
UPLOAD_RESPONSE=$(curl -s -X POST "http://localhost:8100/api/v1/storage/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@test-document.pdf" \
  -F "bucket=fhir-server" \
  -F 'metadata={"application":"fhir-server","patient_id":"patient-123","tags":["test"]}')

FILE_ID=$(echo $UPLOAD_RESPONSE | jq -r '.metadata.id')
echo "File uploaded with ID: $FILE_ID"

# 2. Share file
echo "2. Sharing file..."
SHARE_RESPONSE=$(curl -s -X POST "http://localhost:8100/api/v1/storage/share" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"file_metadata_id\": \"$FILE_ID\",
    \"shared_with_email\": \"recipient@example.com\",
    \"can_read\": true,
    \"can_write\": false
  }")

SHARE_ID=$(echo $SHARE_RESPONSE | jq -r '.share_id')
echo "File shared with ID: $SHARE_ID"

# 3. Get shares
echo "3. Getting file shares..."
curl -s -X GET "http://localhost:8100/api/v1/storage/shares/$FILE_ID" \
  -H "Authorization: Bearer $TOKEN" \
  | jq '.'

# 4. Revoke share
echo "4. Revoking share..."
curl -s -X DELETE "http://localhost:8100/api/v1/storage/share/$SHARE_ID" \
  -H "Authorization: Bearer $TOKEN" \
  | jq '.'

echo "Test complete!"
```

## Deployment

### Initialize Schema

```bash
# Copy SQL to container
docker cp init-storage-buckets.sql supabase-db:/tmp/

# Execute SQL
docker exec supabase-db psql -U postgres -d postgres -f /tmp/init-storage-buckets.sql
```

### Restart Services

```bash
# Rebuild FHIR-MCP with updated code
docker-compose up -d --build fhir-mcp

# Restart MinIO to create application buckets
docker-compose up -d --force-recreate minio-setup
```

### Verify Setup

```bash
# Check FHIR-MCP health
curl http://localhost:8100/api/v1/health

# Check MinIO buckets
docker exec minio mc ls myminio/
```

## Troubleshooting

### Issue: "Access denied" when accessing shared file

**Solution:**
- Verify share is not revoked: Check `revoked` field
- Check expiration: Ensure `expires_at` is in future
- Verify user identity: Match Keycloak user ID or email
- Check permission: Ensure required permission is granted

### Issue: "User does not have permission to share this file"

**Solution:**
- Verify user owns the file
- Check if user has `can_share` permission from another share
- Ensure file exists in metadata table

### Issue: Share not appearing in list

**Solution:**
- Check RLS policies are enabled
- Verify user has permission to view shares
- Ensure share was created successfully (check response)

## Monitoring

### Active Shares Query

```sql
-- Get all active shares
SELECT 
  fs.id,
  fm.file_name,
  fs.shared_with_email,
  fs.can_read,
  fs.can_write,
  fs.shared_at,
  fs.expires_at,
  fs.access_count
FROM storage.file_shares fs
JOIN storage.file_metadata fm ON fm.id = fs.file_metadata_id
WHERE fs.revoked = false
  AND (fs.expires_at IS NULL OR fs.expires_at > NOW())
ORDER BY fs.shared_at DESC;
```

### Access Audit Query

```sql
-- Get file access history
SELECT 
  fm.file_name,
  fal.action,
  fal.keycloak_user_id,
  fal.accessed_at,
  fal.ip_address
FROM storage.file_access_log fal
JOIN storage.file_metadata fm ON fm.id = fal.file_metadata_id
WHERE fm.patient_id = 'patient-123'
ORDER BY fal.accessed_at DESC
LIMIT 100;
```

## Next Steps

1. **Frontend Integration**: Build UI for file sharing in CliniDeskUI
2. **Email Notifications**: Send email when file is shared
3. **Share Links**: Generate time-limited public share links
4. **Bulk Operations**: Share multiple files at once
5. **Access Requests**: Allow users to request access to files
6. **Approval Workflows**: Require approval for sensitive file shares
7. **Advanced Search**: Search files by share status, permissions
8. **Analytics**: Dashboard for file sharing activity

---

**Document Version**: 1.0  
**Last Updated**: January 29, 2025  
**Author**: CliniVault Platform Team
