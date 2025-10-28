from typing import Any, Dict, Optional
import os
from dotenv import load_dotenv
import httpx
from loguru import logger
from .auth import get_service_token
from .error_handling import FHIROperationError
from .resilience import retry_with_backoff, get_circuit_breaker

load_dotenv()
FHIR_BASE_URL = os.getenv("FHIR_BASE_URL")
FHIR_TIMEOUT = float(os.getenv("FHIR_TIMEOUT", "10.0"))
FHIR_RETRY_ATTEMPTS = int(os.getenv("FHIR_RETRY_ATTEMPTS", "3"))

if not FHIR_BASE_URL:
    raise RuntimeError("FHIR_BASE_URL not set in environment")

_client = None


async def get_client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=FHIR_TIMEOUT)
    return _client


@retry_with_backoff(max_attempts=FHIR_RETRY_ATTEMPTS, max_delay=10.0)
async def fhir_get(path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    try:
        token = await get_service_token()
        url = f"{FHIR_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
        client = await get_client()
        resp = await client.get(url, headers={"Authorization": f"Bearer {token}"}, params=params)
        resp.raise_for_status()
        logger.debug(f"FHIR GET {url} returned {resp.status_code}")
        return resp.json()
    except httpx.HTTPError as e:
        status_code = e.response.status_code if hasattr(e, 'response') else 500
        if hasattr(e, 'response') and hasattr(e.response, 'json'):
            error = e.response.json()
            raise FHIROperationError(error=error, status_code=status_code) from e
        # Handle connection errors or other errors that don't have a response
        error = {
            "resourceType": "OperationOutcome",
            "issue": [{
                "severity": "error",
                "code": "processing",
                "diagnostics": str(e)
            }]
        }
        raise FHIROperationError(error=error, status_code=status_code) from e


@retry_with_backoff(max_attempts=FHIR_RETRY_ATTEMPTS, max_delay=10.0)
async def fhir_post(path: str, body: Optional[Dict[str, Any]] = None, json: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    try:
        token = await get_service_token()
        url = f"{FHIR_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
        data = body if body is not None else json
        client = await get_client()
        resp = await client.post(url, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/fhir+json"}, json=data)
        resp.raise_for_status()
        logger.debug(f"FHIR POST {url} returned {resp.status_code}")
        return resp.json()
    except httpx.HTTPError as e:
        if hasattr(e, 'response') and hasattr(e.response, 'json'):
            error = e.response.json()
            raise FHIROperationError(error) from e
        raise FHIROperationError({"resourceType": "OperationOutcome", "issue": [{"severity": "error", "code": "processing", "diagnostics": str(e)}]}) from e


# Bulk export (FHIR Bulk Data API kick-off)
@retry_with_backoff(max_attempts=FHIR_RETRY_ATTEMPTS, max_delay=10.0)
async def fhir_bulk_export(export_path: str = "$export", params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    try:
        token = await get_service_token()
        url = f"{FHIR_BASE_URL.rstrip('/')}/{export_path.lstrip('/')}"
        client = await get_client()
        resp = await client.get(url, headers={"Authorization": f"Bearer {token}"}, params=params)
        resp.raise_for_status()
        logger.debug(f"FHIR Bulk Export {url} returned {resp.status_code}")
        return resp.json()
    except httpx.HTTPError as e:
        if hasattr(e, 'response') and hasattr(e.response, 'json'):
            error = e.response.json()
            raise FHIROperationError(error) from e
        raise FHIROperationError({"resourceType": "OperationOutcome", "issue": [{"severity": "error", "code": "processing", "diagnostics": str(e)}]}) from e


# Resource Update (PUT)
@retry_with_backoff(max_attempts=FHIR_RETRY_ATTEMPTS, max_delay=10.0)
async def fhir_put(path: str, body: Optional[Dict[str, Any]] = None, json: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    try:
        token = await get_service_token()
        url = f"{FHIR_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
        data = body if body is not None else json
        client = await get_client()
        resp = await client.put(url, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/fhir+json"}, json=data)
        resp.raise_for_status()
        logger.debug(f"FHIR PUT {url} returned {resp.status_code}")
        return resp.json()
    except httpx.HTTPError as e:
        if hasattr(e, 'response') and hasattr(e.response, 'json'):
            error = e.response.json()
            raise FHIROperationError(error) from e
        raise FHIROperationError({"resourceType": "OperationOutcome", "issue": [{"severity": "error", "code": "processing", "diagnostics": str(e)}]}) from e


# Resource Delete
@retry_with_backoff(max_attempts=FHIR_RETRY_ATTEMPTS, max_delay=10.0)
async def fhir_delete(path: str) -> None:
    try:
        token = await get_service_token()
        url = f"{FHIR_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
        client = await get_client()
        resp = await client.delete(url, headers={"Authorization": f"Bearer {token}"})
        resp.raise_for_status()
        logger.debug(f"FHIR DELETE {url} returned {resp.status_code}")
    except httpx.HTTPError as e:
        if hasattr(e, 'response') and hasattr(e.response, 'json'):
            error = e.response.json()
            raise FHIROperationError(error) from e
        raise FHIROperationError({"resourceType": "OperationOutcome", "issue": [{"severity": "error", "code": "processing", "diagnostics": str(e)}]}) from e


# Transaction (POST a Bundle with type=transaction)
@retry_with_backoff(max_attempts=FHIR_RETRY_ATTEMPTS, max_delay=10.0)
async def fhir_transaction(bundle: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a FHIR transaction bundle (POST to root)."""
    if not bundle.get("type") == "transaction":
        bundle["type"] = "transaction"
    return await fhir_post("", json=bundle)


async def get_fhir_client() -> httpx.AsyncClient:
    """Get or create the FHIR client instance."""
    return await get_client()


class FHIRClient:
    """
    FHIR Client wrapper for compatibility with bulk operations and terminology services.
    
    This class wraps the module-level functions to provide a consistent interface.
    """
    
    def __init__(self, base_url: Optional[str] = None):
        """Initialize FHIR client."""
        self.base_url = base_url or FHIR_BASE_URL
        self._client = None
    
    async def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Perform GET request."""
        return await fhir_get(path, params)
    
    async def post(self, path: str, resource: Dict[str, Any]) -> Dict[str, Any]:
        """Perform POST request."""
        return await fhir_post(path, json=resource)
    
    async def put(self, path: str, resource: Dict[str, Any]) -> Dict[str, Any]:
        """Perform PUT request."""
        return await fhir_put(path, json=resource)
    
    async def delete(self, path: str) -> None:
        """Perform DELETE request."""
        return await fhir_delete(path)
    
    async def read(self, resource_type: str, resource_id: str) -> Dict[str, Any]:
        """Read a resource by type and ID."""
        return await fhir_get(f"{resource_type}/{resource_id}")
    
    async def search(self, resource_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search for resources."""
        return await fhir_get(resource_type, params)
    
    async def create(self, resource_type: str, resource: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new resource."""
        return await fhir_post(resource_type, json=resource)
    
    async def update(self, resource_type: str, resource_id: str, resource: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing resource."""
        return await fhir_put(f"{resource_type}/{resource_id}", json=resource)
    
    async def transaction(self, bundle: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a transaction bundle."""
        return await fhir_transaction(bundle)


# Create a default instance for convenience
_default_client = None


async def get_default_fhir_client() -> FHIRClient:
    """Get the default FHIR client instance."""
    global _default_client
    if _default_client is None:
        _default_client = FHIRClient()
    return _default_client

