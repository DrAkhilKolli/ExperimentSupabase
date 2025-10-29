"""
Storage API Router for FHIR-MCP Server

Provides endpoints for file upload, download, and management with Keycloak-based access control
"""

from typing import Optional, List
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Query, Header
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel
import io

from loguru import logger

from ..auth import verify_token
from ..storage_service import storage_service


router = APIRouter(prefix="/storage", tags=["Storage"])


class FileMetadata(BaseModel):
    """File metadata model"""
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    patient_id: Optional[str] = None
    encounter_id: Optional[str] = None
    access_level: str = "private"
    tags: List[str] = []
    description: Optional[str] = None


class FileUploadResponse(BaseModel):
    """File upload response"""
    bucket: str
    path: str
    name: Optional[str]
    size: int
    mime_type: str
    url: str
    uploaded_at: str


class FileInfo(BaseModel):
    """File information"""
    id: str
    bucket_id: str
    file_path: str
    file_name: str
    mime_type: str
    file_size: int
    resource_type: Optional[str]
    resource_id: Optional[str]
    patient_id: Optional[str]
    tags: List[str]
    description: Optional[str]
    created_at: str
    url: str


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    bucket: str = Query(..., description="Bucket name (fhir-documents, patient-attachments, clinical-images, reports)"),
    path: Optional[str] = Query(None, description="Optional custom path"),
    resource_type: Optional[str] = Query(None, description="FHIR resource type"),
    resource_id: Optional[str] = Query(None, description="FHIR resource ID"),
    patient_id: Optional[str] = Query(None, description="Patient ID"),
    encounter_id: Optional[str] = Query(None, description="Encounter ID"),
    access_level: str = Query("private", description="Access level: private, shared, organization, public"),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    description: Optional[str] = Query(None, description="File description"),
    token_data: dict = Depends(verify_token)
):
    """
    Upload a file to Supabase Storage with metadata indexing
    
    Requires authentication via Keycloak JWT token
    """
    try:
        # Parse tags
        tag_list = [t.strip() for t in tags.split(",")] if tags else []
        
        # Prepare metadata
        metadata = {
            "resource_type": resource_type,
            "resource_id": resource_id,
            "patient_id": patient_id,
            "encounter_id": encounter_id,
            "access_level": access_level,
            "tags": tag_list,
            "description": description
        }
        
        # Get user info from token
        user_id = token_data.get("sub")
        keycloak_user_id = token_data.get("sub")
        
        # Upload file
        result = await storage_service.upload_file(
            file=file,
            bucket=bucket,
            path=path,
            metadata=metadata,
            user_id=user_id,
            keycloak_user_id=keycloak_user_id
        )
        
        return FileUploadResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in upload endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{bucket}/{path:path}")
