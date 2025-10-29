# Step 7: AWS S3 Storage Integration Guide

## Overview

This guide covers the implementation of Step 7 in the CliniVault platform: integrating AWS S3 object storage with Supabase, FHIR-MCP server, and Keycloak-controlled access management.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      CliniVault Storage Stack                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Frontend (CliniDeskUI)                                          │
│       │                                                           │
│       ├──→ Direct Upload via Supabase Storage API                │
│       │    (with JWT authentication)                             │
│       │                                                           │
│       └──→ Upload via FHIR-MCP API                               │
│            (with Keycloak JWT + FHIR context)                    │
│                                                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Keycloak (Identity & Access Management)                         │
│       │                                                           │
│       ├──→ Issues JWT tokens                                     │
│       └──→ Manages user roles & permissions                      │
│                                                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  FHIR-MCP Server (File Management Layer)                         │
│       │                                                           │
│       ├──→ Storage Router (/api/v1/storage/*)                    │
│       │    - /upload                                             │
│       │    - /download/{bucket}/{path}                           │
│       │    - /list                                               │
│       │    - /search/patient/{patient_id}                        │
│       │    - /url/{bucket}/{path} (signed URLs)                  │
│       │    - /metadata/{bucket}/{path}                           │
│       │                                                           │
│       └──→ Storage Service (storage_service.py)                  │
│            - File upload/download                                │
│            - Metadata indexing                                   │
│            - Access control checks                               │
│            - Audit logging                                       │
│                                                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Supabase Storage API                                            │
│       │                                                           │
│       ├──→ S3-compatible API                                     │
│       ├──→ RLS policies for access control                       │
│       └──→ PostgreSQL metadata storage                           │
│                                                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  S3 Storage Backend                                              │
│       │                                                           │
│       ├──→ MinIO (local development)                             │
│       │    - http://localhost:9000                               │
│       │    - Console: http://localhost:9001                      │
│       │                                                           │
│       └──→ AWS S3 (production)                                   │
│            - Bucket: clinivault-storage                          │
│            - Region: us-east-1 (configurable)                    │
│                                                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  PostgreSQL (Supabase DB)                                        │
│       │                                                           │
│       ├──→ storage.file_metadata                                 │
│       │    - File indexing & search                              │
│       │    - FHIR resource linkage                               │
│       │    - Keycloak user/org mapping                           │
│       │    - Patient context                                     │
│       │                                                           │
│       └──→ storage.file_access_log                               │
│            - Audit trail (HIPAA compliance)                      │
│            - Access timestamps & actions                         │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## Features

### 1. Storage Buckets

Four pre-configured buckets with specific purposes:

- **fhir-documents**: Medical records, PDFs, FHIR resources (100MB limit)
- **patient-attachments**: Photos, consent forms (50MB limit)
- **clinical-images**: X-rays, MRIs, DICOM files (500MB limit)
- **reports**: Analytics, exports, reports (50MB limit)

### 2. Access Control

#### Keycloak Integration
- JWT token validation for all API requests
- User identity extracted from token claims
- Organization-level access control
- Role-based permissions (RBAC)

#### RLS Policies
- Users can only view/manage their own files
- Organization-level sharing
- Public access option
- Service role has full access

#### Access Levels
- **private**: Only owner can access
- **shared**: Specific users can access
- **organization**: All users in organization
- **public**: Anyone with link can access

### 3. File Indexing & Metadata

#### Metadata Table Schema
```sql
storage.file_metadata (
  id, bucket_id, file_path, file_name, mime_type, file_size,
  resource_type, resource_id,           -- FHIR linkage
  keycloak_user_id, keycloak_org_id,   -- Keycloak mapping
  patient_id, encounter_id,             -- Patient context
  owner_id, access_level,               -- Access control
  tags[], description,                  -- Searchability
  created_at, updated_at
)
```

#### Search Capabilities
- Search by patient ID
- Search by FHIR resource type/ID
- Search by tags
- Search by organization
- Full-text search on descriptions

### 4. Audit Logging (HIPAA Compliance)

All file access events are logged:
```sql
storage.file_access_log (
  file_metadata_id, user_id, keycloak_user_id,
  action (view, download, upload, update, delete),
  ip_address, user_agent, accessed_at
)
```

### 5. FHIR Integration

Files can be linked to FHIR resources:
- DocumentReference
- Media
- Binary
- Patient attachments
- Observation images
- DiagnosticReport PDFs

## Setup Instructions

### Local Development (MinIO)

1. **Start the stack:**
```bash
cd devops
docker-compose up -d minio minio-setup
```

2. **Access MinIO console:**
- URL: http://localhost:9001
- Username: `minioadmin`
- Password: `minioadmin`

3. **Initialize storage:**
```bash
docker-compose exec supabase-db psql -U postgres -d postgres -f /docker-entrypoint-initdb.d/init-storage-buckets.sql
```

4. **Restart FHIR-MCP:**
```bash
docker-compose up -d --build fhir-mcp
```

### Production (AWS S3)

1. **Create S3 bucket:**
```bash
aws s3 mb s3://clinivault-storage --region us-east-1
```

2. **Configure bucket policies:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "SupabaseStorageAccess",
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::ACCOUNT_ID:user/supabase-storage"
      },
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::clinivault-storage/*",
        "arn:aws:s3:::clinivault-storage"
      ]
    }
  ]
}
```

3. **Update environment variables:**
```bash
# In .env or docker-compose.yml
STORAGE_BACKEND=s3
STORAGE_S3_ENDPOINT=https://s3.amazonaws.com
STORAGE_S3_BUCKET=clinivault-storage
STORAGE_S3_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
```

4. **Enable versioning (recommended):**
```bash
aws s3api put-bucket-versioning \
  --bucket clinivault-storage \
  --versioning-configuration Status=Enabled
```

5. **Enable encryption:**
```bash
aws s3api put-bucket-encryption \
  --bucket clinivault-storage \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'
```

## API Usage Examples

### 1. Upload File (via FHIR-MCP)

```bash
# Get Keycloak token
TOKEN=$(curl -X POST "http://localhost:8080/realms/clini/protocol/openid-connect/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=doctor@example.com" \
  -d "password=password" \
  -d "grant_type=password" \
  -d "client_id=fhir-server" \
  -d "client_secret=yv7xjF0jcJ8qnjdRZqgQ0HkxD3VOVsAN" \
  | jq -r '.access_token')

# Upload file
curl -X POST "http://localhost:8100/api/v1/storage/upload?bucket=fhir-documents&patient_id=Patient/123&resource_type=DocumentReference&access_level=private" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@medical-record.pdf"
```

Response:
```json
{
  "bucket": "fhir-documents",
  "path": "2025/10/29/a1b2c3d4-e5f6-7890-abcd-ef1234567890.pdf",
  "name": "medical-record.pdf",
  "size": 1048576,
  "mime_type": "application/pdf",
  "url": "http://supabase-kong:8000/storage/v1/object/fhir-documents/2025/10/29/...",
  "uploaded_at": "2025-10-29T12:00:00Z"
}
```

### 2. List Files by Patient

```bash
curl -X GET "http://localhost:8100/api/v1/storage/search/patient/Patient%2F123" \
  -H "Authorization: Bearer $TOKEN"
```

### 3. Download File

```bash
curl -X GET "http://localhost:8100/api/v1/storage/download/fhir-documents/2025/10/29/a1b2c3d4.pdf" \
  -H "Authorization: Bearer $TOKEN" \
  -o downloaded-file.pdf
```

### 4. Get Signed URL

```bash
curl -X GET "http://localhost:8100/api/v1/storage/url/fhir-documents/2025/10/29/a1b2c3d4.pdf?expires_in=3600" \
  -H "Authorization: Bearer $TOKEN"
```

Response:
```json
{
  "url": "http://supabase-kong:8000/storage/v1/object/sign/fhir-documents/2025/10/29/...?token=...",
  "expires_in": 3600
}
```

### 5. Direct Upload (Supabase Storage API)

```bash
curl -X POST "http://localhost:8000/storage/v1/object/patient-attachments/photo.jpg" \
  -H "Authorization: Bearer $SUPABASE_ANON_KEY" \
  -H "Content-Type: image/jpeg" \
  --data-binary @photo.jpg
```

## Frontend Integration

### React/TypeScript Example

```typescript
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(
  'http://localhost:8000',
  'your-anon-key'
)

// Upload with metadata
async function uploadFile(file: File, patientId: string) {
  // 1. Upload to storage
  const { data, error } = await supabase.storage
    .from('patient-attachments')
    .upload(`${Date.now()}_${file.name}`, file)

  if (error) throw error

  // 2. Create metadata record
  const { data: metadata } = await supabase
    .from('file_metadata')
    .insert({
      bucket_id: 'patient-attachments',
      file_path: data.path,
      file_name: file.name,
      mime_type: file.type,
      file_size: file.size,
      patient_id: patientId,
      access_level: 'private'
    })

  return { data, metadata }
}

// List patient files
async function listPatientFiles(patientId: string) {
  const { data } = await supabase
    .from('file_metadata')
    .select('*')
    .eq('patient_id', patientId)
    .order('created_at', { ascending: false })

  return data
}

// Get signed URL for viewing
async function getFileUrl(bucket: string, path: string) {
  const { data } = await supabase.storage
    .from(bucket)
    .createSignedUrl(path, 3600)

  return data?.signedUrl
}
```

## Security Considerations

### 1. HIPAA Compliance
- All file access is logged with timestamps and user identifiers
- Files are encrypted at rest (S3 server-side encryption)
- Files are encrypted in transit (HTTPS/TLS)
- Access control via RLS policies and Keycloak

### 2. Data Retention
- Automatic lifecycle policies for temporary files (90 days)
- Soft delete with version history
- Audit log retention (7 years for HIPAA)

### 3. Access Control Best Practices
- Always use JWT authentication
- Validate user permissions before granting access
- Use signed URLs for temporary access
- Implement organization-level isolation

### 4. File Validation
- MIME type validation
- File size limits per bucket
- Virus scanning (recommended for production)
- Content validation for medical files (DICOM, FHIR)

## Monitoring & Maintenance

### Health Checks
```bash
# MinIO health
curl http://localhost:9000/minio/health/live

# Supabase Storage health
curl http://localhost:8000/storage/v1/bucket

# FHIR-MCP storage health
curl http://localhost:8100/api/v1/health
```

### Storage Metrics
```sql
-- Total storage usage
SELECT 
  bucket_id,
  COUNT(*) as file_count,
  SUM(file_size) as total_size_bytes,
  SUM(file_size) / 1024 / 1024 / 1024 as total_size_gb
FROM storage.file_metadata
GROUP BY bucket_id;

-- Files by patient
SELECT 
  patient_id,
  COUNT(*) as file_count,
  SUM(file_size) as total_size
FROM storage.file_metadata
GROUP BY patient_id
ORDER BY total_size DESC
LIMIT 10;

-- Access audit summary
SELECT 
  action,
  COUNT(*) as count,
  DATE(accessed_at) as date
FROM storage.file_access_log
WHERE accessed_at > NOW() - INTERVAL '7 days'
GROUP BY action, DATE(accessed_at)
ORDER BY date DESC;
```

### Backup & Disaster Recovery
1. **S3 Cross-Region Replication** (production)
2. **Automated backups** of PostgreSQL metadata
3. **Version control** enabled on S3 buckets
4. **Point-in-time recovery** for metadata database

## Testing

### 1. Basic Upload/Download Test
```bash
./scripts/test-storage.sh
```

### 2. Access Control Test
```bash
./scripts/test-storage-access-control.sh
```

### 3. Performance Test
```bash
./scripts/test-storage-performance.sh
```

## Troubleshooting

### Issue: MinIO not accessible
```bash
docker-compose logs minio
docker-compose restart minio
```

### Issue: Storage buckets not created
```bash
docker-compose exec supabase-db psql -U postgres -d postgres -f /docker-entrypoint-initdb.d/init-storage-buckets.sql
```

### Issue: Permission denied on upload
Check:
1. JWT token is valid
2. User has correct role
3. RLS policies are enabled
4. Bucket name is correct

### Issue: File not found after upload
Check:
1. File metadata was created
2. S3/MinIO backend is accessible
3. Path is correctly formatted

## Next Steps

1. **Implement virus scanning** (ClamAV integration)
2. **Add image processing** (thumbnails, compression)
3. **Implement DICOM viewer** for medical images
4. **Add file versioning UI** in CliniDeskUI
5. **Implement bulk operations** (zip download, batch upload)
6. **Add CDN integration** for faster global access

## References

- [Supabase Storage Documentation](https://supabase.com/docs/guides/storage)
- [MinIO Documentation](https://min.io/docs/minio/linux/index.html)
- [AWS S3 Best Practices](https://docs.aws.amazon.com/AmazonS3/latest/userguide/best-practices.html)
- [HIPAA Security Rule](https://www.hhs.gov/hipaa/for-professionals/security/index.html)
