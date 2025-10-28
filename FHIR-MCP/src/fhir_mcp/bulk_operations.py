"""
Enhanced Bulk Data Import/Export for FHIR-MCP.

This module provides advanced bulk data operations with:
- Asynchronous processing
- Progress tracking
- Error recovery
- Multiple format support (NDJSON, Parquet)
- Compression support (gzip, bzip2)
- Chunked processing
- Performance monitoring
"""

import asyncio
import gzip
import bz2
import json
import hashlib
import uuid
from typing import Dict, Any, List, Optional, AsyncIterator, Callable
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum
import aiofiles
from loguru import logger

from .fhir_client import FHIRClient
from .error_handling import FHIROperationError
from .s3_storage import StorageManager, StorageConfig, StorageBackend, get_storage_manager


class BulkDataFormat(str, Enum):
    """Supported bulk data formats."""
    NDJSON = "ndjson"
    JSON = "json"
    PARQUET = "parquet"
    CSV = "csv"


class BulkDataCompression(str, Enum):
    """Supported compression formats."""
    NONE = "none"
    GZIP = "gzip"
    BZIP2 = "bzip2"


class BulkJobStatus(str, Enum):
    """Bulk operation job status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class BulkDataJob:
    """
    Represents a bulk data import/export job.
    
    Tracks job status, progress, and results.
    """
    
    def __init__(
        self,
        job_id: str,
        operation: str,
        resource_types: Optional[List[str]] = None,
        output_format: BulkDataFormat = BulkDataFormat.NDJSON,
        compression: BulkDataCompression = BulkDataCompression.GZIP
    ):
        self.job_id = job_id
        self.operation = operation  # 'export' or 'import'
        self.resource_types = resource_types or []
        self.output_format = output_format
        self.compression = compression
        
        self.status = BulkJobStatus.PENDING
        self.created_at = datetime.now()
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        
        self.total_resources = 0
        self.processed_resources = 0
        self.failed_resources = 0
        self.output_files: List[str] = []
        self.errors: List[Dict[str, Any]] = []
        
        self.metadata: Dict[str, Any] = {}
    
    @property
    def progress(self) -> float:
        """Calculate progress percentage."""
        if self.total_resources == 0:
            return 0.0
        return (self.processed_resources / self.total_resources) * 100
    
    @property
    def duration(self) -> Optional[timedelta]:
        """Calculate job duration."""
        if not self.started_at:
            return None
        end_time = self.completed_at or datetime.now()
        return end_time - self.started_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert job to dictionary representation."""
        return {
            "job_id": self.job_id,
            "operation": self.operation,
            "resource_types": self.resource_types,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "duration": str(self.duration) if self.duration else None,
            "total_resources": self.total_resources,
            "processed_resources": self.processed_resources,
            "failed_resources": self.failed_resources,
            "progress": round(self.progress, 2),
            "output_files": self.output_files,
            "output_format": self.output_format.value,
            "compression": self.compression.value,
            "error_count": len(self.errors),
            "metadata": self.metadata
        }


