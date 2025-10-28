"""Test cases for advanced FHIR operations."""
import pytest
from datetime import datetime
from fhir_mcp.schemas import (
    EverythingOperationInput,
    DocumentOperationInput,
    BatchOperationInput
)

@pytest.mark.asyncio
async def test_everything_operation():
    """Test $everything operation."""
    data = {
        "resourceType": "Patient",
        "id": "example",
        "_since": datetime.now().isoformat(),
        "_count": 100
    }
    input_model = EverythingOperationInput(**data)
    assert input_model.resourceType == "Patient"
    assert input_model.id == "example"
    # Access by Python field name (underscore aliases work)
    assert input_model.count == 100

@pytest.mark.asyncio
async def test_document_operation():
    """Test $document operation."""
    data = {
        "resourceType": "Composition",
        "id": "example",
        "persist": True
    }
    input_model = DocumentOperationInput(**data)
    assert input_model.resourceType == "Composition"
    assert input_model.id == "example"
    assert input_model.persist is True

@pytest.mark.asyncio
async def test_batch_operation():
    """Test batch/transaction operation."""
    data = {
        "resourceType": "Bundle",
        "type": "transaction",
        "entry": [
            {
                "request": {
                    "method": "POST",
                    "url": "Patient"
                },
                "resource": {
                    "resourceType": "Patient",
                    "name": [{"family": "Test", "given": ["Patient"]}]
                }
            }
        ]
    }
    input_model = BatchOperationInput(**data)
    assert input_model.type == "transaction"
    assert len(input_model.entry) == 1
    assert input_model.entry[0]["request"]["method"] == "POST"