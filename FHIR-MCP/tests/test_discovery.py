from fastapi.testclient import TestClient
from fhir_mcp.main import app

client = TestClient(app)

def test_discovery_tools_present():
    resp = client.get("/.well-known/mcp")
    assert resp.status_code == 200
    data = resp.json()
    assert "tools" in data
    assert "searchPatient" in data["tools"]
    assert "getObservations" in data["tools"]
    assert "createObservation" in data["tools"]
    assert "bulkExport" in data["tools"]
    assert "transaction" in data["tools"]


def test_discovery_input_schema_shape():
    resp = client.get("/.well-known/mcp")
    data = resp.json()
    assert data["tools"]["searchPatient"]["input_schema"]["title"] == "SearchPatientInput"


def test_protected_tool_requires_auth():
    # calling a protected tool without auth should return 401
    resp = client.post("/mcp/searchPatient", json={})
    assert resp.status_code == 401

def test_manifest_content():
    resp = client.get("/.well-known/mcp/manifest.json")
    assert resp.status_code == 200
    data = resp.json()
    
    # Check required fields
    assert data["name"] == "MCP FHIR FastAPI Server"
    assert "description" in data
    assert "version" in data
    assert "base_url" in data
    
    # Check auth config
    assert data["auth"]["type"] == "bearer"
    assert data["auth"]["token_type"] == "JWT"
    assert "authorization_url" in data["auth"]
    
    # Check capabilities
    assert data["capabilities"]["discovery"] == "/.well-known/mcp"
    assert data["capabilities"]["supports_bulk_export"] is True
    assert data["capabilities"]["supports_transaction"] is True
    assert data["capabilities"]["rbac"] is True
    assert data["capabilities"]["scopes"] is True
    
    # Check that key tools are present (subset check)
    tools = set(data["capabilities"]["tools"])
    required_tools = {
        "searchPatient", "getObservations", "createObservation", 
        "bulkExport", "transaction", "readPatient", "updatePatient",
        "createEncounter", "searchEncounters", "createCondition",
        "searchConditions", "createMedicationRequest"
    }
    assert required_tools.issubset(tools), f"Missing required tools: {required_tools - tools}"
    
    # Check contact info and timestamp
    assert "contact" in data
    assert "last_updated" in data