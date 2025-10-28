from fastapi.testclient import TestClient
from fhir_mcp.main import app
import pytest
from unittest.mock import patch, AsyncMock

client = TestClient(app)

@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_get", new_callable=AsyncMock)
async def test_search_patient_with_roles_and_scopes(mock_fhir_get, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response

    # Mock FHIR response
    mock_fhir_get.return_value = {"entry": [{"resource": {"id": "p1", "resourceType": "Patient"}}]}

    # Create token with claims
    claims = {
        "sub": "user-123",
        "preferred_username": "tester",
        "realm_access": {"roles": ["fhir_reader"]},
        "scope": "patient:read observation:read",
    }
    token = make_token(claims)

    resp = client.post("/mcp/searchPatient", headers={"Authorization": f"Bearer {token}"}, json={"name": "John"})
    assert resp.status_code == 200
    data = resp.json()
    assert "patients" in data
    assert data["patients"][0]["id"] == "p1"

@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_post", new_callable=AsyncMock)
async def test_create_observation_requires_writer(mock_fhir_post, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    mock_fhir_post.return_value = {"id": "obs1", "resourceType": "Observation"}
    # Test with missing fhir_writer role or scope -> should be 403
    claims_bad = {
        "sub": "user-111",
        "realm_access": {"roles": ["fhir_reader"]},
        "scope": "observation:read",
    }
    token_bad = make_token(claims_bad)
    resp = client.post("/mcp/createObservation", headers={"Authorization": f"Bearer {token_bad}"}, json={"patient_id": "p1", "code": {"coding": []}, "valueQuantity": {"value": 1, "unit": "mg"}})
    assert resp.status_code == 403

    # Good token with role and scope
    claims_good = {
        "sub": "user-222",
        "realm_access": {"roles": ["fhir_writer"]},
        "scope": "observation:write",
    }
    token_good = make_token(claims_good)
    resp2 = client.post("/mcp/createObservation", headers={"Authorization": f"Bearer {token_good}"}, json={"patient_id": "p1", "code": {"coding": []}, "valueQuantity": {"value": 1, "unit": "mg"}})
    assert resp2.status_code == 200
    assert resp2.json()["observation"]["id"] == "obs1"