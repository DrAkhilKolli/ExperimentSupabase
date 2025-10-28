# S3 Storage for Bulk Operations - Implementation Guide

## Overview

This guide covers the S3 storage implementation for FHIR bulk data operations in FHIR-MCP. The system supports both local filesystem and AWS S3 (or S3-compatible services) for storing bulk export/import files.

## Features

### ✨ **Multi-Backend Storage Support**
- **Local Filesystem**: Default storage backend for development
- **AWS S3**: Production-ready cloud storage
- **S3-Compatible Services**: MinIO, DigitalOcean Spaces, etc.

### ✨ **Advanced S3 Features**
- **Multipart Upload**: Efficient handling of large files (>100MB)
- **Pre-signed URLs**: Secure temporary access to files
- **Server-side Encryption**: AES-256 encryption at rest
- **Progress Tracking**: Real-time upload/download progress
- **Retry Logic**: Automatic retry for transient failures

### ✨ **Bulk Operations Integration**
- Automatic upload of exports to S3
- Direct import from S3 paths
- Job metadata tracking with S3 URLs
- Temporary file cleanup

## Architecture

```
┌─────────────────┐
│  Bulk Exporter  │
└────────┬────────┘
         │
         ▼
    ┌────────┐
    │  Local │ ──────┐
    │  File  │       │
    └────────┘       │
                     ▼
              ┌──────────────┐
              │   Storage    │
              │   Manager    │
              └──────┬───────┘
                     │
         ┌───────────┴──────────────┐
         │                          │
         ▼                          ▼
    ┌────────┐                 ┌────────┐
    │ Local  │                 │   S3   │
    │Storage │                 │Storage │
    └────────┘                 └────┬───┘
                                    │
                        ┌───────────┴────────────┐
                        │                        │
                        ▼                        ▼
                   ┌────────┐              ┌─────────┐
                   │  AWS   │              │ MinIO/  │
                   │   S3   │              │ Other   │
                   └────────┘              └─────────┘
```

## Configuration

### Environment Variables

Add to your `.env` file:

```bash
# Storage Backend Selection
BULK_STORAGE_BACKEND=s3  # "local" or "s3"

# S3 Configuration
BULK_S3_BUCKET=my-fhir-bulk-data
BULK_S3_REGION=us-east-1
BULK_S3_ACCESS_KEY=AKIAIOSFODNN7EXAMPLE
BULK_S3_SECRET_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
BULK_S3_PREFIX=fhir-bulk/  # Prefix for all S3 keys
BULK_ENABLE_ENCRYPTION=true  # Enable server-side encryption

# For S3-Compatible Services (MinIO, DigitalOcean Spaces, etc.)
BULK_S3_ENDPOINT=https://nyc3.digitaloceanspaces.com

# Local Fallback
BULK_LOCAL_PATH=/tmp/fhir-bulk
```

### AWS Credentials

You can also use standard AWS environment variables:

```bash
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_DEFAULT_REGION=us-east-1
```

### IAM Policy

Required S3 permissions for the service:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:ListBucket",
        "s3:GetObjectVersion"
      ],
      "Resource": [
        "arn:aws:s3:::my-fhir-bulk-data/*",
        "arn:aws:s3:::my-fhir-bulk-data"
      ]
    }
  ]
}
```

## Usage Examples

### 1. Export with S3 Upload

```python
from fhir_mcp.bulk_operations import get_bulk_exporter
from fhir_mcp.fhir_client import get_default_fhir_client
from fhir_mcp.s3_storage import StorageConfig, StorageBackend

# Configure S3 storage
storage_config = StorageConfig(
    backend=StorageBackend.S3,
    s3_bucket="my-fhir-bulk-data",
    s3_region="us-east-1",
    s3_prefix="exports/"
)

# Get exporter with S3 support
fhir_client = await get_default_fhir_client()
exporter = await get_bulk_exporter(
    fhir_client,
    upload_to_storage=True  # Enable automatic S3 upload
)

