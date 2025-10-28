"""
Tests for GraphQL Mutations.

Validates all FHIR resource mutation operations including:
- Create operations for all resource types
- Update operations
- Delete operations
- JSON Patch operations
- Batch operations
- Generic resource operations
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch, ANY
from datetime import datetime

# Import GraphQL mutations
from src.fhir_mcp.graphql_mutations import (
    Mutation,
    input_to_resource_dict,
    PatientInput,
    ObservationInput,
    ConditionInput,
    MedicationRequestInput,
    ResourceInput,
    JSONPatchInput,
    BatchOperationInput
)
from src.fhir_mcp.graphql_schema import parse_resource_to_type
from src.fhir_mcp.error_handling import FHIROperationError


# === Test Fixtures ===

@pytest.fixture
def mock_fhir_client():
    """Create mock FHIR client."""
    client = AsyncMock()
    return client


@pytest.fixture
def mock_info(mock_fhir_client):
    """Create mock GraphQL info context."""
    info = Mock()
    info.context = {"fhir_client": mock_fhir_client}
    return info


@pytest.fixture
def mutation():
    """Create Mutation instance."""
    return Mutation()


@pytest.fixture
def sample_patient():
    """Sample patient resource."""
    return {
        "resourceType": "Patient",
        "id": "patient-123",
        "name": [
            {
                "family": "Smith",
                "given": ["John"]
            }
        ],
        "gender": "male",
        "birthDate": "1980-05-15"
    }


@pytest.fixture
def sample_observation():
    """Sample observation resource."""
    return {
        "resourceType": "Observation",
        "id": "obs-123",
        "status": "final",
        "code": {
            "coding": [
                {
                    "system": "http://loinc.org",
                    "code": "85354-9",
                    "display": "Blood pressure"
                }
            ]
        },
        "subject": {
            "reference": "Patient/patient-123"
        }
    }


# === Helper Function Tests ===

def test_input_to_resource_dict():
    """Test input conversion to resource dictionary."""
    input_obj = PatientInput(
        id="patient-123",
        active=True,
        gender="male",
        birthDate="1980-05-15"
    )
    
    result = input_to_resource_dict(input_obj, "Patient")
    
    assert result["resourceType"] == "Patient"
    assert result["id"] == "patient-123"
    assert result["active"] is True
    assert result["gender"] == "male"
    assert result["birthDate"] == "1980-05-15"


def test_input_to_resource_dict_with_class_field():
    """Test class field handling (reserved keyword)."""
    class MockInput:
        def __init__(self):
            self.class_field = {"system": "test", "code": "IMP"}
            self.id = "enc-123"
    
    result = input_to_resource_dict(MockInput(), "Encounter")
    
    assert result["resourceType"] == "Encounter"
    assert "class" in result
    assert result["class"]["code"] == "IMP"


# === Patient Mutation Tests ===

@pytest.mark.asyncio
async def test_create_patient(mutation, mock_info, mock_fhir_client, sample_patient):
    """Test patient creation."""
    mock_fhir_client.create.return_value = sample_patient
    
    input_data = PatientInput(
        name=[{"family": "Smith", "given": ["John"]}],
        gender="male",
        birthDate="1980-05-15"
    )
    
    result = await mutation.createPatient(mock_info, input_data)
    
    assert result.id == "patient-123"
    assert result.resourceType == "Patient"
    assert result.gender == "male"
    mock_fhir_client.create.assert_called_once()


@pytest.mark.asyncio
async def test_update_patient(mutation, mock_info, mock_fhir_client, sample_patient):
    """Test patient update."""
    updated_patient = {**sample_patient, "active": False}
    mock_fhir_client.update.return_value = updated_patient
    
    input_data = PatientInput(active=False)
    
    result = await mutation.updatePatient(mock_info, "patient-123", input_data)
    
    assert result.id == "patient-123"
    mock_fhir_client.update.assert_called_once_with("Patient", "patient-123", ANY)


@pytest.mark.asyncio
async def test_delete_patient(mutation, mock_info, mock_fhir_client):
    """Test patient deletion."""
    mock_fhir_client.delete.return_value = None
    
    result = await mutation.deletePatient(mock_info, "patient-123")
    
    assert result.success is True
    assert result.resourceType == "Patient"
    assert result.resourceId == "patient-123"
    assert "deleted successfully" in result.message
    mock_fhir_client.delete.assert_called_once_with("Patient", "patient-123")


# === Observation Mutation Tests ===

@pytest.mark.asyncio
async def test_create_observation(mutation, mock_info, mock_fhir_client, sample_observation):
    """Test observation creation."""
    mock_fhir_client.create.return_value = sample_observation
    
    input_data = ObservationInput(
        status="final",
        code={"coding": [{"system": "http://loinc.org", "code": "85354-9"}]},
        subject={"reference": "Patient/patient-123"}
    )
    
    result = await mutation.createObservation(mock_info, input_data)
    
    assert result.id == "obs-123"
    assert result.status == "final"
    mock_fhir_client.create.assert_called_once()


@pytest.mark.asyncio
async def test_update_observation(mutation, mock_info, mock_fhir_client, sample_observation):
    """Test observation update."""
    updated_obs = {**sample_observation, "status": "amended"}
    mock_fhir_client.update.return_value = updated_obs
    
    input_data = ObservationInput(
        status="amended",
        code={"coding": [{"system": "http://loinc.org", "code": "85354-9"}]}
    )
    
    result = await mutation.updateObservation(mock_info, "obs-123", input_data)
    
    assert result.id == "obs-123"
    mock_fhir_client.update.assert_called_once()


@pytest.mark.asyncio
async def test_delete_observation(mutation, mock_info, mock_fhir_client):
    """Test observation deletion."""
    mock_fhir_client.delete.return_value = None
    
    result = await mutation.deleteObservation(mock_info, "obs-123")
    
    assert result.success is True
    assert result.resourceType == "Observation"
    mock_fhir_client.delete.assert_called_once()


# === Generic Mutation Tests ===

@pytest.mark.asyncio
async def test_create_resource_generic(mutation, mock_info, mock_fhir_client):
    """Test generic resource creation."""
    procedure = {
        "resourceType": "Procedure",
        "id": "proc-123",
        "status": "completed",
        "code": {
            "coding": [
                {
                    "system": "http://snomed.info/sct",
                    "code": "80146002",
                    "display": "Appendectomy"
                }
            ]
        }
    }
    mock_fhir_client.create.return_value = procedure
    
    input_data = ResourceInput(
        resourceType="Procedure",
        data={
            "status": "completed",
            "code": {
                "coding": [{
                    "system": "http://snomed.info/sct",
                    "code": "80146002"
                }]
            }
        }
    )
    
    result = await mutation.createResource(mock_info, input_data)
    
    assert result.success is True
    assert result.resourceType == "Procedure"
    assert result.resourceId == "proc-123"
    assert "created successfully" in result.message


@pytest.mark.asyncio
async def test_update_resource_generic(mutation, mock_info, mock_fhir_client):
    """Test generic resource update."""
    updated_resource = {
        "resourceType": "Procedure",
        "id": "proc-123",
        "status": "amended"
    }
    mock_fhir_client.update.return_value = updated_resource
    
    input_data = ResourceInput(
        resourceType="Procedure",
        data={"status": "amended"}
    )
    
    result = await mutation.updateResource(mock_info, "Procedure", "proc-123", input_data)
    
    assert result.success is True
    assert result.resourceId == "proc-123"
    assert "updated successfully" in result.message


@pytest.mark.asyncio
async def test_delete_resource_generic(mutation, mock_info, mock_fhir_client):
    """Test generic resource deletion."""
    mock_fhir_client.delete.return_value = None
    
    result = await mutation.deleteResource(mock_info, "Procedure", "proc-123")
    
    assert result.success is True
    assert result.resourceType == "Procedure"
    assert result.resourceId == "proc-123"


# === JSON Patch Tests ===

@pytest.mark.asyncio
async def test_patch_resource(mutation, mock_info, mock_fhir_client, sample_patient):
    """Test JSON Patch operations."""
    patched_patient = {**sample_patient, "active": False}
    mock_fhir_client.patch.return_value = patched_patient
    
    operations = [
        JSONPatchInput(op="replace", path="/active", value=False),
        JSONPatchInput(op="add", path="/telecom/-", value={
            "system": "email",
            "value": "john@example.com"
        })
    ]
    
    result = await mutation.patchResource(mock_info, "Patient", "patient-123", operations)
    
    assert result.success is True
    assert result.resourceId == "patient-123"
    assert "patched successfully" in result.message
    
    # Verify patch operations were called correctly
    call_args = mock_fhir_client.patch.call_args
    patch_ops = call_args[0][2]  # Third argument
    assert len(patch_ops) == 2
    assert patch_ops[0]["op"] == "replace"
    assert patch_ops[0]["path"] == "/active"
    assert patch_ops[1]["op"] == "add"


@pytest.mark.asyncio
async def test_patch_resource_with_move(mutation, mock_info, mock_fhir_client, sample_patient):
    """Test JSON Patch move operation."""
    mock_fhir_client.patch.return_value = sample_patient
    
    operations = [
        JSONPatchInput(
            op="move",
            path="/telecom/1",
            from_path="/telecom/0"
        )
    ]
    
    result = await mutation.patchResource(mock_info, "Patient", "patient-123", operations)
    
    assert result.success is True
    call_args = mock_fhir_client.patch.call_args
    patch_ops = call_args[0][2]
    assert patch_ops[0]["from"] == "/telecom/0"


# === Batch Operation Tests ===

@pytest.mark.asyncio
async def test_batch_operation_success(mutation, mock_info, mock_fhir_client):
    """Test successful batch operations."""
    batch_response = {
        "resourceType": "Bundle",
        "type": "batch-response",
        "entry": [
            {
                "response": {
                    "status": "201 Created",
                    "location": "Patient/patient-new"
                }
            },
            {
                "response": {
                    "status": "200 OK",
                    "location": "Patient/patient-123"
                }
            },
            {
                "response": {
                    "status": "204 No Content"
                }
            }
        ]
    }
    mock_fhir_client.post.return_value = batch_response
    
    operations = [
        BatchOperationInput(
            method="POST",
            url="Patient",
            resource={"resourceType": "Patient", "name": [{"family": "Doe"}]}
        ),
        BatchOperationInput(
            method="PUT",
            url="Patient/patient-123",
            resource={"resourceType": "Patient", "id": "patient-123", "active": False}
        ),
        BatchOperationInput(
            method="DELETE",
            url="Observation/obs-456"
        )
    ]
    
    result = await mutation.batchOperation(mock_info, operations)
    
    assert result.success is True
    assert result.totalCount == 3
    assert result.successCount == 3
    assert result.failureCount == 0
    assert "3 succeeded" in result.message


@pytest.mark.asyncio
async def test_batch_operation_partial_failure(mutation, mock_info, mock_fhir_client):
    """Test batch operations with partial failures."""
    batch_response = {
        "resourceType": "Bundle",
        "type": "batch-response",
        "entry": [
            {
                "response": {
                    "status": "201 Created"
                }
            },
            {
                "response": {
                    "status": "404 Not Found",
                    "outcome": {
                        "issue": [
                            {
                                "severity": "error",
                                "code": "not-found",
                                "diagnostics": "Resource not found"
                            }
                        ]
                    }
                }
            }
        ]
    }
    mock_fhir_client.post.return_value = batch_response
    
    operations = [
        BatchOperationInput(method="POST", url="Patient", resource={}),
        BatchOperationInput(method="DELETE", url="Patient/nonexistent")
    ]
    
    result = await mutation.batchOperation(mock_info, operations)
    
    assert result.success is False  # Has failures
    assert result.totalCount == 2
    assert result.successCount == 1
    assert result.failureCount == 1


# === Error Handling Tests ===

@pytest.mark.asyncio
async def test_create_patient_error(mutation, mock_info, mock_fhir_client):
    """Test error handling in patient creation."""
    mock_fhir_client.create.side_effect = Exception("Validation error")
    
    input_data = PatientInput(gender="male")
    
    with pytest.raises(FHIROperationError) as exc_info:
        await mutation.createPatient(mock_info, input_data)
    
    assert "Failed to create patient" in str(exc_info.value)


@pytest.mark.asyncio
async def test_update_nonexistent_patient(mutation, mock_info, mock_fhir_client):
    """Test updating non-existent patient."""
    mock_fhir_client.update.side_effect = Exception("Resource not found")
    
    input_data = PatientInput(active=False)
    
    with pytest.raises(FHIROperationError) as exc_info:
        await mutation.updatePatient(mock_info, "nonexistent", input_data)
    
    assert "Failed to update patient" in str(exc_info.value)


@pytest.mark.asyncio
async def test_delete_nonexistent_resource(mutation, mock_info, mock_fhir_client):
    """Test deleting non-existent resource."""
    mock_fhir_client.delete.side_effect = Exception("Resource not found")
    
    with pytest.raises(FHIROperationError) as exc_info:
        await mutation.deletePatient(mock_info, "nonexistent")
    
    assert "Failed to delete patient" in str(exc_info.value)


@pytest.mark.asyncio
async def test_batch_operation_error(mutation, mock_info, mock_fhir_client):
    """Test batch operation error handling."""
    mock_fhir_client.post.side_effect = Exception("Server error")
    
    operations = [
        BatchOperationInput(method="POST", url="Patient", resource={})
    ]
    
    with pytest.raises(FHIROperationError) as exc_info:
        await mutation.batchOperation(mock_info, operations)
    
    assert "Failed to execute batch operation" in str(exc_info.value)


# === Integration Tests ===

@pytest.mark.asyncio
async def test_full_crud_cycle(mutation, mock_info, mock_fhir_client, sample_patient):
    """Test complete CRUD cycle for a patient."""
    # Create
    mock_fhir_client.create.return_value = sample_patient
    create_input = PatientInput(
        name=[{"family": "Smith", "given": ["John"]}],
        gender="male"
    )
    created = await mutation.createPatient(mock_info, create_input)
    assert created.id == "patient-123"
    
    # Update
    updated_patient = {**sample_patient, "active": False}
    mock_fhir_client.update.return_value = updated_patient
    update_input = PatientInput(active=False)
    updated = await mutation.updatePatient(mock_info, "patient-123", update_input)
    assert updated.id == "patient-123"
    
    # Delete
    mock_fhir_client.delete.return_value = None
    deleted = await mutation.deletePatient(mock_info, "patient-123")
    assert deleted.success is True


@pytest.mark.asyncio
async def test_create_related_resources(mutation, mock_info, mock_fhir_client):
    """Test creating related resources (Patient -> Observation)."""
    # Create patient first
    patient = {
        "resourceType": "Patient",
        "id": "patient-123",
        "name": [{"family": "Smith"}]
    }
    mock_fhir_client.create.return_value = patient
    
    patient_input = PatientInput(name=[{"family": "Smith"}])
    created_patient = await mutation.createPatient(mock_info, patient_input)
    
    # Create observation for patient
    observation = {
        "resourceType": "Observation",
        "id": "obs-123",
        "status": "final",
        "code": {"coding": [{"code": "1234"}]},
        "subject": {"reference": f"Patient/{created_patient.id}"}
    }
    mock_fhir_client.create.return_value = observation
    
    obs_input = ObservationInput(
        status="final",
        code={"coding": [{"code": "1234"}]},
        subject={"reference": f"Patient/{created_patient.id}"}
    )
    created_obs = await mutation.createObservation(mock_info, obs_input)
    
    # Parse the raw response to get reference
    assert created_obs.id == "obs-123"
    assert created_obs.raw["subject"]["reference"] == f"Patient/{created_patient.id}"


# === Performance Tests ===

@pytest.mark.asyncio
async def test_batch_operation_performance(mutation, mock_info, mock_fhir_client):
    """Test batch operation with many resources."""
    # Create 100 operations
    operations = [
        BatchOperationInput(
            method="POST",
            url="Patient",
            resource={"resourceType": "Patient", "name": [{"family": f"Patient{i}"}]}
        )
        for i in range(100)
    ]
    
    # Mock response with 100 successful entries
    batch_response = {
        "resourceType": "Bundle",
        "type": "batch-response",
        "entry": [
            {"response": {"status": "201 Created"}}
            for _ in range(100)
        ]
    }
    mock_fhir_client.post.return_value = batch_response
    
    result = await mutation.batchOperation(mock_info, operations)
    
    assert result.totalCount == 100
    assert result.successCount == 100
    assert result.failureCount == 0


# === Summary Test ===

def test_mutation_coverage():
    """Verify all mutation methods are covered."""
    mutation = Mutation()
    
    # Resource-specific mutations (8 resources × 3 operations = 24)
    assert hasattr(mutation, 'createPatient')
    assert hasattr(mutation, 'updatePatient')
    assert hasattr(mutation, 'deletePatient')
    
    assert hasattr(mutation, 'createPractitioner')
    assert hasattr(mutation, 'updatePractitioner')
    assert hasattr(mutation, 'deletePractitioner')
    
    assert hasattr(mutation, 'createOrganization')
    assert hasattr(mutation, 'updateOrganization')
    assert hasattr(mutation, 'deleteOrganization')
    
    assert hasattr(mutation, 'createObservation')
    assert hasattr(mutation, 'updateObservation')
    assert hasattr(mutation, 'deleteObservation')
    
    assert hasattr(mutation, 'createCondition')
    assert hasattr(mutation, 'updateCondition')
    assert hasattr(mutation, 'deleteCondition')
    
    assert hasattr(mutation, 'createMedicationRequest')
    assert hasattr(mutation, 'updateMedicationRequest')
    assert hasattr(mutation, 'deleteMedicationRequest')
    
    assert hasattr(mutation, 'createEncounter')
    assert hasattr(mutation, 'updateEncounter')
    assert hasattr(mutation, 'deleteEncounter')
    
    assert hasattr(mutation, 'createAllergyIntolerance')
    assert hasattr(mutation, 'updateAllergyIntolerance')
    assert hasattr(mutation, 'deleteAllergyIntolerance')
    
    # Generic mutations (4)
    assert hasattr(mutation, 'createResource')
    assert hasattr(mutation, 'updateResource')
    assert hasattr(mutation, 'deleteResource')
    assert hasattr(mutation, 'patchResource')
    
    # Batch operations (1)
    assert hasattr(mutation, 'batchOperation')
    
    print("\n✅ All mutations implemented:")
    print("  - 24 resource-specific mutations")
    print("  - 4 generic mutations")
    print("  - 1 batch operation")
    print("  - Total: 29 mutation operations")


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "--tb=short"])
