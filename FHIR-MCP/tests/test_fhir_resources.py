"""Tests for FHIR resource handling and validation"""

import pytest
# Note: FHIRResourceHandler doesn't exist in fhir_resources.py yet
# from fhir_mcp.fhir_resources import FHIRResourceHandler
from fhir_mcp.error_handling import FHIROperationError


@pytest.fixture
def resource_handler():
    """Create a FHIRResourceHandler instance"""
    return FHIRResourceHandler()


@pytest.fixture
def sample_resources():
    """Sample FHIR resources for testing"""
    return {
        "patient": {
            "resourceType": "Patient",
            "id": "test-patient",
            "active": True,
            "name": [{"use": "official", "family": "Smith", "given": ["John"]}],
            "gender": "male",
            "birthDate": "1970-01-01"
        },
        "observation": {
            "resourceType": "Observation",
            "id": "test-observation",
            "status": "final",
            "code": {
                "coding": [{
                    "system": "http://loinc.org",
                    "code": "8480-6",
                    "display": "Systolic blood pressure"
                }]
            },
            "subject": {"reference": "Patient/test-patient"},
            "effectiveDateTime": "2023-01-01T12:00:00Z",
            "valueQuantity": {
                "value": 120,
                "unit": "mmHg",
                "system": "http://unitsofmeasure.org",
                "code": "mm[Hg]"
            }
        }
    }


def test_create_resource(resource_handler, sample_resources):
    """Test creating a new FHIR resource"""
    result = resource_handler.create_resource(sample_resources["patient"])
    assert result["resourceType"] == "Patient"
    assert result["id"] is not None
    assert result["name"][0]["family"] == "Smith"


def test_create_resource_with_references(resource_handler, sample_resources):
    """Test creating a resource with references"""
    # First create patient
    patient = resource_handler.create_resource(sample_resources["patient"])
    
    # Then create observation referencing the patient
    observation = sample_resources["observation"]
    observation["subject"]["reference"] = f"Patient/{patient['id']}"
    result = resource_handler.create_resource(observation)
    
    assert result["resourceType"] == "Observation"
    assert result["id"] is not None
    assert result["subject"]["reference"].startswith("Patient/")


def test_get_resource_by_id(resource_handler, sample_resources):
    """Test retrieving a resource by ID"""
    created = resource_handler.create_resource(sample_resources["patient"])
    retrieved = resource_handler.get_resource_by_id("Patient", created["id"])
    
    assert retrieved["id"] == created["id"]
    assert retrieved["name"][0]["family"] == "Smith"


def test_get_nonexistent_resource(resource_handler):
    """Test retrieving a non-existent resource"""
    with pytest.raises(FHIROperationError) as exc_info:
        resource_handler.get_resource_by_id("Patient", "nonexistent-id")
    assert "not found" in str(exc_info.value).lower()


def test_update_resource(resource_handler, sample_resources):
    """Test updating a FHIR resource"""
    created = resource_handler.create_resource(sample_resources["patient"])
    
    # Modify the resource
    updated_resource = created.copy()
    updated_resource["active"] = False
    updated_resource["name"][0]["family"] = "Jones"
    
    result = resource_handler.update_resource(updated_resource)
    assert result["id"] == created["id"]
    assert result["active"] is False
    assert result["name"][0]["family"] == "Jones"


def test_delete_resource(resource_handler, sample_resources):
    """Test deleting a FHIR resource"""
    created = resource_handler.create_resource(sample_resources["patient"])
    resource_handler.delete_resource("Patient", created["id"])
    
    with pytest.raises(FHIROperationError) as exc_info:
        resource_handler.get_resource_by_id("Patient", created["id"])
    assert "not found" in str(exc_info.value).lower()


def test_search_resources(resource_handler, sample_resources):
    """Test searching for FHIR resources"""
    # Create multiple patients
    resource_handler.create_resource(sample_resources["patient"])
    second_patient = sample_resources["patient"].copy()
    second_patient["name"][0]["family"] = "Johnson"
    resource_handler.create_resource(second_patient)
    
    # Search by family name
    results = resource_handler.search_resources("Patient", {"family": "Johnson"})
    assert len(results) == 1
    assert results[0]["name"][0]["family"] == "Johnson"


def test_search_with_include(resource_handler, sample_resources):
    """Test searching with _include parameter"""
    # Create patient and observation
    patient = resource_handler.create_resource(sample_resources["patient"])
    obs = sample_resources["observation"]
    obs["subject"]["reference"] = f"Patient/{patient['id']}"
    resource_handler.create_resource(obs)
    
    # Search observations with included patient
    results = resource_handler.search_resources(
        "Observation",
        {"_include": "Observation:subject:Patient"}
    )
    
    assert len(results) >= 2  # At least observation and patient
    assert any(r["resourceType"] == "Patient" for r in results)
    assert any(r["resourceType"] == "Observation" for r in results)


def test_validate_resource_content(resource_handler, sample_resources):
    """Test resource content validation"""
    invalid_patient = sample_resources["patient"].copy()
    invalid_patient["gender"] = "invalid"
    
    with pytest.raises(FHIROperationError) as exc_info:
        resource_handler.create_resource(invalid_patient)
    assert "gender" in str(exc_info.value).lower()


def test_handle_conditional_create(resource_handler, sample_resources):
    """Test conditional create operation"""
    # Create initial resource
    first = resource_handler.create_resource(sample_resources["patient"])
    
    # Try to create same resource with if-none-exist condition
    second = resource_handler.create_resource(
        sample_resources["patient"],
        if_none_exist="identifier=test-patient&family=Smith"
    )
    
    assert first["id"] == second["id"]  # Should return existing resource


def test_version_awareness(resource_handler, sample_resources):
    """Test version-aware updates"""
    created = resource_handler.create_resource(sample_resources["patient"])
    
    # First update
    first_update = created.copy()
    first_update["active"] = False
    updated1 = resource_handler.update_resource(first_update)
    
    # Second update should check version
    second_update = updated1.copy()
    second_update["name"][0]["family"] = "Brown"
    updated2 = resource_handler.update_resource(second_update)
    
    assert updated2["meta"]["versionId"] != updated1["meta"]["versionId"]