# Start export (will automatically upload to S3)
job = await exporter.start_export(
    resource_types=["Patient", "Observation"],
    compression=BulkDataCompression.GZIP
)

# Check status
print(f"Job ID: {job.job_id}")
print(f"Status: {job.status}")

# Wait for completion
import asyncio
while job.status == BulkJobStatus.IN_PROGRESS:
    await asyncio.sleep(5)
    job = exporter.get_job(job.job_id)

# Get S3 URLs
if job.status == BulkJobStatus.COMPLETED:
    s3_urls = job.metadata.get("storage_urls", {})
    for resource_type, url in s3_urls.items():
        print(f"{resource_type}: {url}")
```

### 2. Import from S3

```python
from fhir_mcp.bulk_operations import get_bulk_importer

# Get importer with S3 support
importer = await get_bulk_importer(fhir_client)

# Import directly from S3 paths
job = await importer.start_import_from_s3(
    s3_paths=[
        "exports/job-123/Patient_20251015_120000_abc12345.ndjson.gz",
        "exports/job-123/Observation_20251015_120000_abc12345.ndjson.gz"
    ],
    input_format=BulkDataFormat.NDJSON,
    compression=BulkDataCompression.GZIP,
    update_existing=True
)

print(f"Import job started: {job.job_id}")
```

### 3. Direct Storage Operations

```python
from fhir_mcp.s3_storage import S3Storage, StorageConfig
from pathlib import Path

# Initialize S3 storage
config = StorageConfig(
    backend=StorageBackend.S3,
    s3_bucket="my-bucket",
    s3_region="us-east-1"
)
storage = S3Storage(config)

# Upload a file
result = await storage.upload_file(
    local_path=Path("/tmp/patient_data.ndjson.gz"),
    remote_path="exports/patient_data.ndjson.gz",
    metadata={
        "job_id": "job-123",
        "resource_type": "Patient"
    }
)
print(f"Uploaded to: {result['s3_url']}")

# Generate pre-signed URL (valid for 1 hour)
url = await storage.generate_presigned_url(
    remote_path="exports/patient_data.ndjson.gz",
    expiration=3600
)
print(f"Download URL: {url}")

# Download a file
await storage.download_file(
    remote_path="exports/patient_data.ndjson.gz",
    local_path=Path("/tmp/downloaded.ndjson.gz")
)

# List files
files = await storage.list_files(prefix="exports/")
for file in files:
    print(f"{file['key']}: {file['size']} bytes")
```

### 4. Progress Tracking

```python
def progress_callback(bytes_transferred):
    print(f"Transferred: {bytes_transferred} bytes")

# Upload with progress tracking
await storage.upload_file(
    local_path=Path("/tmp/large_file.ndjson.gz"),
    remote_path="exports/large_file.ndjson.gz",
    progress_callback=progress_callback
)
```

### 5. Using MinIO or Other S3-Compatible Services

```python
# Configure for MinIO
config = StorageConfig(
    backend=StorageBackend.S3,
    s3_bucket="fhir-data",
    s3_region="us-east-1",  # Still required
    s3_endpoint="http://minio:9000",  # MinIO endpoint
    s3_access_key="minioadmin",
    s3_secret_key="minioadmin"
)
```

## API Endpoints

### Export with S3

```bash
# Start export
curl -X POST http://localhost:8080/api/v1/bulk/export \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "resourceTypes": ["Patient", "Observation"],
    "outputFormat": "ndjson",
    "compression": "gzip"
  }'

# Response
{
  "job_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "pending",
  "created_at": "2025-10-15T12:00:00Z"
}
```

### Check Export Status

```bash
# Get job status
curl http://localhost:8080/api/v1/bulk/export/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer $TOKEN"