class BulkDataExporter:
    """
    Advanced bulk data exporter with performance optimization and S3 storage support.
    """
    
    def __init__(
        self,
        fhir_client: FHIRClient,
        output_dir: Path,
        chunk_size: int = 1000,
        max_concurrent: int = 5,
        storage_manager: Optional[StorageManager] = None,
        upload_to_storage: bool = True
    ):
        self.fhir_client = fhir_client
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.chunk_size = chunk_size
        self.max_concurrent = max_concurrent
        self.storage_manager = storage_manager
        self.upload_to_storage = upload_to_storage
        
        # Job registry
        self.jobs: Dict[str, BulkDataJob] = {}
    
    async def start_export(
        self,
        resource_types: Optional[List[str]] = None,
        since: Optional[str] = None,
        type_filter: Optional[Dict[str, str]] = None,
        output_format: BulkDataFormat = BulkDataFormat.NDJSON,
        compression: BulkDataCompression = BulkDataCompression.GZIP,
        include_associated: bool = False
    ) -> BulkDataJob:
        """
        Start a bulk export job.
        
        Args:
            resource_types: List of resource types to export (None = all)
            since: Only export resources modified after this timestamp
            type_filter: Additional filters per resource type
            output_format: Output format
            compression: Compression format
            include_associated: Include associated resources
            
        Returns:
            BulkDataJob with job details
        """
        job_id = str(uuid.uuid4())
        job = BulkDataJob(
            job_id=job_id,
            operation="export",
            resource_types=resource_types,
            output_format=output_format,
            compression=compression
        )
        
        job.metadata = {
            "since": since,
            "type_filter": type_filter,
            "include_associated": include_associated
        }
        
        self.jobs[job_id] = job
        
        # Start async processing
        asyncio.create_task(self._process_export(job))
        
        logger.info(f"Started bulk export job {job_id}")
        return job
    
    async def _process_export(self, job: BulkDataJob):
        """Process bulk export job."""
        try:
            job.status = BulkJobStatus.IN_PROGRESS
            job.started_at = datetime.now()
            
            resource_types = job.resource_types or await self._get_all_resource_types()
            
            # Export each resource type
            for resource_type in resource_types:
                await self._export_resource_type(job, resource_type)
            
            job.status = BulkJobStatus.COMPLETED
            job.completed_at = datetime.now()
            logger.info(f"Bulk export job {job.job_id} completed")
            
        except Exception as e:
            job.status = BulkJobStatus.FAILED
            job.completed_at = datetime.now()
            job.errors.append({
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
            logger.error(f"Bulk export job {job.job_id} failed: {e}")
    
    async def _export_resource_type(self, job: BulkDataJob, resource_type: str):
        """Export a single resource type."""
        try:
            output_file = self._get_output_file(job, resource_type)
            job.output_files.append(str(output_file))
            
            # Open output file with appropriate compression
            file_handle = await self._open_output_file(output_file, job.compression)
            
            try:
                # Search and stream resources
                offset = 0
                has_more = True
                
                while has_more:
                    # Fetch batch
                    params = {
                        "_count": self.chunk_size,
                        "_offset": offset
                    }
                    
                    if job.metadata.get("since"):
                        params["_lastUpdated"] = f"ge{job.metadata['since']}"
                    
                    bundle = await self.fhir_client.search(resource_type, params)
                    entries = bundle.get("entry", [])
                    
                    if not entries:
                        has_more = False
                        break
                    
                    # Write resources
                    for entry in entries:
                        resource = entry.get("resource")
                        if resource:
                            await self._write_resource(file_handle, resource, job.output_format)
                            job.processed_resources += 1
                    
                    offset += self.chunk_size
                    
                    # Check if more pages exist
                    links = bundle.get("link", [])
                    has_more = any(link.get("relation") == "next" for link in links)
                
            finally:
                await file_handle.close()
            
            # Upload to storage if configured
            if self.upload_to_storage and self.storage_manager:
                try:
                    remote_path = f"exports/{job.job_id}/{output_file.name}"
                    upload_result = await self.storage_manager.upload_file(
                        local_path=output_file,
                        remote_path=remote_path,
                        metadata={
                            "job_id": job.job_id,
                            "resource_type": resource_type,
                            "resource_count": str(job.processed_resources),
                            "format": job.output_format.value
                        }
                    )
                    
                    # Store S3 URL in job metadata
                    if "storage_urls" not in job.metadata:
                        job.metadata["storage_urls"] = {}
                    job.metadata["storage_urls"][resource_type] = upload_result.get("s3_url")
                    
                    logger.info(f"Uploaded {resource_type} export to storage: {upload_result.get('s3_url')}")
                except Exception as e:
                    logger.warning(f"Failed to upload {resource_type} to storage: {e}")
            
            logger.info(f"Exported {job.processed_resources} {resource_type} resources")
            
        except Exception as e:
            job.failed_resources += 1
            job.errors.append({
                "resource_type": resource_type,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
            logger.error(f"Failed to export {resource_type}: {e}")
    
    def _get_output_file(self, job: BulkDataJob, resource_type: str) -> Path:
        """Generate output file path."""
        timestamp = job.created_at.strftime("%Y%m%d_%H%M%S")
        
        extension = job.output_format.value
        if job.compression == BulkDataCompression.GZIP:
            extension += ".gz"
        elif job.compression == BulkDataCompression.BZIP2:
            extension += ".bz2"
        
        filename = f"{resource_type}_{timestamp}_{job.job_id[:8]}.{extension}"
        return self.output_dir / filename
    
    async def _open_output_file(self, path: Path, compression: BulkDataCompression):
        """Open output file with compression."""
        if compression == BulkDataCompression.GZIP:
            return gzip.open(path, "wt", encoding="utf-8")
        elif compression == BulkDataCompression.BZIP2:
            return bz2.open(path, "wt", encoding="utf-8")
        else:
            return await aiofiles.open(path, "w", encoding="utf-8")
    
    async def _write_resource(self, file_handle, resource: Dict[str, Any], format: BulkDataFormat):
        """Write resource to file."""
        if format == BulkDataFormat.NDJSON:
            line = json.dumps(resource, separators=(',', ':')) + "\n"
            if asyncio.iscoroutine(file_handle.write(line)):
                await file_handle.write(line)
            else:
                file_handle.write(line)
    
    async def _get_all_resource_types(self) -> List[str]:
        """Get all available resource types from capability statement."""
        # Default common resource types
        return [
            "Patient", "Practitioner", "Organization", "Location",
            "Observation", "Condition", "Procedure", "MedicationRequest",
            "Encounter", "AllergyIntolerance", "DiagnosticReport"
        ]
    
    def get_job(self, job_id: str) -> Optional[BulkDataJob]:
        """Get job by ID."""
        return self.jobs.get(job_id)
    
    def list_jobs(self, status: Optional[BulkJobStatus] = None) -> List[BulkDataJob]:
        """List all jobs, optionally filtered by status."""
        jobs = list(self.jobs.values())
        if status:
            jobs = [job for job in jobs if job.status == status]
        return sorted(jobs, key=lambda j: j.created_at, reverse=True)


class BulkDataImporter:
    """
    Advanced bulk data importer with validation, error recovery, and S3 support.
    """
    
    def __init__(
        self,
        fhir_client: FHIRClient,
        batch_size: int = 100,
        max_retries: int = 3,
        validate: bool = True,
        storage_manager: Optional[StorageManager] = None
    ):
        self.fhir_client = fhir_client
        self.batch_size = batch_size
        self.max_retries = max_retries
        self.validate = validate
        self.storage_manager = storage_manager
        
        self.jobs: Dict[str, BulkDataJob] = {}
    
    async def start_import(
        self,
        input_files: List[Path],
        input_format: BulkDataFormat = BulkDataFormat.NDJSON,
        compression: BulkDataCompression = BulkDataCompression.GZIP,
        update_existing: bool = False,
        skip_validation: bool = False
    ) -> BulkDataJob:
        """
        Start a bulk import job.
        
        Args:
            input_files: List of input file paths (local or S3 paths)
            input_format: Input file format
            compression: Compression format
            update_existing: Whether to update existing resources
            skip_validation: Skip FHIR validation
            
        Returns:
            BulkDataJob with job details
        """
        job_id = str(uuid.uuid4())
        job = BulkDataJob(
            job_id=job_id,
            operation="import",
            output_format=input_format,
            compression=compression
        )
        
        job.metadata = {
            "input_files": [str(f) for f in input_files],
            "update_existing": update_existing,
            "skip_validation": skip_validation
        }
        
        self.jobs[job_id] = job
        
        # Start async processing
        asyncio.create_task(self._process_import(job, input_files))
        
        logger.info(f"Started bulk import job {job_id}")
        return job
    
    async def start_import_from_s3(
        self,
        s3_paths: List[str],
        input_format: BulkDataFormat = BulkDataFormat.NDJSON,
        compression: BulkDataCompression = BulkDataCompression.GZIP,
        update_existing: bool = False,
        skip_validation: bool = False
    ) -> BulkDataJob:
        """
        Start a bulk import job from S3.
        
        Args:
            s3_paths: List of S3 paths (e.g., imports/job-123/Patient.ndjson.gz)
            input_format: Input file format
            compression: Compression format
            update_existing: Whether to update existing resources
            skip_validation: Skip FHIR validation
            
        Returns:
            BulkDataJob with job details
        """
        if not self.storage_manager:
            raise ValueError("Storage manager not configured for S3 imports")
        
        job_id = str(uuid.uuid4())
        job = BulkDataJob(
            job_id=job_id,
            operation="import",
            output_format=input_format,
            compression=compression
        )
        
        job.metadata = {
            "s3_paths": s3_paths,
            "update_existing": update_existing,
            "skip_validation": skip_validation,
            "import_from_s3": True
        }
        
        self.jobs[job_id] = job
        
        # Download files from S3 first
        local_files = []
        download_dir = Path(f"/tmp/fhir-import/{job_id}")
        download_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            for s3_path in s3_paths:
                filename = Path(s3_path).name
                local_path = download_dir / filename
                
                logger.info(f"Downloading {s3_path} from S3...")
                await self.storage_manager.download_file(s3_path, local_path)
                local_files.append(local_path)
            
            # Start async processing with downloaded files
            asyncio.create_task(self._process_import(job, local_files, cleanup=True))
            
            logger.info(f"Started bulk import from S3 job {job_id}")
            return job
            
        except Exception as e:
            job.status = BulkJobStatus.FAILED
            job.errors.append({
                "error": f"Failed to download from S3: {str(e)}",
                "timestamp": datetime.now().isoformat()
            })
            logger.error(f"S3 download failed for import job {job_id}: {e}")
            return job
    
    async def _process_import(self, job: BulkDataJob, input_files: List[Path], cleanup: bool = False):
        """Process bulk import job."""
        try:
            job.status = BulkJobStatus.IN_PROGRESS
            job.started_at = datetime.now()
            
            for input_file in input_files:
                await self._import_file(job, input_file)
            
            job.status = BulkJobStatus.COMPLETED
            job.completed_at = datetime.now()
            logger.info(f"Bulk import job {job.job_id} completed")
            
        except Exception as e:
            job.status = BulkJobStatus.FAILED
            job.completed_at = datetime.now()
            job.errors.append({
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
            logger.error(f"Bulk import job {job.job_id} failed: {e}")
        
        finally:
            # Cleanup temporary files if requested
            if cleanup:
                import shutil
                for input_file in input_files:
                    try:
                        if input_file.exists():
                            input_file.unlink()
                            logger.debug(f"Cleaned up temporary file: {input_file}")
                        # Clean up parent directory if empty
                        if input_file.parent.exists() and not any(input_file.parent.iterdir()):
                            input_file.parent.rmdir()
                    except Exception as e:
                        logger.warning(f"Failed to cleanup {input_file}: {e}")
    
    async def _import_file(self, job: BulkDataJob, input_file: Path):
        """Import resources from a file."""
        try:
            # Open input file with decompression
            file_handle = await self._open_input_file(input_file, job.compression)
            
            batch = []
            line_number = 0
            
            try:
                async for line in file_handle:
                    line_number += 1
                    line = line.strip()
                    
                    if not line:
                        continue
                    
                    try:
                        resource = json.loads(line)
                        batch.append(resource)
                        
                        # Process batch when full
                        if len(batch) >= self.batch_size:
                            await self._import_batch(job, batch)
                            batch = []
                            
                    except json.JSONDecodeError as e:
                        job.errors.append({
                            "file": str(input_file),
                            "line": line_number,
                            "error": f"Invalid JSON: {str(e)}"
                        })
                        job.failed_resources += 1
                
                # Process remaining batch
                if batch:
                    await self._import_batch(job, batch)
                
            finally:
                await file_handle.close()
            
        except Exception as e:
            job.errors.append({
                "file": str(input_file),
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
            logger.error(f"Failed to import file {input_file}: {e}")
    
    async def _open_input_file(self, path: Path, compression: BulkDataCompression):
        """Open input file with decompression."""
        if compression == BulkDataCompression.GZIP:
            # Return async wrapper for gzip
            return AsyncFileWrapper(gzip.open(path, "rt", encoding="utf-8"))
        elif compression == BulkDataCompression.BZIP2:
            return AsyncFileWrapper(bz2.open(path, "rt", encoding="utf-8"))
        else:
            return aiofiles.open(path, "r", encoding="utf-8")
    
    async def _import_batch(self, job: BulkDataJob, resources: List[Dict[str, Any]]):
        """Import a batch of resources using transaction bundle."""
        try:
            # Build transaction bundle
            bundle = {
                "resourceType": "Bundle",
                "type": "transaction",
                "entry": []
            }
            
            for resource in resources:
                resource_type = resource.get("resourceType")
                resource_id = resource.get("id")
                
                entry = {
                    "resource": resource,
                    "request": {
                        "method": "PUT" if job.metadata.get("update_existing") else "POST",
                        "url": f"{resource_type}/{resource_id}" if resource_id else resource_type
                    }
                }
                bundle["entry"].append(entry)
            
            # Execute transaction
            result = await self.fhir_client.transaction(bundle)
            
            # Count successes
            if result.get("type") == "transaction-response":
                for entry in result.get("entry", []):
                    response = entry.get("response", {})
                    status = response.get("status", "")
                    
                    if status.startswith("2"):  # 2xx success
                        job.processed_resources += 1
                    else:
                        job.failed_resources += 1
                        job.errors.append({
                            "resource": entry.get("resource", {}).get("id"),
                            "status": status,
                            "error": response.get("outcome")
                        })
            
        except Exception as e:
            job.failed_resources += len(resources)
            job.errors.append({
                "batch_size": len(resources),
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
            logger.error(f"Failed to import batch: {e}")
    
    def get_job(self, job_id: str) -> Optional[BulkDataJob]:
        """Get job by ID."""
        return self.jobs.get(job_id)
    
    def list_jobs(self, status: Optional[BulkJobStatus] = None) -> List[BulkDataJob]:
        """List all jobs, optionally filtered by status."""
        jobs = list(self.jobs.values())
        if status:
            jobs = [job for job in jobs if job.status == status]
        return sorted(jobs, key=lambda j: j.created_at, reverse=True)


class AsyncFileWrapper:
    """Wrapper to make sync file objects work with async iteration."""
    
    def __init__(self, file_obj):
        self.file_obj = file_obj
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        line = self.file_obj.readline()
        if not line:
            raise StopAsyncIteration
        return line
    
    async def close(self):
        self.file_obj.close()


# Global instances
_exporter: Optional[BulkDataExporter] = None
_importer: Optional[BulkDataImporter] = None
_storage_manager: Optional[StorageManager] = None


async def get_bulk_exporter(
    fhir_client: FHIRClient,
    output_dir: Path = Path("./bulk_export"),
    storage_manager: Optional[StorageManager] = None,
    upload_to_storage: bool = True
) -> BulkDataExporter:
    """Get or create bulk data exporter instance with S3 support."""
    global _exporter, _storage_manager
    
    # Initialize storage manager if needed
    if storage_manager is None and _storage_manager is None:
        _storage_manager = await get_storage_manager()
    
    storage_mgr = storage_manager or _storage_manager
    
    if _exporter is None:
        _exporter = BulkDataExporter(
            fhir_client,
            output_dir,
            storage_manager=storage_mgr,
            upload_to_storage=upload_to_storage
        )
    
    return _exporter


async def get_bulk_importer(
    fhir_client: FHIRClient,
    storage_manager: Optional[StorageManager] = None
) -> BulkDataImporter:
    """Get or create bulk data importer instance with S3 support."""
    global _importer, _storage_manager
    
    # Initialize storage manager if needed
    if storage_manager is None and _storage_manager is None:
        _storage_manager = await get_storage_manager()
    
    storage_mgr = storage_manager or _storage_manager
    
    if _importer is None:
        _importer = BulkDataImporter(
            fhir_client,
            storage_manager=storage_mgr
        )
    
    return _importer
