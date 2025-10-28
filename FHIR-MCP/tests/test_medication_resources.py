import pytest
from datetime import datetime, timedelta
from conftest import test_client, mock_fhir_server  # noqa: F401

from fhir_mcp.tools.core import (
    create_medication_administration,
    search_medication_administrations
)
from fhir_mcp.schemas.fhir_schemas import (
    CreateMedicationAdministrationInput,
    SearchMedicationAdministrationInput
)


@pytest.mark.asyncio
async def test_create_medication_dispense(mock_fhir_server):  # noqa: F811
    """Test creating a MedicationDispense resource."""
    dispense_data = CreateMedicationDispenseInput(
        patient_id="test-patient-1",
        status="preparation",
        medication={
            "coding": [{
                "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                "code": "308047",
                "display": "Acetaminophen 325 MG Oral Tablet"
            }]
        },
        quantity={
            "value": 30,
            "unit": "tablets",
            "system": "http://unitsofmeasure.org",
            "code": "TAB"
        },
        daysSupply={
            "value": 30,
            "unit": "days"
        }
    )
    
    response = await create_medication_dispense(mock_fhir_server, dispense_data)
    assert response["resourceType"] == "MedicationDispense"
    assert response["status"] == "preparation"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_medication_dispenses(mock_fhir_server):  # noqa: F811
    """Test searching for MedicationDispense resources."""
    search_params = SearchMedicationDispenseInput(
        patient="test-patient-1",
        status="preparation"
    )
    
    results = await search_medication_dispenses(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "MedicationDispense"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"
        assert resource["status"] == "preparation"


@pytest.mark.asyncio
async def test_create_medication_administration(mock_fhir_server):  # noqa: F811
    """Test creating a MedicationAdministration resource."""
    administration_data = CreateMedicationAdministrationInput(
        patient_id="test-patient-1",
        status="in-progress",
        medication={
            "coding": [{
                "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                "code": "308047",
                "display": "Acetaminophen 325 MG Oral Tablet"
            }]
        },
        effective={
            "dateTime": datetime.now().isoformat()
        },
        dosage={
            "text": "1 tablet",
            "route": {
                "coding": [{
                    "system": "http://snomed.info/sct",
                    "code": "26643006",
                    "display": "Oral route"
                }]
            },
            "method": {
                "coding": [{
                    "system": "http://snomed.info/sct",
                    "code": "421521009",
                    "display": "Swallow - dosing instruction imperative (qualifier value)"
                }]
            }
        }
    )
    
    response = await create_medication_administration(mock_fhir_server, administration_data)
    assert response["resourceType"] == "MedicationAdministration"
    assert response["status"] == "in-progress"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_medication_administrations(mock_fhir_server):  # noqa: F811
    """Test searching for MedicationAdministration resources."""
    search_params = SearchMedicationAdministrationInput(
        patient="test-patient-1",
        status="in-progress"
    )
    
    results = await search_medication_administrations(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "MedicationAdministration"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"
        assert resource["status"] == "in-progress"


@pytest.mark.asyncio
async def test_create_medication_statement(mock_fhir_server):  # noqa: F811
    """Test creating a MedicationStatement resource."""
    statement_data = CreateMedicationStatementInput(
        patient_id="test-patient-1",
        status="active",
        medication={
            "coding": [{
                "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                "code": "308047",
                "display": "Acetaminophen 325 MG Oral Tablet"
            }]
        },
        effective={
            "period": {
                "start": datetime.now().isoformat(),
                "end": (datetime.now() + timedelta(days=30)).isoformat()
            }
        },
        dosage=[{
            "text": "1 tablet every 4-6 hours as needed for pain",
            "timing": {
                "repeat": {
                    "frequency": 1,
                    "period": 4,
                    "periodUnit": "h"
                }
            },
            "asNeededBoolean": True,
            "route": {
                "coding": [{
                    "system": "http://snomed.info/sct",
                    "code": "26643006",
                    "display": "Oral route"
                }]
            }
        }]
    )
    
    response = await create_medication_statement(mock_fhir_server, statement_data)
    assert response["resourceType"] == "MedicationStatement"
    assert response["status"] == "active"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_medication_statements(mock_fhir_server):  # noqa: F811
    """Test searching for MedicationStatement resources."""
    search_params = SearchMedicationStatementInput(
        patient="test-patient-1",
        status="active"
    )
    
    results = await search_medication_statements(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "MedicationStatement"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"
        assert resource["status"] == "active"