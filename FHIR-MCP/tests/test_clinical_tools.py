from fastapi.testclient import TestClient
from fhir_mcp.main import app
from unittest.mock import patch, AsyncMock
import pytest

client = TestClient(app)


@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_post", new_callable=AsyncMock)
async def test_create_encounter(mock_fhir_post, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR response
    mock_fhir_post.return_value = {
        "resourceType": "Encounter",
        "id": "enc1",
        "status": "finished",
        "class": {"code": "AMB"},
        "type": [{"coding": [{"code": "CHECKUP"}]}],
        "subject": {"reference": "Patient/p1"}
    }

    # Create encounter with valid token
    claims = {
        "sub": "user-123",
        "realm_access": {"roles": ["fhir_writer"]},
        "scope": "encounter:write"
    }
    token = make_token(claims)
    
    encounter_data = {
        "patient_id": "p1",
        "type": {"coding": [{"code": "CHECKUP"}]},
        "class": {"code": "AMB"}
    }

    resp = client.post(
        "/mcp/createEncounter",
        headers={"Authorization": f"Bearer {token}"},
        json=encounter_data
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert data["encounter"]["id"] == "enc1"
    assert data["encounter"]["subject"]["reference"] == "Patient/p1"

@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_get", new_callable=AsyncMock)
async def test_read_resource_by_id(mock_fhir_get, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR response
    mock_fhir_get.return_value = {
        "resourceType": "Patient",
        "id": "p1",
        "name": [{"given": ["John"], "family": "Doe"}]
    }

    # Read patient with valid token
    claims = {
        "sub": "user-123",
        "realm_access": {"roles": ["fhir_reader"]},
        "scope": "patient:read"
    }
    token = make_token(claims)
    
    resp = client.post(
        "/mcp/readPatient",
        headers={"Authorization": f"Bearer {token}"},
        json={"id": "p1"}
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert data["patient"]["id"] == "p1"
    assert data["patient"]["name"][0]["family"] == "Doe"

@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_get")
def test_search_conditions(mock_fhir_get, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR response
    mock_fhir_get.return_value = {
        "resourceType": "Bundle",
        "entry": [{
            "resource": {
                "resourceType": "Condition",
                "id": "c1",
                "subject": {"reference": "Patient/p1"},
                "code": {"coding": [{"code": "123", "system": "ICD-10"}]},
                "clinicalStatus": {"coding": [{"code": "active"}]}
            }
        }]
    }

    # Search conditions with valid token
    claims = {
        "sub": "user-123",
        "realm_access": {"roles": ["fhir_reader"]},
        "scope": "condition:read"
    }
    token = make_token(claims)
    
    resp = client.post(
        "/mcp/searchConditions",
        headers={"Authorization": f"Bearer {token}"},
        json={"patient": "p1", "clinical_status": "active"}
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["conditions"]) == 1
    assert data["conditions"][0]["id"] == "c1"
    assert data["conditions"][0]["clinicalStatus"]["coding"][0]["code"] == "active"