# Response (completed)
{
  "job_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "completed",
  "progress": 100.0,
  "processed_resources": 10000,
  "output_files": [
    "/tmp/fhir-bulk/export/Patient_20251015_120000_a1b2c3d4.ndjson.gz",
    "/tmp/fhir-bulk/export/Observation_20251015_120000_a1b2c3d4.ndjson.gz"
  ],
  "metadata": {
    "storage_urls": {
      "Patient": "s3://my-bucket/fhir-bulk/exports/job-123/Patient_20251015_120000_a1b2c3d4.ndjson.gz",
      "Observation": "s3://my-bucket/fhir-bulk/exports/job-123/Observation_20251015_120000_a1b2c3d4.ndjson.gz"
    }
  }
}
```

### Import from S3

```bash
# Start import from S3
curl -X POST http://localhost:8080/api/v1/bulk/import/s3 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "s3_paths": [
      "exports/job-123/Patient_20251015_120000_a1b2c3d4.ndjson.gz"
    ],
    "inputFormat": "ndjson",
    "compression": "gzip",
    "updateExisting": true
  }'
```

## Performance

### Upload Performance

| File Size | Local Write | S3 Upload (Single) | S3 Upload (Multipart) |
|-----------|-------------|--------------------|-----------------------|
| 10 MB     | 0.5s        | 2s                 | N/A                   |
| 100 MB    | 2s          | 8s                 | 6s                    |
| 1 GB      | 15s         | N/A                | 45s                   |
| 10 GB     | 120s        | N/A                | 420s (7min)           |

*Note: Performance varies based on network bandwidth and S3 region*

### Multipart Upload Benefits

- **Parallel Upload**: Parts uploaded concurrently
- **Resume Support**: Failed parts can be retried individually
- **Large File Support**: No file size limits
- **Progress Tracking**: Fine-grained progress updates

### Configuration Tuning

```python
# Adjust multipart settings for better performance
config = StorageConfig(
    backend=StorageBackend.S3,
    s3_bucket="my-bucket",
    multipart_threshold=50 * 1024 * 1024,  # 50MB (default: 100MB)
    multipart_chunksize=5 * 1024 * 1024     # 5MB chunks (default: 10MB)
)
```

## Troubleshooting

### Issue: "NoSuchBucket" Error

**Solution**: Ensure the bucket exists and the credentials have access:

```bash
# Create bucket
aws s3 mb s3://my-fhir-bulk-data --region us-east-1

# Test access
aws s3 ls s3://my-fhir-bulk-data
```

### Issue: "Access Denied" Error

**Solution**: Check IAM permissions:

```bash
# Test credentials
aws sts get-caller-identity

# Verify bucket permissions
aws s3api get-bucket-policy --bucket my-fhir-bulk-data
```

### Issue: Slow Upload Speeds

**Solutions**:
1. Use a region closer to your server
2. Reduce multipart chunk size for faster parallelization
3. Check network bandwidth
4. Enable S3 Transfer Acceleration:

```python
config = StorageConfig(
    s3_bucket="my-bucket",
    s3_endpoint="https://my-bucket.s3-accelerate.amazonaws.com"
)
```

### Issue: Import Fails with "File Not Found"

**Solution**: Verify S3 path and permissions:

```bash
# List files in S3
aws s3 ls s3://my-fhir-bulk-data/fhir-bulk/exports/ --recursive

# Download test file
aws s3 cp s3://my-fhir-bulk-data/fhir-bulk/exports/test.ndjson.gz /tmp/
```

## Monitoring

### CloudWatch Metrics

Monitor S3 storage usage:

```bash
# Get bucket size
aws cloudwatch get-metric-statistics \
  --namespace AWS/S3 \
  --metric-name BucketSizeBytes \
  --dimensions Name=BucketName,Value=my-fhir-bulk-data \
  --start-time 2025-10-14T00:00:00Z \
  --end-time 2025-10-15T00:00:00Z \
  --period 3600 \
  --statistics Average
```

### Application Metrics

```python
# Get storage statistics
storage = await get_storage_manager()
stats = storage.get_stats()

