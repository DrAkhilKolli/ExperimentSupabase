"""
S3 Storage Backend for Bulk Operations.

This module provides S3 storage support for bulk data operations with:
- Async S3 uploads/downloads using aioboto3
- Multipart upload for large files
- Pre-signed URL generation
- Storage backend abstraction
- Progress tracking
- Retry logic
"""

import asyncio
import io
import os
from typing import Dict, Any, List, Optional, BinaryIO, AsyncIterator
from pathlib import Path
from datetime import datetime, timedelta
from enum import Enum
from loguru import logger

try:
    import aioboto3
    from botocore.exceptions import ClientError, BotoCoreError
    S3_AVAILABLE = True
except ImportError:
    S3_AVAILABLE = False
    logger.warning("aioboto3 not available. S3 storage will not be available.")


class StorageBackend(str, Enum):
    """Storage backend types."""
    LOCAL = "local"
    S3 = "s3"
    AZURE = "azure"  # Future support
    GCS = "gcs"      # Future support


class StorageConfig:
    """Configuration for storage backends."""
    
    def __init__(
        self,
        backend: StorageBackend = StorageBackend.LOCAL,
        # S3 Configuration
        s3_bucket: Optional[str] = None,
        s3_region: Optional[str] = None,
        s3_access_key: Optional[str] = None,
        s3_secret_key: Optional[str] = None,
        s3_endpoint: Optional[str] = None,  # For S3-compatible services
        s3_prefix: str = "fhir-bulk/",
        # Local Configuration
        local_path: Optional[Path] = None,
        # Common
        enable_encryption: bool = True,
        multipart_threshold: int = 100 * 1024 * 1024,  # 100MB
        multipart_chunksize: int = 10 * 1024 * 1024,   # 10MB
    ):
        self.backend = backend
        self.s3_bucket = s3_bucket
        self.s3_region = s3_region or os.getenv("AWS_DEFAULT_REGION", "us-east-1")
        self.s3_access_key = s3_access_key or os.getenv("AWS_ACCESS_KEY_ID")
        self.s3_secret_key = s3_secret_key or os.getenv("AWS_SECRET_ACCESS_KEY")
        self.s3_endpoint = s3_endpoint
        self.s3_prefix = s3_prefix
        self.local_path = local_path or Path("/tmp/fhir-bulk")
        self.enable_encryption = enable_encryption
        self.multipart_threshold = multipart_threshold
        self.multipart_chunksize = multipart_chunksize
    
    @classmethod
    def from_env(cls) -> "StorageConfig":
        """Create configuration from environment variables."""
        backend_str = os.getenv("BULK_STORAGE_BACKEND", "local").lower()
        backend = StorageBackend(backend_str)
        
        return cls(
            backend=backend,
            s3_bucket=os.getenv("BULK_S3_BUCKET"),
            s3_region=os.getenv("BULK_S3_REGION"),
            s3_access_key=os.getenv("BULK_S3_ACCESS_KEY"),
            s3_secret_key=os.getenv("BULK_S3_SECRET_KEY"),
            s3_endpoint=os.getenv("BULK_S3_ENDPOINT"),
            s3_prefix=os.getenv("BULK_S3_PREFIX", "fhir-bulk/"),
            local_path=Path(os.getenv("BULK_LOCAL_PATH", "/tmp/fhir-bulk")),
            enable_encryption=os.getenv("BULK_ENABLE_ENCRYPTION", "true").lower() == "true",
        )


