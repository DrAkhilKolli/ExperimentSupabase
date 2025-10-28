"""Test cases for core FHIR resources."""
import pytest
from datetime import datetime
from fhir_mcp.schemas import (
    CreateAllergyIntoleranceInput,
    CreateCarePlanInput,
    CreateDiagnosticReportInput,
    CreateGoalInput,
    CreateImmunizationInput,
    CreateLocationInput,
    CreateProcedureInput,
    CreateServiceRequestInput
)

@pytest.mark.asyncio
async def test_create_allergy_intolerance():
    """Test creating an AllergyIntolerance resource."""
    data = {
        "patient": {"reference": "Patient/example"},
        "code": {
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "418634002",
                "display": "Allergy to peanuts"
            }]
        },
        "clinicalStatus": {
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical",
                "code": "active"
            }]
        },
        "verificationStatus": {
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-verification",
                "code": "confirmed"
            }]
        },
        "category": ["food"],
        "criticality": "high"
    }
    input_model = CreateAllergyIntoleranceInput(**data)
    assert input_model.patient.reference == "Patient/example"
    assert input_model.category == ["food"]
    assert input_model.criticality == "high"

@pytest.mark.asyncio
async def test_create_care_plan():
    """Test creating a CarePlan resource."""
    data = {
        "patient": {"reference": "Patient/example"},
        "status": "active",
        "intent": "plan",
        "category": [{
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "408907000",
                "display": "Immunization care plan"
            }]
        }],
        "description": "Immunization schedule for patient"
    }
    input_model = CreateCarePlanInput(**data)
    assert input_model.patient.reference == "Patient/example"
    assert input_model.status == "active"
    assert input_model.intent == "plan"

@pytest.mark.asyncio
async def test_create_diagnostic_report():
    """Test creating a DiagnosticReport resource."""
    data = {
        "status": "final",
        "code": {
            "coding": [{
                "system": "http://loinc.org",
                "code": "58410-2",
                "display": "Complete blood count panel"
            }]
        },
        "subject": {"reference": "Patient/example"},
        "effectiveDateTime": datetime.now().isoformat()
    }
    input_model = CreateDiagnosticReportInput(**data)
    assert input_model.status == "final"
    assert input_model.subject.reference == "Patient/example"

@pytest.mark.asyncio
async def test_create_goal():
    """Test creating a Goal resource."""
    data = {
        "lifecycleStatus": "active",
        "description": {
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "281004",
                "display": "Weight loss program"
            }]
        },
        "subject": {"reference": "Patient/example"}
    }
    input_model = CreateGoalInput(**data)
    assert input_model.lifecycleStatus == "active"
    assert input_model.subject.reference == "Patient/example"

@pytest.mark.asyncio
async def test_create_immunization():
    """Test creating an Immunization resource."""
    data = {
        "status": "completed",
        "vaccineCode": {
            "coding": [{
                "system": "http://hl7.org/fhir/sid/cvx",
                "code": "140",
                "display": "Influenza, seasonal, injectable, preservative free"
            }]
        },
        "patient": {"reference": "Patient/example"},
        "occurrenceDateTime": datetime.now().isoformat()
    }
    input_model = CreateImmunizationInput(**data)
    assert input_model.status == "completed"
    assert input_model.patient.reference == "Patient/example"