async def download_file(
    bucket: str,
    path: str,
    token_data: dict = Depends(verify_token)
):
    """
    Download a file from Supabase Storage
    
    Requires authentication and appropriate access permissions
    """
    try:
        user_id = token_data.get("sub")
        
        # Download file
        file_content = await storage_service.download_file(
            bucket=bucket,
            path=path,
            user_id=user_id
        )
        
        # Get metadata for content type
        metadata = await storage_service._get_file_metadata(bucket, path)
        content_type = metadata.get("mime_type", "application/octet-stream") if metadata else "application/octet-stream"
        file_name = metadata.get("file_name", path.split("/")[-1]) if metadata else path.split("/")[-1]
        
        # Return file as streaming response
        return StreamingResponse(
            io.BytesIO(file_content),
            media_type=content_type,
            headers={
                "Content-Disposition": f'attachment; filename="{file_name}"'
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in download endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{bucket}/{path:path}")
async def delete_file(
    bucket: str,
    path: str,
    token_data: dict = Depends(verify_token)
):
    """
    Delete a file from Supabase Storage
    
    Requires authentication and file ownership
    """
    try:
        user_id = token_data.get("sub")
        
        result = await storage_service.delete_file(
            bucket=bucket,
            path=path,
            user_id=user_id
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in delete endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list", response_model=List[FileInfo])
async def list_files(
    bucket: Optional[str] = Query(None, description="Bucket name filter"),
    patient_id: Optional[str] = Query(None, description="Patient ID filter"),
    resource_type: Optional[str] = Query(None, description="FHIR resource type filter"),
    token_data: dict = Depends(verify_token)
):
    """
    List files with optional filtering
    
    Returns files accessible to the authenticated user
    """
    try:
        user_id = token_data.get("sub")
        
        files = await storage_service.list_files(
            bucket=bucket,
            patient_id=patient_id,
            resource_type=resource_type,
            user_id=user_id
        )
        
        return files
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error in list endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/url/{bucket}/{path:path}")
async def get_signed_url(
    bucket: str,
    path: str,
    expires_in: int = Query(3600, description="URL expiration in seconds"),
    token_data: dict = Depends(verify_token)
):
    """
    Generate a signed URL for temporary file access
    
    Useful for embedding images or documents in web pages
    """
    try:
        user_id = token_data.get("sub")
        
        # Check access
        has_access = await storage_service._check_file_access(bucket, path, user_id)
        if not has_access:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Generate signed URL
        signed_url = await storage_service.get_file_url(
            bucket=bucket,
            path=path,
            expires_in=expires_in
        )
        
        return {
            "url": signed_url,
            "expires_in": expires_in
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error generating signed URL: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/patient/{patient_id}", response_model=List[FileInfo])
async def search_files_by_patient(
    patient_id: str,
    token_data: dict = Depends(verify_token)
):
    """
    Search files by patient ID
    
    Returns all files associated with the specified patient
    """
    try:
        files = await storage_service.list_files(
            bucket=None,
            patient_id=patient_id,
            resource_type=None,
            user_id=token_data.get("sub")
        )
        
        return files
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error searching files by patient: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metadata/{bucket}/{path:path}")
async def get_file_metadata(
    bucket: str,
    path: str,
    token_data: dict = Depends(verify_token)
):
    """
    Get file metadata without downloading the file
    """
    try:
        user_id = token_data.get("sub")
        
        # Check access
        has_access = await storage_service._check_file_access(bucket, path, user_id)
        if not has_access:
            raise HTTPException(status_code=403, detail="Access denied")
        
        metadata = await storage_service._get_file_metadata(bucket, path)
        if not metadata:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Add download URL
        metadata["url"] = f"{storage_service.storage_url}/object/{bucket}/{path}"
        
        return metadata
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error getting file metadata: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class FileShareRequest(BaseModel):
    """File share request"""
    file_metadata_id: str
    shared_with_keycloak_user_id: Optional[str] = None
    shared_with_user_id: Optional[str] = None
    shared_with_email: Optional[str] = None
    can_read: bool = True
    can_write: bool = False
    can_delete: bool = False
    can_share: bool = False
    expires_at: Optional[str] = None


class FileShareResponse(BaseModel):
    """File share response"""
    share_id: str
    message: str


@router.post("/share", response_model=FileShareResponse)
async def share_file(
    share_request: FileShareRequest,
    token_data: dict = Depends(verify_token)
):
    """
    Share a file with another user with specific permissions
    
    - **file_metadata_id**: UUID of the file to share
    - **shared_with_keycloak_user_id**: Keycloak user ID to share with
    - **shared_with_user_id**: Supabase user ID to share with
    - **shared_with_email**: Email address to share with
    - **can_read**: Grant read permission (default: true)
    - **can_write**: Grant write permission (default: false)
    - **can_delete**: Grant delete permission (default: false)
    - **can_share**: Grant re-share permission (default: false)
    - **expires_at**: Optional expiration timestamp (ISO 8601)
    
    At least one of shared_with_keycloak_user_id, shared_with_user_id, or shared_with_email must be provided.
    """
    try:
        # Validate that at least one recipient is specified
        if not any([
            share_request.shared_with_keycloak_user_id,
            share_request.shared_with_user_id,
            share_request.shared_with_email
        ]):
            raise HTTPException(
                status_code=400,
                detail="Must specify at least one recipient (keycloak_user_id, user_id, or email)"
            )
        
        share_id = await storage_service.share_file(
            file_metadata_id=share_request.file_metadata_id,
            shared_with_keycloak_user_id=share_request.shared_with_keycloak_user_id,
            shared_with_user_id=share_request.shared_with_user_id,
            shared_with_email=share_request.shared_with_email,
            can_read=share_request.can_read,
            can_write=share_request.can_write,
            can_delete=share_request.can_delete,
            can_share=share_request.can_share,
            expires_at=share_request.expires_at
        )
        
        return FileShareResponse(
            share_id=str(share_id),
            message="File shared successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error sharing file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/share/{share_id}")
async def revoke_file_share(
    share_id: str,
    token_data: dict = Depends(verify_token)
):
    """
    Revoke a file share
    
    Only the file owner or the user who created the share can revoke it.
    """
    try:
        await storage_service.revoke_share(share_id)
        
        return {"message": "File share revoked successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error revoking file share: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/shares/{file_metadata_id}")
async def get_file_shares(
    file_metadata_id: str,
    token_data: dict = Depends(verify_token)
):
    """
    Get all shares for a file
    
    Returns a list of all active and revoked shares for the specified file.
    Only accessible by the file owner.
    """
    try:
        shares = await storage_service.get_file_shares(file_metadata_id)
        
        return {
            "file_metadata_id": file_metadata_id,
            "shares": shares,
            "total": len(shares)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error getting file shares: {e}")
        raise HTTPException(status_code=500, detail=str(e))
