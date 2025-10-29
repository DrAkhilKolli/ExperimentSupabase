"""
FHIR-MCP S3 Storage Integration Module

This module provides integration with Supabase Storage (S3 backend) for:
- File upload and management
- Keycloak-based access control
- FHIR DocumentReference resource management
- File indexing and metadata
"""

import os
import uuid
import mimetypes
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from pathlib import Path

import httpx
from loguru import logger
from fastapi import UploadFile, HTTPException

from . import config


class StorageService:
    """Service for managing files in Supabase Storage with S3 backend"""
    
    def __init__(self):
        self.supabase_url = os.getenv("SUPABASE_URL", "http://supabase-kong:8000")
        self.service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
        self.storage_url = f"{self.supabase_url}/storage/v1"
        self.rest_url = f"{self.supabase_url}/rest/v1"
        
        # Default buckets (application-based)
        self.buckets = {
            "fhir-server": "fhir-server",
            "fhir-mcp": "fhir-mcp",
            "frontend-app": "frontend-app",
            "ai-agent": "ai-agent"
        }
    
    async def upload_file(
        self,
        file: UploadFile,
        bucket: str,
        path: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        keycloak_user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Upload a file to Supabase Storage with metadata indexing
        
        Args:
            file: The file to upload
            bucket: Bucket name (e.g., 'fhir-documents')
            path: Optional custom path (auto-generated if not provided)
            metadata: Additional metadata (resource_type, resource_id, patient_id, etc.)
            user_id: Supabase user ID
            keycloak_user_id: Keycloak user ID for access control
            
        Returns:
            Dict with file info and metadata
        """
        try:
            # Generate path if not provided
            if not path:
                file_ext = Path(file.filename or "file").suffix
                path = f"{datetime.now().strftime('%Y/%m/%d')}/{uuid.uuid4()}{file_ext}"
            
            # Read file content
            file_content = await file.read()
            file_size = len(file_content)
            
            # Determine mime type
            mime_type = file.content_type or mimetypes.guess_type(file.filename or "")[0] or "application/octet-stream"
            
            # Upload to Supabase Storage
            async with httpx.AsyncClient() as client:
                upload_response = await client.post(
                    f"{self.storage_url}/object/{bucket}/{path}",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "Content-Type": mime_type,
                        "x-upsert": "true"
                    },
                    content=file_content,
                    timeout=60.0
                )
                
                if upload_response.status_code not in [200, 201]:
                    logger.error(f"Failed to upload file: {upload_response.text}")
                    raise HTTPException(
                        status_code=upload_response.status_code,
                        detail=f"Failed to upload file: {upload_response.text}"
                    )
                
                upload_data = upload_response.json()
                
                # Index file metadata in database
                metadata_record = await self._create_file_metadata(
                    bucket_id=bucket,
                    file_path=path,
                    file_name=file.filename or path.split("/")[-1],
                    mime_type=mime_type,
                    file_size=file_size,
                    metadata=metadata or {},
                    owner_id=user_id,
                    keycloak_user_id=keycloak_user_id
                )
                
                # Log access
                if metadata_record:
                    await self._log_file_access(
                        metadata_record["id"],
                        "upload"
                    )
                
                return {
                    "bucket": bucket,
                    "path": path,
                    "name": file.filename,
                    "size": file_size,
                    "mime_type": mime_type,
                    "metadata": metadata_record,
                    "url": f"{self.storage_url}/object/public/{bucket}/{path}",
                    "uploaded_at": datetime.now(timezone.utc).isoformat()
                }
                
        except Exception as e:
            logger.exception(f"Error uploading file: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")
    
    async def download_file(
        self,
        bucket: str,
        path: str,
        user_id: Optional[str] = None
    ) -> bytes:
        """
        Download a file from Supabase Storage with access control
        
        Args:
            bucket: Bucket name
            path: File path
            user_id: User ID for access control
            
        Returns:
            File content as bytes
        """
        try:
            # Check access
            has_access = await self._check_file_access(bucket, path, user_id)
            if not has_access:
                raise HTTPException(status_code=403, detail="Access denied")
            
            # Download file
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.storage_url}/object/{bucket}/{path}",
                    headers={
                        "Authorization": f"Bearer {self.service_key}"
                    },
                    timeout=60.0
                )
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Failed to download file: {response.text}"
                    )
                
                # Log access
                metadata = await self._get_file_metadata(bucket, path)
                if metadata:
                    await self._log_file_access(metadata["id"], "download")
                
                return response.content
                
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Error downloading file: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to download file: {str(e)}")
    
    async def delete_file(
        self,
        bucket: str,
        path: str,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Delete a file from Supabase Storage
        
        Args:
            bucket: Bucket name
            path: File path
            user_id: User ID for authorization
            
        Returns:
            Deletion result
        """
        try:
            # Check ownership
            metadata = await self._get_file_metadata(bucket, path)
            if not metadata or (user_id and metadata.get("owner_id") != user_id):
                raise HTTPException(status_code=403, detail="Access denied")
            
            # Log before deletion
            if metadata:
                await self._log_file_access(metadata["id"], "delete")
            
            # Delete from storage
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.storage_url}/object/{bucket}/{path}",
                    headers={
                        "Authorization": f"Bearer {self.service_key}"
                    }
                )
                
                if response.status_code not in [200, 204]:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Failed to delete file: {response.text}"
                    )
                
                # Delete metadata
                await self._delete_file_metadata(bucket, path)
                
                return {
                    "bucket": bucket,
                    "path": path,
                    "deleted": True,
                    "deleted_at": datetime.now(timezone.utc).isoformat()
                }
                
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Error deleting file: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")
    
    async def list_files(
        self,
        bucket: str,
        prefix: Optional[str] = None,
        patient_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        List files with filtering
        
        Args:
            bucket: Bucket name
            prefix: Path prefix filter
            patient_id: Filter by patient ID
            resource_type: Filter by FHIR resource type
            user_id: User ID for access control
            
        Returns:
            List of file metadata
        """
        try:
            # Build query
            query_params = []
            
            if patient_id:
                query_params.append(f"patient_id=eq.{patient_id}")
            if resource_type:
                query_params.append(f"resource_type=eq.{resource_type}")
            if bucket:
                query_params.append(f"bucket_id=eq.{bucket}")
            
            query_string = "&".join(query_params) if query_params else ""
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.rest_url}/file_metadata?{query_string}&order=created_at.desc",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "apikey": self.service_key
                    }
                )
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Failed to list files: {response.text}"
                    )
                
                files = response.json()
                
                # Add download URLs
                for file in files:
                    file["url"] = f"{self.storage_url}/object/{file['bucket_id']}/{file['file_path']}"
                
                return files
                
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Error listing files: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to list files: {str(e)}")
    
    async def get_file_url(
        self,
        bucket: str,
        path: str,
        expires_in: int = 3600
    ) -> str:
        """
        Generate a signed URL for temporary file access
        
        Args:
            bucket: Bucket name
            path: File path
            expires_in: URL expiration in seconds
            
        Returns:
            Signed URL
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.storage_url}/object/sign/{bucket}/{path}",
                    headers={
                        "Authorization": f"Bearer {self.service_key}"
                    },
                    json={"expiresIn": expires_in}
                )
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Failed to generate signed URL: {response.text}"
                    )
                
                data = response.json()
                signed_path = data.get("signedURL", "")
                
                return f"{self.supabase_url}{signed_path}"
                
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Error generating signed URL: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to generate URL: {str(e)}")
    
    # Private helper methods
    
    async def _create_file_metadata(
        self,
        bucket_id: str,
        file_path: str,
        file_name: str,
        mime_type: str,
        file_size: int,
        metadata: Dict[str, Any],
        owner_id: Optional[str],
        keycloak_user_id: Optional[str]
    ) -> Optional[Dict[str, Any]]:
        """Create file metadata record in database"""
        try:
            record = {
                "bucket_id": bucket_id,
                "file_path": file_path,
                "file_name": file_name,
                "mime_type": mime_type,
                "file_size": file_size,
                "owner_id": owner_id,
                "keycloak_user_id": keycloak_user_id,
                "resource_type": metadata.get("resource_type"),
                "resource_id": metadata.get("resource_id"),
                "patient_id": metadata.get("patient_id"),
                "encounter_id": metadata.get("encounter_id"),
                "access_level": metadata.get("access_level", "private"),
                "tags": metadata.get("tags", []),
                "description": metadata.get("description")
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.rest_url}/file_metadata",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "apikey": self.service_key,
                        "Content-Type": "application/json",
                        "Prefer": "return=representation"
                    },
                    json=record
                )
                
                if response.status_code in [200, 201]:
                    return response.json()[0] if isinstance(response.json(), list) else response.json()
                else:
                    logger.error(f"Failed to create metadata: {response.text}")
                    return None
                    
        except Exception as e:
            logger.exception(f"Error creating file metadata: {e}")
            return None
    
    async def _get_file_metadata(self, bucket: str, path: str) -> Optional[Dict[str, Any]]:
        """Get file metadata from database"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.rest_url}/file_metadata?bucket_id=eq.{bucket}&file_path=eq.{path}",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "apikey": self.service_key
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data[0] if data else None
                return None
                
        except Exception as e:
            logger.exception(f"Error getting file metadata: {e}")
            return None
    
    async def _delete_file_metadata(self, bucket: str, path: str) -> bool:
        """Delete file metadata from database"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.rest_url}/file_metadata?bucket_id=eq.{bucket}&file_path=eq.{path}",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "apikey": self.service_key
                    }
                )
                
                return response.status_code in [200, 204]
                
        except Exception as e:
            logger.exception(f"Error deleting file metadata: {e}")
            return False
    
    async def _check_file_access(self, bucket: str, path: str, user_id: Optional[str]) -> bool:
        """Check if user has access to file"""
        try:
            metadata = await self._get_file_metadata(bucket, path)
            if not metadata:
                return False
            
            # Check access level
            if metadata.get("access_level") == "public":
                return True
            
            if not user_id:
                return False
            
            # Check ownership
            if metadata.get("owner_id") == user_id:
                return True
            
            # Check organization access
            if metadata.get("access_level") == "organization":
                # TODO: Verify user is in same organization via Keycloak
                return True
            
            return False
            
        except Exception as e:
            logger.exception(f"Error checking file access: {e}")
            return False
    
    async def _log_file_access(self, file_metadata_id: str, action: str) -> None:
        """Log file access event"""
        try:
            log_entry = {
                "file_metadata_id": file_metadata_id,
                "action": action,
                "accessed_at": datetime.now(timezone.utc).isoformat()
            }
            
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"{self.rest_url}/file_access_log",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "apikey": self.service_key,
                        "Content-Type": "application/json"
                    },
                    json=log_entry
                )
                
        except Exception as e:
            logger.exception(f"Error logging file access: {e}")
    
    async def share_file(
        self,
        file_metadata_id: str,
        shared_with_keycloak_user_id: Optional[str] = None,
        shared_with_user_id: Optional[str] = None,
        shared_with_email: Optional[str] = None,
        can_read: bool = True,
        can_write: bool = False,
        can_delete: bool = False,
        can_share: bool = False,
        expires_at: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Share a file with specific permissions
        
        Args:
            file_metadata_id: UUID of the file metadata
            shared_with_keycloak_user_id: Keycloak user ID to share with
            shared_with_user_id: Supabase user ID to share with
            shared_with_email: Email to share with
            can_read: Read permission
            can_write: Write permission
            can_delete: Delete permission
            can_share: Share permission
            expires_at: Optional expiration timestamp
            
        Returns:
            Share record
        """
        try:
            # Call the share_file function
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.rest_url}/rpc/share_file",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "apikey": self.service_key,
                        "Content-Type": "application/json"
                    },
                    json={
                        "p_file_metadata_id": file_metadata_id,
                        "p_shared_with_keycloak_user_id": shared_with_keycloak_user_id,
                        "p_shared_with_user_id": shared_with_user_id,
                        "p_shared_with_email": shared_with_email,
                        "p_can_read": can_read,
                        "p_can_write": can_write,
                        "p_can_delete": can_delete,
                        "p_can_share": can_share,
                        "p_expires_at": expires_at
                    },
                    timeout=30.0
                )
                
                if response.status_code not in [200, 201]:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Failed to share file: {response.text}"
                    )
                
                return response.json()
                
        except Exception as e:
            logger.exception(f"Error sharing file: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to share file: {str(e)}")
    
    async def revoke_share(self, share_id: str) -> None:
        """
        Revoke a file share
        
        Args:
            share_id: UUID of the file share
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.rest_url}/rpc/revoke_file_share",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "apikey": self.service_key,
                        "Content-Type": "application/json"
                    },
                    json={"p_share_id": share_id},
                    timeout=30.0
                )
                
                if response.status_code not in [200, 201, 204]:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Failed to revoke share: {response.text}"
                    )
                    
        except Exception as e:
            logger.exception(f"Error revoking share: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to revoke share: {str(e)}")
    
    async def get_file_shares(self, file_metadata_id: str) -> List[Dict[str, Any]]:
        """
        Get all shares for a file
        
        Args:
            file_metadata_id: UUID of the file metadata
            
        Returns:
            List of file shares
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.rest_url}/rpc/get_file_shares",
                    headers={
                        "Authorization": f"Bearer {self.service_key}",
                        "apikey": self.service_key,
                        "Content-Type": "application/json"
                    },
                    json={"p_file_metadata_id": file_metadata_id},
                    timeout=30.0
                )
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Failed to get file shares: {response.text}"
                    )
                
                return response.json()
                
        except Exception as e:
            logger.exception(f"Error getting file shares: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to get file shares: {str(e)}")


# Global storage service instance
storage_service = StorageService()