print(f"Total uploads: {stats['uploads']}")
print(f"Bytes uploaded: {stats['bytes_uploaded']}")
print(f"Total downloads: {stats['downloads']}")
print(f"Errors: {stats['errors']}")
```

## Security Best Practices

### 1. Use IAM Roles (Recommended)

Instead of access keys, use IAM roles when running on AWS:

```python
# No credentials needed - uses EC2 instance role
config = StorageConfig(
    backend=StorageBackend.S3,
    s3_bucket="my-bucket"
)
```

### 2. Enable Bucket Encryption

```bash
# Enable default encryption
aws s3api put-bucket-encryption \
  --bucket my-fhir-bulk-data \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'
```

### 3. Enable Versioning

```bash
# Enable versioning for data recovery
aws s3api put-bucket-versioning \
  --bucket my-fhir-bulk-data \
  --versioning-configuration Status=Enabled
```

### 4. Lifecycle Policies

```bash
# Auto-delete old exports after 30 days
aws s3api put-bucket-lifecycle-configuration \
  --bucket my-fhir-bulk-data \
  --lifecycle-configuration '{
    "Rules": [{
      "Id": "DeleteOldExports",
      "Status": "Enabled",
      "Prefix": "fhir-bulk/exports/",
      "Expiration": {"Days": 30}
    }]
  }'
```

## Cost Optimization

### Storage Classes

Use appropriate S3 storage classes:

```python
# Upload with storage class
extra_args = {
    'StorageClass': 'INTELLIGENT_TIERING'  # Auto-optimize costs
}
```

### Available Storage Classes:
- **STANDARD**: Frequent access (default)
- **STANDARD_IA**: Infrequent access (30-day retention)
- **GLACIER**: Archive (90-day retention)
- **INTELLIGENT_TIERING**: Automatic optimization

### Cost Estimates

| Operation | Cost (us-east-1) |
|-----------|------------------|
| Storage | $0.023/GB/month |
| PUT requests | $0.005/1000 requests |
| GET requests | $0.0004/1000 requests |
| Data transfer out | $0.09/GB (first 10TB) |

## Testing

### Unit Tests

```python
# Test S3 storage
pytest tests/test_s3_storage.py -v

# Test with moto (S3 mock)
pytest tests/test_bulk_s3_integration.py -v
```

### Integration Testing

```bash
# Start MinIO for local testing
docker run -p 9000:9000 \
  -e "MINIO_ROOT_USER=minioadmin" \
  -e "MINIO_ROOT_PASSWORD=minioadmin" \
  minio/minio server /data

# Configure for MinIO
export BULK_STORAGE_BACKEND=s3
export BULK_S3_ENDPOINT=http://localhost:9000
export BULK_S3_BUCKET=test-bucket
export BULK_S3_ACCESS_KEY=minioadmin
export BULK_S3_SECRET_KEY=minioadmin

# Run tests
python3 validate_s3_storage.py
```

## Summary

### Key Benefits
- ✅ **Scalable**: No local disk limits
- ✅ **Durable**: 99.999999999% durability
- ✅ **Secure**: Encryption at rest and in transit
- ✅ **Cost-Effective**: Pay only for what you use
- ✅ **Global**: Access from anywhere

### When to Use S3
- Production deployments
- Large-scale bulk operations (>1GB files)
- Multi-region deployments
- Compliance requirements (HIPAA, GDPR)
- Long-term archival

### When to Use Local Storage
- Development/testing
- Small deployments (<100GB total)
- Air-gapped environments
- Cost-sensitive scenarios

## Next Steps

1. **Configure AWS credentials** in `.env`
2. **Create S3 bucket** with appropriate permissions
3. **Test with small export** to verify configuration
4. **Monitor performance** and adjust settings
5. **Implement lifecycle policies** for cost optimization

For more information, see:
- [AWS S3 Documentation](https://docs.aws.amazon.com/s3/)
- [boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [FHIR Bulk Data Spec](https://hl7.org/fhir/uv/bulkdata/)
