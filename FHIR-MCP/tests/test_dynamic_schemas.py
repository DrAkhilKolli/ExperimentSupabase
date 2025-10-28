"""Test dynamic schema generation and validation"""

import pytest
from fhir_mcp.dynamic_schemas import DynamicFHIRValidator
from fhir_mcp.error_handling import FHIROperationError
from pydantic import ValidationError


@pytest.fixture
def validator():
    """Get DynamicFHIRValidator instance"""
    return DynamicFHIRValidator()


@pytest.fixture
def sample_patient():
    """Sample valid Patient resource"""
    return {
        "resourceType": "Patient",
        "id": "test-patient-1",
        "active": True,
        "name": [
            {
                "use": "official",
                "family": "Doe",
                "given": ["John"]
            }
        ],
        "gender": "male",
        "birthDate": "1970-01-01"
    }


def test_get_resource_schema(validator):
    """Test getting schema for a resource type"""
    schema = validator.get_resource_schema("Patient")
    assert schema is not None
    assert "id" in schema["properties"]
    assert "name" in schema["properties"]
    assert "gender" in schema["properties"]


def test_validate_resource_success(validator, sample_patient):
    """Test successful resource validation"""
    try:
        validator.validate_resource(sample_patient)
    except FHIROperationError:
        pytest.fail("Valid resource raised validation error")


def test_validate_resource_missing_required(validator):
    """Test validation with missing required fields"""
    invalid_patient = {
        "resourceType": "Patient",
        "active": True
    }
    
    with pytest.raises(FHIROperationError) as exc_info:
        validator.validate_resource(invalid_patient)
    assert "required" in str(exc_info.value)


def test_validate_resource_invalid_enum(validator, sample_patient):
    """Test validation with invalid enum value"""
    invalid_patient = sample_patient.copy()
    invalid_patient["gender"] = "invalid_gender"
    
    with pytest.raises(FHIROperationError) as exc_info:
        validator.validate_resource(invalid_patient)
    assert "gender" in str(exc_info.value)


def test_validate_resource_invalid_date(validator, sample_patient):
    """Test validation with invalid date format"""
    invalid_patient = sample_patient.copy()
    invalid_patient["birthDate"] = "01-01-1970"  # Wrong format
    
    with pytest.raises(FHIROperationError) as exc_info:
        validator.validate_resource(invalid_patient)
    assert "birthDate" in str(exc_info.value)


def test_validate_resource_array_items(validator, sample_patient):
    """Test validation of array items"""
    invalid_patient = sample_patient.copy()
    invalid_patient["name"][0]["given"] = "John"  # Should be array
    
    with pytest.raises(FHIROperationError) as exc_info:
        validator.validate_resource(invalid_patient)
    assert "given" in str(exc_info.value)


def test_validate_resource_references(validator):
    """Test validation of resource references"""
    observation = {
        "resourceType": "Observation",
        "status": "final",
        "code": {
            "coding": [
                {
                    "system": "http://loinc.org",
                    "code": "15074-8",
                    "display": "Glucose [Moles/volume] in Blood"
                }
            ]
        },
        "subject": {
            "reference": "invalid-reference"  # Invalid reference format
        }
    }
    
    with pytest.raises(FHIROperationError) as exc_info:
        validator.validate_resource(observation)
    assert "reference" in str(exc_info.value)


def test_get_search_parameters(validator):
    """Test getting search parameters for a resource"""
    params = validator.get_search_parameters("Patient")
    assert params is not None
    assert any(p["name"] == "name" for p in params)
    assert any(p["name"] == "birthdate" for p in params)
    assert any(p["name"] == "gender" for p in params)


def test_unknown_resource_type(validator):
    """Test handling of unknown resource type"""
    with pytest.raises(FHIROperationError) as exc_info:
        validator.get_resource_schema("UnknownResource")
    assert "Unknown resource type" in str(exc_info.value)


def test_validate_complex_extensions(validator):
    """Test validation of complex extensions"""
    patient_with_extension = {
        "resourceType": "Patient",
        "extension": [
            {
                "url": "http://hl7.org/fhir/StructureDefinition/patient-nationality",
                "extension": [
                    {
                        "url": "code",
                        "valueCodeableConcept": {
                            "coding": [
                                {
                                    "system": "urn:iso:std:iso:3166",
                                    "code": "US"
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }
    
    try:
        validator.validate_resource(patient_with_extension)
    except FHIROperationError:
        pytest.fail("Valid extension raised validation error")
