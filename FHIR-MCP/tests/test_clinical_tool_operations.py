import pytest
from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient
from fhir_mcp.main import app

client = TestClient(app)


@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_post", new_callable=AsyncMock)
async def test_create_diagnostic_report(mock_fhir_post, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR response
    mock_fhir_post.return_value = {
        "resourceType": "DiagnosticReport",
        "id": "report-1",
        "status": "final",
        "code": {"coding": [{"system": "http://loinc.org", "code": "58410-2"}]},
        "subject": {"reference": "Patient/test-patient-1"}
    }

    # Create token with proper claims
    claims = {
        "sub": "test-user",
        "realm_access": {"roles": ["fhir_writer"]},
        "scope": "diagnosticreport:write"
    }
    token = make_token(claims)

    # Test creating a diagnostic report
    report_data = {
        "status": "final",
        "code": {
            "coding": [
                {
                    "system": "http://loinc.org",
                    "code": "58410-2"
                }
            ]
        },
        "subject": {"reference": "Patient/test-patient-1"}
    }

    resp = client.post(
        "/mcp/createDiagnosticReport",
        headers={"Authorization": f"Bearer {token}"},
        json=report_data
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert data["diagnosticReport"]["id"] == "report-1"
    assert data["diagnosticReport"]["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_post", new_callable=AsyncMock)
async def test_create_observation(mock_fhir_post, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR response
    mock_fhir_post.return_value = {
        "resourceType": "Observation",
        "id": "obs-1",
        "status": "final",
        "code": {"coding": [{"system": "http://loinc.org", "code": "8480-6"}]},
        "subject": {"reference": "Patient/test-patient-1"},
        "valueQuantity": {
            "value": 120,
            "unit": "mmHg",
            "system": "http://unitsofmeasure.org",
            "code": "mm[Hg]"
        }
    }

    # Create token with proper claims
    claims = {
        "sub": "test-user",
        "realm_access": {"roles": ["fhir_writer"]},
        "scope": "observation:write"
    }
    token = make_token(claims)

    # Test creating an observation
    observation_data = {
        "status": "final",
        "code": {
            "coding": [
                {
                    "system": "http://loinc.org",
                    "code": "8480-6"
                }
            ]
        },
        "subject": {"reference": "Patient/test-patient-1"},
        "valueQuantity": {
            "value": 120,
            "unit": "mmHg",
            "system": "http://unitsofmeasure.org",
            "code": "mm[Hg]"
        }
    }

    resp = client.post(
        "/mcp/createObservation",
        headers={"Authorization": f"Bearer {token}"},
        json=observation_data
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert data["observation"]["id"] == "obs-1"
    assert data["observation"]["valueQuantity"]["value"] == 120


@pytest.mark.asyncio
@patch("fhir_mcp.auth.fetch_jwks", new_callable=AsyncMock)
@patch("fhir_mcp.tools.fhir_post", new_callable=AsyncMock)
async def test_create_condition(mock_fhir_post, mock_fetch_jwks, jwks_response, make_token):
    # Mock JWKS response
    mock_fetch_jwks.return_value = jwks_response
    
    # Mock FHIR response
    mock_fhir_post.return_value = {
        "resourceType": "Condition",
        "id": "cond-1",
        "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active"}]},
        "verificationStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-ver-status", "code": "confirmed"}]},
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "38341003"}]},
        "subject": {"reference": "Patient/test-patient-1"}
    }

    # Create token with proper claims
    claims = {
        "sub": "test-user",
        "realm_access": {"roles": ["fhir_writer"]},
        "scope": "condition:write"
    }
    token = make_token(claims)

    # Test creating a condition
    condition_data = {
        "clinicalStatus": {
            "coding": [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                    "code": "active"
                }
            ]
        },
        "verificationStatus": {
            "coding": [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/condition-ver-status",
                    "code": "confirmed"
                }
            ]
        },
        "code": {
            "coding": [
                {
                    "system": "http://snomed.info/sct",
                    "code": "38341003"
                }
            ]
        },
        "subject": {"reference": "Patient/test-patient-1"}
    }

    resp = client.post(
        "/mcp/createCondition",
        headers={"Authorization": f"Bearer {token}"},
        json=condition_data
    )
    
    assert resp.status_code == 200
    data = resp.json()
    assert data["condition"]["id"] == "cond-1"
    assert data["condition"]["subject"]["reference"] == "Patient/test-patient-1"
