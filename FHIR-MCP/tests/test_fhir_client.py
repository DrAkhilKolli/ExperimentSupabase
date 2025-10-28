"""Test FHIR client functionality."""
import pytest
from unittest.mock import patch, MagicMock
import httpx
from fhir_mcp.fhir_client import fhir_get, fhir_post, fhir_put, fhir_delete, FHIR_BASE_URL
from fhir_mcp.error_handling import FHIROperationError

@pytest.mark.asyncio
@patch("fhir_mcp.fhir_client.get_service_token", return_value="fake-token")
async def test_fhir_get_success(mock_token):
    """Test successful GET request to FHIR server."""
    mock_response = {
        "resourceType": "Patient",
        "id": "test-id",
        "name": [{"family": "Test", "given": ["Patient"]}]
    }
    
    with patch('httpx.AsyncClient.get') as mock_get:
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: mock_response
        )
        
        result = await fhir_get("Patient/test-id")
        assert result["resourceType"] == "Patient"
        assert result["id"] == "test-id"

@pytest.mark.asyncio
@patch("fhir_mcp.fhir_client.get_service_token", return_value="fake-token")
async def test_fhir_get_not_found(mock_token):
    """Test GET request for non-existent resource."""
    error_response = {
        "resourceType": "OperationOutcome",
        "issue": [{
            "severity": "error",
            "code": "not-found",
            "diagnostics": "Resource not found"
        }]
    }
    
    with patch('httpx.AsyncClient.get') as mock_get:
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.json = lambda: error_response
        mock_error = httpx.HTTPStatusError(
            "404 Not Found",
            request=MagicMock(),
            response=mock_response
        )
        mock_get.side_effect = mock_error
        
        with pytest.raises(FHIROperationError) as exc_info:
            await fhir_get("Patient/non-existent")
        assert exc_info.value.status_code == 404
        assert exc_info.value.severity == "error"
        assert exc_info.value.code == "not-found"
        assert exc_info.value.diagnostics == "Resource not found"

@pytest.mark.asyncio
async def test_fhir_post_success():
    """Test successful POST request to create resource."""
    test_patient = {
        "resourceType": "Patient",
        "name": [{"family": "Test", "given": ["Patient"]}]
    }
    
    mock_response = {
        **test_patient,
        "id": "new-id"
    }
    
    with patch('httpx.AsyncClient.post') as mock_post:
        mock_post.return_value = MagicMock(
            status_code=201,
            json=lambda: mock_response
        )
        
        result = await fhir_post("Patient", json=test_patient)
        assert result["resourceType"] == "Patient"
        assert result["id"] == "new-id"

@pytest.mark.asyncio
@patch("fhir_mcp.fhir_client.get_service_token", return_value="fake-token")
async def test_fhir_put_success(mock_token):
    """Test successful PUT request to update resource."""
    test_patient = {
        "resourceType": "Patient",
        "id": "test-id",
        "name": [{"family": "Updated", "given": ["Patient"]}]
    }
    
    with patch('httpx.AsyncClient.put') as mock_put:
        mock_put.return_value = MagicMock(
            status_code=200,
            json=lambda: test_patient
        )
        
        result = await fhir_put("Patient/test-id", json=test_patient)
        assert result["resourceType"] == "Patient"
        assert result["id"] == "test-id"

@pytest.mark.asyncio
@patch("fhir_mcp.fhir_client.get_service_token", return_value="fake-token")
async def test_fhir_delete_success(mock_token):
    """Test successful DELETE request."""
    with patch('httpx.AsyncClient.delete') as mock_delete:
        mock_delete.return_value = MagicMock(status_code=204)
        
        await fhir_delete("Patient/test-id")
        # If no exception is raised, test passes
        
        mock_delete.assert_called_once_with(
            f"{FHIR_BASE_URL}/Patient/test-id",
            headers={"Authorization": "Bearer fake-token"}
        )

@pytest.mark.asyncio
async def test_fhir_client_error_handling():
    """Test error handling in FHIR client."""
    with patch('httpx.AsyncClient.get') as mock_get:
        mock_get.return_value = MagicMock(
            status_code=500,
            json=lambda: {
                "resourceType": "OperationOutcome",
                "issue": [{
                    "severity": "error",
                    "code": "internal-error",
                    "diagnostics": "Internal server error"
                }]
            }
        )
        
        with pytest.raises(FHIROperationError) as exc_info:
            await fhir_get("Patient/test-id")
        assert exc_info.value.status_code == 500