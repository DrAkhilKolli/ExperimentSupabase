import pytest
from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient
from fhir_mcp.main import app
from fhir_mcp.error_handling import FHIROperationError

client = TestClient(app)

@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_get", new_callable=AsyncMock)
async def test_read_resource(mock_fhir_get, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR response for reading a Patient resource
    mock_fhir_get.return_value = {
        "resourceType": "Patient",
        "id": "test-patient-1",
        "name": [{"family": "Test", "given": ["Patient"]}]
    }

    # Create token with proper claims
    claims = {
        "sub": "test-user",
        "realm_access": {"roles": ["fhir_reader"]},
        "scope": "patient:read"
    }
    token = make_token(claims)

    # Test reading a Patient resource
    resp = client.get(
        "/mcp/readResource/Patient/test-patient-1",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert data["resource"]["id"] == "test-patient-1"
    assert data["resource"]["resourceType"] == "Patient"

@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_get", new_callable=AsyncMock)
async def test_read_resource_not_found(mock_fhir_get, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR error response
    mock_fhir_get.side_effect = FHIROperationError(
        status_code=404,
        diagnostics="Resource not found"
    )

    # Create token with proper claims
    claims = {
        "sub": "test-user",
        "realm_access": {"roles": ["fhir_reader"]},
        "scope": "patient:read"
    }
    token = make_token(claims)

    # Test reading a non-existent resource
    resp = client.get(
        "/mcp/readResource/Patient/non-existent",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert resp.status_code == 404
    data = resp.json()
    assert "issue" in data
    assert data["issue"][0]["diagnostics"] == "Resource not found"

@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_put", new_callable=AsyncMock)
async def test_update_resource(mock_fhir_put, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR response for updating a Patient
    updated_patient = {
        "resourceType": "Patient",
        "id": "test-patient-1",
        "name": [{"family": "Updated", "given": ["Test"]}]
    }
    mock_fhir_put.return_value = updated_patient

    # Create token with proper claims
    claims = {
        "sub": "test-user",
        "realm_access": {"roles": ["fhir_writer"]},
        "scope": "patient:write"
    }
    token = make_token(claims)

    # Test updating a Patient resource
    update_data = {
        "name": [{"family": "Updated", "given": ["Test"]}]
    }
    resp = client.put(
        "/mcp/updateResource/Patient/test-patient-1",
        headers={"Authorization": f"Bearer {token}"},
        json=update_data
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert data["resource"]["id"] == "test-patient-1"
    assert data["resource"]["name"][0]["family"] == "Updated"

@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_delete", new_callable=AsyncMock)
async def test_delete_resource(mock_fhir_delete, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock successful deletion
    mock_fhir_delete.return_value = None

    # Create token with proper claims
    claims = {
        "sub": "test-user",
        "realm_access": {"roles": ["fhir_writer"]},
        "scope": "patient:write"
    }
    token = make_token(claims)

    # Test deleting a Patient resource
    resp = client.delete(
        "/mcp/deleteResource/Patient/test-patient-1",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert resp.status_code == 204

@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_get", new_callable=AsyncMock)
async def test_search_resources(mock_fhir_get, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR search response
    mock_fhir_get.return_value = {
        "resourceType": "Bundle",
        "type": "searchset",
        "entry": [
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": "test-patient-1",
                    "name": [{"family": "Test", "given": ["Patient"]}]
                }
            },
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": "test-patient-2",
                    "name": [{"family": "Test2", "given": ["Patient"]}]
                }
            }
        ]
    }

    # Create token with proper claims
    claims = {
        "sub": "test-user",
        "realm_access": {"roles": ["fhir_reader"]},
        "scope": "patient:read"
    }
    token = make_token(claims)

    # Test searching Patient resources
    resp = client.post(
        "/mcp/searchResources/Patient",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Test"}
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert "entry" in data
    assert len(data["entry"]) == 2
    assert data["entry"][0]["resource"]["id"] == "test-patient-1"