class S3Storage:
    """
    S3 storage backend with async operations.
    
    Features:
    - Async upload/download with aioboto3
    - Multipart upload for large files
    - Pre-signed URLs for direct access
    - Server-side encryption
    - Progress callbacks
    """
    
    def __init__(self, config: StorageConfig):
        """Initialize S3 storage."""
        if not S3_AVAILABLE:
            raise ImportError("aioboto3 is required for S3 storage. Install with: pip install aioboto3")
        
        if not config.s3_bucket:
            raise ValueError("S3 bucket name is required")
        
        self.config = config
        self.session = aioboto3.Session(
            aws_access_key_id=config.s3_access_key,
            aws_secret_access_key=config.s3_secret_key,
            region_name=config.s3_region
        )
        
        # Statistics
        self._stats = {
            "uploads": 0,
            "downloads": 0,
            "bytes_uploaded": 0,
            "bytes_downloaded": 0,
            "errors": 0
        }
    
    def _get_s3_key(self, file_path: str) -> str:
        """Generate S3 key from file path."""
        # Remove leading slashes and combine with prefix
        clean_path = file_path.lstrip("/")
        return f"{self.config.s3_prefix}{clean_path}"
    
    async def upload_file(
        self,
        local_path: Path,
        remote_path: str,
        metadata: Optional[Dict[str, str]] = None,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Upload a file to S3.
        
        Args:
            local_path: Local file path
            remote_path: Remote path (will be prefixed)
            metadata: Optional metadata to attach
            progress_callback: Optional callback(bytes_transferred)
            
        Returns:
            Upload result with S3 URL and metadata
        """
        s3_key = self._get_s3_key(remote_path)
        file_size = local_path.stat().st_size
        
        logger.info(f"Uploading {local_path} to s3://{self.config.s3_bucket}/{s3_key} ({file_size} bytes)")
        
        try:
            async with self.session.client(
                's3',
                endpoint_url=self.config.s3_endpoint
            ) as s3_client:
                # Prepare upload parameters
                extra_args = {}
                
                if self.config.enable_encryption:
                    extra_args['ServerSideEncryption'] = 'AES256'
                
                if metadata:
                    extra_args['Metadata'] = metadata
                
                # For large files, use multipart upload
                if file_size > self.config.multipart_threshold:
                    await self._multipart_upload(
                        s3_client,
                        local_path,
                        s3_key,
                        extra_args,
                        progress_callback
                    )
                else:
                    # Simple upload for small files
                    with open(local_path, 'rb') as f:
                        await s3_client.put_object(
                            Bucket=self.config.s3_bucket,
                            Key=s3_key,
                            Body=f,
                            **extra_args
                        )
                
                # Update stats
                self._stats["uploads"] += 1
                self._stats["bytes_uploaded"] += file_size
                
                # Get S3 URL
                s3_url = f"s3://{self.config.s3_bucket}/{s3_key}"
                if self.config.s3_endpoint:
                    s3_url = f"{self.config.s3_endpoint}/{self.config.s3_bucket}/{s3_key}"
                
                logger.info(f"Upload complete: {s3_url}")
                
                return {
                    "success": True,
                    "s3_url": s3_url,
                    "bucket": self.config.s3_bucket,
                    "key": s3_key,
                    "size": file_size,
                    "uploaded_at": datetime.now().isoformat()
                }
                
        except (ClientError, BotoCoreError) as e:
            self._stats["errors"] += 1
            logger.error(f"S3 upload failed: {e}")
            raise Exception(f"Failed to upload to S3: {str(e)}")
    
    async def _multipart_upload(
        self,
        s3_client,
        local_path: Path,
        s3_key: str,
        extra_args: Dict[str, Any],
        progress_callback: Optional[callable] = None
    ):
        """Perform multipart upload for large files."""
        # Initiate multipart upload
        response = await s3_client.create_multipart_upload(
            Bucket=self.config.s3_bucket,
            Key=s3_key,
            **extra_args
        )
        upload_id = response['UploadId']
        
        try:
            parts = []
            part_number = 1
            bytes_uploaded = 0
            
            with open(local_path, 'rb') as f:
                while True:
                    # Read chunk
                    chunk = f.read(self.config.multipart_chunksize)
                    if not chunk:
                        break
                    
                    # Upload part
                    response = await s3_client.upload_part(
                        Bucket=self.config.s3_bucket,
                        Key=s3_key,
                        PartNumber=part_number,
                        UploadId=upload_id,
                        Body=chunk
                    )
                    
                    parts.append({
                        'PartNumber': part_number,
                        'ETag': response['ETag']
                    })
                    
                    bytes_uploaded += len(chunk)
                    part_number += 1
                    
                    # Progress callback
                    if progress_callback:
                        progress_callback(bytes_uploaded)
                    
                    logger.debug(f"Uploaded part {part_number-1}, {bytes_uploaded} bytes total")
            
            # Complete multipart upload
            await s3_client.complete_multipart_upload(
                Bucket=self.config.s3_bucket,
                Key=s3_key,
                UploadId=upload_id,
                MultipartUpload={'Parts': parts}
            )
            
            logger.info(f"Multipart upload completed: {len(parts)} parts")
            
        except Exception as e:
            # Abort multipart upload on error
            logger.error(f"Multipart upload failed, aborting: {e}")
            await s3_client.abort_multipart_upload(
                Bucket=self.config.s3_bucket,
                Key=s3_key,
                UploadId=upload_id
            )
            raise
    
    async def download_file(
        self,
        remote_path: str,
        local_path: Path,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Download a file from S3.
        
        Args:
            remote_path: Remote path
            local_path: Local destination path
            progress_callback: Optional callback(bytes_transferred)
            
        Returns:
            Download result
        """
        s3_key = self._get_s3_key(remote_path)
        
        logger.info(f"Downloading s3://{self.config.s3_bucket}/{s3_key} to {local_path}")
        
        try:
            # Ensure local directory exists
            local_path.parent.mkdir(parents=True, exist_ok=True)
            
            async with self.session.client(
                's3',
                endpoint_url=self.config.s3_endpoint
            ) as s3_client:
                # Get object metadata first
                head_response = await s3_client.head_object(
                    Bucket=self.config.s3_bucket,
                    Key=s3_key
                )
                file_size = head_response['ContentLength']
                
                # Download file
                response = await s3_client.get_object(
                    Bucket=self.config.s3_bucket,
                    Key=s3_key
                )
                
                bytes_downloaded = 0
                with open(local_path, 'wb') as f:
                    async for chunk in response['Body'].iter_chunks():
                        f.write(chunk)
                        bytes_downloaded += len(chunk)
                        
                        if progress_callback:
                            progress_callback(bytes_downloaded)
                
                # Update stats
                self._stats["downloads"] += 1
                self._stats["bytes_downloaded"] += file_size
                
                logger.info(f"Download complete: {local_path} ({file_size} bytes)")
                
                return {
                    "success": True,
                    "local_path": str(local_path),
                    "size": file_size,
                    "downloaded_at": datetime.now().isoformat()
                }
                
        except (ClientError, BotoCoreError) as e:
            self._stats["errors"] += 1
            logger.error(f"S3 download failed: {e}")
            raise Exception(f"Failed to download from S3: {str(e)}")
    
    async def generate_presigned_url(
        self,
        remote_path: str,
        expiration: int = 3600,
        operation: str = "get_object"
    ) -> str:
        """
        Generate a pre-signed URL for direct access.
        
        Args:
            remote_path: Remote path
            expiration: URL expiration in seconds (default 1 hour)
            operation: S3 operation (get_object, put_object)
            
        Returns:
            Pre-signed URL
        """
        s3_key = self._get_s3_key(remote_path)
        
        try:
            async with self.session.client(
                's3',
                endpoint_url=self.config.s3_endpoint
            ) as s3_client:
                url = await s3_client.generate_presigned_url(
                    operation,
                    Params={
                        'Bucket': self.config.s3_bucket,
                        'Key': s3_key
                    },
                    ExpiresIn=expiration
                )
                
                logger.info(f"Generated pre-signed URL for {s3_key} (expires in {expiration}s)")
                return url
                
        except (ClientError, BotoCoreError) as e:
            logger.error(f"Failed to generate pre-signed URL: {e}")
            raise Exception(f"Failed to generate pre-signed URL: {str(e)}")
    
    async def list_files(
        self,
        prefix: Optional[str] = None,
        max_keys: int = 1000
    ) -> List[Dict[str, Any]]:
        """
        List files in S3 bucket.
        
        Args:
            prefix: Optional prefix filter
            max_keys: Maximum number of keys to return
            
        Returns:
            List of file metadata
        """
        s3_prefix = self.config.s3_prefix
        if prefix:
            s3_prefix = f"{s3_prefix}{prefix}"
        
        try:
            async with self.session.client(
                's3',
                endpoint_url=self.config.s3_endpoint
            ) as s3_client:
                response = await s3_client.list_objects_v2(
                    Bucket=self.config.s3_bucket,
                    Prefix=s3_prefix,
                    MaxKeys=max_keys
                )
                
                files = []
                for obj in response.get('Contents', []):
                    files.append({
                        "key": obj['Key'],
                        "size": obj['Size'],
                        "last_modified": obj['LastModified'].isoformat(),
                        "etag": obj['ETag']
                    })
                
                logger.info(f"Listed {len(files)} files with prefix {s3_prefix}")
                return files
                
        except (ClientError, BotoCoreError) as e:
            logger.error(f"Failed to list S3 files: {e}")
            raise Exception(f"Failed to list S3 files: {str(e)}")
    
    async def delete_file(self, remote_path: str) -> Dict[str, Any]:
        """
        Delete a file from S3.
        
        Args:
            remote_path: Remote path
            
        Returns:
            Deletion result
        """
        s3_key = self._get_s3_key(remote_path)
        
        try:
            async with self.session.client(
                's3',
                endpoint_url=self.config.s3_endpoint
            ) as s3_client:
                await s3_client.delete_object(
                    Bucket=self.config.s3_bucket,
                    Key=s3_key
                )
                
                logger.info(f"Deleted s3://{self.config.s3_bucket}/{s3_key}")
                
                return {
                    "success": True,
                    "deleted_at": datetime.now().isoformat()
                }
                
        except (ClientError, BotoCoreError) as e:
            logger.error(f"Failed to delete S3 file: {e}")
            raise Exception(f"Failed to delete S3 file: {str(e)}")
    
    async def check_bucket_exists(self) -> bool:
        """Check if the configured bucket exists."""
        try:
            async with self.session.client(
                's3',
                endpoint_url=self.config.s3_endpoint
            ) as s3_client:
                await s3_client.head_bucket(Bucket=self.config.s3_bucket)
                return True
        except (ClientError, BotoCoreError):
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics."""
        return {
            **self._stats,
            "backend": "s3",
            "bucket": self.config.s3_bucket,
            "region": self.config.s3_region
        }


class LocalStorage:
    """Local filesystem storage backend."""
    
    def __init__(self, config: StorageConfig):
        """Initialize local storage."""
        self.config = config
        self.base_path = config.local_path
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self._stats = {
            "uploads": 0,
            "downloads": 0,
            "bytes_uploaded": 0,
            "bytes_downloaded": 0,
            "errors": 0
        }
    
    def _get_full_path(self, file_path: str) -> Path:
        """Get full local path."""
        clean_path = file_path.lstrip("/")
        return self.base_path / clean_path
    
    async def upload_file(
        self,
        local_path: Path,
        remote_path: str,
        metadata: Optional[Dict[str, str]] = None,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """Copy file to storage location."""
        dest_path = self._get_full_path(remote_path)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_size = local_path.stat().st_size
        
        # Copy file
        import shutil
        shutil.copy2(local_path, dest_path)
        
        self._stats["uploads"] += 1
        self._stats["bytes_uploaded"] += file_size
        
        return {
            "success": True,
            "local_path": str(dest_path),
            "size": file_size,
            "uploaded_at": datetime.now().isoformat()
        }
    
    async def download_file(
        self,
        remote_path: str,
        local_path: Path,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """Copy file from storage location."""
        source_path = self._get_full_path(remote_path)
        local_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_size = source_path.stat().st_size
        
        # Copy file
        import shutil
        shutil.copy2(source_path, local_path)
        
        self._stats["downloads"] += 1
        self._stats["bytes_downloaded"] += file_size
        
        return {
            "success": True,
            "local_path": str(local_path),
            "size": file_size,
            "downloaded_at": datetime.now().isoformat()
        }
    
    async def list_files(
        self,
        prefix: Optional[str] = None,
        max_keys: int = 1000
    ) -> List[Dict[str, Any]]:
        """List files in local storage."""
        search_path = self.base_path
        if prefix:
            search_path = self.base_path / prefix
        
        files = []
        if search_path.exists():
            for file_path in search_path.rglob("*"):
                if file_path.is_file():
                    stat = file_path.stat()
                    files.append({
                        "key": str(file_path.relative_to(self.base_path)),
                        "size": stat.st_size,
                        "last_modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
                    })
                    if len(files) >= max_keys:
                        break
        
        return files
    
    async def delete_file(self, remote_path: str) -> Dict[str, Any]:
        """Delete file from local storage."""
        file_path = self._get_full_path(remote_path)
        if file_path.exists():
            file_path.unlink()
        
        return {
            "success": True,
            "deleted_at": datetime.now().isoformat()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics."""
        return {
            **self._stats,
            "backend": "local",
            "base_path": str(self.base_path)
        }


class StorageManager:
    """
    Unified storage manager supporting multiple backends.
    
    Provides a consistent interface regardless of storage backend.
    """
    
    def __init__(self, config: Optional[StorageConfig] = None):
        """Initialize storage manager."""
        self.config = config or StorageConfig.from_env()
        self.backend = self._create_backend()
        
        logger.info(f"Initialized storage manager with backend: {self.config.backend}")
    
    def _create_backend(self):
        """Create appropriate storage backend."""
        if self.config.backend == StorageBackend.S3:
            return S3Storage(self.config)
        elif self.config.backend == StorageBackend.LOCAL:
            return LocalStorage(self.config)
        else:
            raise ValueError(f"Unsupported storage backend: {self.config.backend}")
    
    async def upload_file(
        self,
        local_path: Path,
        remote_path: str,
        metadata: Optional[Dict[str, str]] = None,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """Upload file to storage."""
        return await self.backend.upload_file(local_path, remote_path, metadata, progress_callback)
    
    async def download_file(
        self,
        remote_path: str,
        local_path: Path,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """Download file from storage."""
        return await self.backend.download_file(remote_path, local_path, progress_callback)
    
    async def list_files(
        self,
        prefix: Optional[str] = None,
        max_keys: int = 1000
    ) -> List[Dict[str, Any]]:
        """List files in storage."""
        return await self.backend.list_files(prefix, max_keys)
    
    async def delete_file(self, remote_path: str) -> Dict[str, Any]:
        """Delete file from storage."""
        return await self.backend.delete_file(remote_path)
    
    async def generate_presigned_url(
        self,
        remote_path: str,
        expiration: int = 3600
    ) -> Optional[str]:
        """Generate pre-signed URL (S3 only)."""
        if isinstance(self.backend, S3Storage):
            return await self.backend.generate_presigned_url(remote_path, expiration)
        return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics."""
        return self.backend.get_stats()


# Global storage manager instance
_storage_manager: Optional[StorageManager] = None


async def get_storage_manager(config: Optional[StorageConfig] = None) -> StorageManager:
    """Get or create global storage manager instance."""
    global _storage_manager
    
    if _storage_manager is None:
        _storage_manager = StorageManager(config)
    
    return _storage_manager
