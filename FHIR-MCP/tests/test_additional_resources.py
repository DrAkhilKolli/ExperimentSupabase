"""Tests for additional FHIR resource operations."""
import pytest
from httpx import AsyncClient
from unittest.mock import Mock, patch
from datetime import datetime

from fhir_mcp.schemas_additional import (
    CreateClaimInput, SearchClaimInput,
    CreateInvoiceInput, SearchInvoiceInput,
    CreateChargeItemInput, SearchChargeItemInput,
    CreateDocumentReferenceInput, SearchDocumentReferenceInput,
    CreateDeviceInput, SearchDeviceInput,
    CreateResearchStudyInput, SearchResearchStudyInput,
    CreateConsentInput, SearchConsentInput
)
from fhir_mcp.tools_additional import (
    create_claim, search_claims,
    create_invoice, search_invoices,
    create_charge_item, search_charge_items,
    create_document_reference, search_document_references,
    create_device, search_devices,
    create_research_study, search_research_studies,
    create_consent, search_consents
)

# Financial Resource Tests
@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_post")
async def test_create_claim(mock_fhir_post):
    """Test creating a new Claim resource."""
    mock_response = {
        "resourceType": "Claim",
        "id": "test-claim",
        "status": "active",
        "type": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/claim-type", "code": "professional"}]},
        "use": "claim",
        "patient": {"reference": "Patient/test-patient"},
        "insurance": [{"coverage": {"reference": "Coverage/test-coverage"}}]
    }
    mock_fhir_post.return_value = mock_response

    payload = {
        "status": "active",
        "type": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/claim-type", "code": "professional"}]},
        "use": "claim",
        "patient": {"reference": "Patient/test-patient"},
        "insurance": [{"coverage": {"reference": "Coverage/test-coverage"}}]
    }
    
    result = await create_claim(payload)
    assert result["claim"]["id"] == "test-claim"
    assert result["claim"]["status"] == "active"
    assert result["claim"]["use"] == "claim"
    
    mock_fhir_post.assert_called_once()

@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_get")
async def test_search_claims(mock_fhir_get):
    """Test searching for Claims."""
    mock_response = {
        "resourceType": "Bundle",
        "type": "searchset",
        "entry": [{
            "resource": {
                "resourceType": "Claim",
                "id": "test-claim",
                "status": "active"
            }
        }]
    }
    mock_fhir_get.return_value = mock_response

    payload = {"patient": "test-patient", "status": "active"}
    result = await search_claims(payload)
    
    assert len(result["claims"]) == 1
    assert result["claims"][0]["id"] == "test-claim"
    mock_fhir_get.assert_called_once()

# Document Resource Tests
@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_post")
async def test_create_document_reference(mock_fhir_post):
    """Test creating a new DocumentReference."""
    mock_response = {
        "resourceType": "DocumentReference",
        "id": "test-doc",
        "status": "current",
        "docStatus": "final",
        "type": {"coding": [{"system": "http://loinc.org", "code": "34108-1"}]},
        "subject": {"reference": "Patient/test-patient"},
        "content": [{"attachment": {"url": "http://example.org/docs/doc1.pdf"}}]
    }
    mock_fhir_post.return_value = mock_response

    payload = {
        "status": "current",
        "docStatus": "final",
        "type": {"coding": [{"system": "http://loinc.org", "code": "34108-1"}]},
        "subject": {"reference": "Patient/test-patient"},
        "content": [{"attachment": {"url": "http://example.org/docs/doc1.pdf"}}]
    }
    
    result = await create_document_reference(payload)
    assert result["documentReference"]["id"] == "test-doc"
    assert result["documentReference"]["status"] == "current"
    mock_fhir_post.assert_called_once()

# Device Resource Tests
@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_post")
async def test_create_device(mock_fhir_post):
    """Test creating a new Device."""
    mock_response = {
        "resourceType": "Device",
        "id": "test-device",
        "status": "active",
        "manufacturer": "DeviceCorp",
        "type": {"coding": [{"system": "http://snomed.info/sct", "code": "86184003"}]},
        "patient": {"reference": "Patient/test-patient"}
    }
    mock_fhir_post.return_value = mock_response

    payload = {
        "status": "active",
        "manufacturer": "DeviceCorp",
        "type": {"coding": [{"system": "http://snomed.info/sct", "code": "86184003"}]},
        "patient": {"reference": "Patient/test-patient"}
    }
    
    result = await create_device(payload)
    assert result["device"]["id"] == "test-device"
    assert result["device"]["status"] == "active"
    assert result["device"]["manufacturer"] == "DeviceCorp"
    mock_fhir_post.assert_called_once()

# Research Resource Tests
@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_post")
async def test_create_research_study(mock_fhir_post):
    """Test creating a new ResearchStudy."""
    mock_response = {
        "resourceType": "ResearchStudy",
        "id": "test-study",
        "status": "active",
        "title": "Test Research Study",
        "protocol": [{"reference": "PlanDefinition/test-protocol"}]
    }
    mock_fhir_post.return_value = mock_response

    payload = {
        "status": "active",
        "title": "Test Research Study",
        "protocol": [{"reference": "PlanDefinition/test-protocol"}]
    }
    
    result = await create_research_study(payload)
    assert result["researchStudy"]["id"] == "test-study"
    assert result["researchStudy"]["title"] == "Test Research Study"
    mock_fhir_post.assert_called_once()

# Security Resource Tests
@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_post")
async def test_create_consent(mock_fhir_post):
    """Test creating a new Consent."""
    mock_response = {
        "resourceType": "Consent",
        "id": "test-consent",
        "status": "active",
        "scope": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/consentscope", "code": "patient-privacy"}]},
        "category": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/consentcategorycodes", "code": "rsrch"}]}],
        "patient": {"reference": "Patient/test-patient"}
    }
    mock_fhir_post.return_value = mock_response

    payload = {
        "status": "active",
        "scope": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/consentscope", "code": "patient-privacy"}]},
        "category": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/consentcategorycodes", "code": "rsrch"}]}],
        "patient": {"reference": "Patient/test-patient"}
    }
    
    result = await create_consent(payload)
    assert result["consent"]["id"] == "test-consent"
    assert result["consent"]["status"] == "active"
    mock_fhir_post.assert_called_once()

# Search Tests
@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_get")
async def test_search_document_references(mock_fhir_get):
    """Test searching for DocumentReferences."""
    mock_response = {
        "resourceType": "Bundle",
        "type": "searchset",
        "entry": [{
            "resource": {
                "resourceType": "DocumentReference",
                "id": "test-doc",
                "status": "current"
            }
        }]
    }
    mock_fhir_get.return_value = mock_response

    payload = {"patient": "test-patient", "status": "current"}
    result = await search_document_references(payload)
    
    assert len(result["documentReferences"]) == 1
    assert result["documentReferences"][0]["id"] == "test-doc"
    mock_fhir_get.assert_called_once()

@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_get")
async def test_search_devices(mock_fhir_get):
    """Test searching for Devices."""
    mock_response = {
        "resourceType": "Bundle",
        "type": "searchset",
        "entry": [{
            "resource": {
                "resourceType": "Device",
                "id": "test-device",
                "status": "active"
            }
        }]
    }
    mock_fhir_get.return_value = mock_response

    payload = {"patient": "test-patient", "status": "active"}
    result = await search_devices(payload)
    
    assert len(result["devices"]) == 1
    assert result["devices"][0]["id"] == "test-device"
    mock_fhir_get.assert_called_once()

@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_get")
async def test_search_research_studies(mock_fhir_get):
    """Test searching for ResearchStudies."""
    mock_response = {
        "resourceType": "Bundle",
        "type": "searchset",
        "entry": [{
            "resource": {
                "resourceType": "ResearchStudy",
                "id": "test-study",
                "status": "active",
                "title": "Test Study"
            }
        }]
    }
    mock_fhir_get.return_value = mock_response

    payload = {"title": "Test Study", "status": "active"}
    result = await search_research_studies(payload)
    
    assert len(result["researchStudies"]) == 1
    assert result["researchStudies"][0]["id"] == "test-study"
    mock_fhir_get.assert_called_once()

@pytest.mark.asyncio
@patch("fhir_mcp.tools_additional.fhir_get")
async def test_search_consents(mock_fhir_get):
    """Test searching for Consents."""
    mock_response = {
        "resourceType": "Bundle",
        "type": "searchset",
        "entry": [{
            "resource": {
                "resourceType": "Consent",
                "id": "test-consent",
                "status": "active"
            }
        }]
    }
    mock_fhir_get.return_value = mock_response

    payload = {"patient": "test-patient", "status": "active"}
    result = await search_consents(payload)
    
    assert len(result["consents"]) == 1
    assert result["consents"][0]["id"] == "test-consent"
    mock_fhir_get.assert_called_once()

@pytest.fixture
def mock_fhir_post():
    with patch("fhir_mcp.tools_additional.fhir_post") as mock:
        yield mock

@pytest.mark.asyncio
async def test_create_organization(mock_fhir_post):
    org_data = {
        "name": "Test Hospital",
        "type": [{
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/organization-type",
                "code": "prov",
                "display": "Healthcare Provider"
            }]
        }],
        "active": True
    }
    mock_fhir_post.return_value = {
        "resourceType": "Organization",
        "id": "test-org-1",
        **org_data
    }
    result = await __import__("fhir_mcp.tools_additional").tools_additional.create_organization(org_data)
    assert result["organization"]["id"] == "test-org-1"
    assert result["organization"]["name"] == "Test Hospital"

@pytest.mark.asyncio
async def test_create_practitioner(mock_fhir_post):
    pract_data = {
        "name": [{
            "given": ["John"],
            "family": "Doe"
        }],
        "identifier": [{
            "system": "http://example.org/practitioners",
            "value": "12345"
        }],
        "active": True
    }
    mock_fhir_post.return_value = {
        "resourceType": "Practitioner",
        "id": "test-pract-1",
        **pract_data
    }
    result = await __import__("fhir_mcp.tools_additional").tools_additional.create_practitioner(pract_data)
    assert result["practitioner"]["id"] == "test-pract-1"
    assert result["practitioner"]["name"][0]["family"] == "Doe"

@pytest.mark.asyncio
async def test_create_charge_item(mock_fhir_post):
    charge_data = {
        "status": "billable",
        "code": {
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/charge-item-type",
                "code": "item",
                "display": "Item"
            }]
        },
        "subject": {
            "reference": "Patient/test-patient-1"
        },
        "occurrenceDateTime": datetime.now().isoformat()
    }
    mock_fhir_post.return_value = {
        "resourceType": "ChargeItem",
        "id": "test-charge-1",
        **charge_data
    }
    result = await __import__("fhir_mcp.tools_additional").tools_additional.create_charge_item(charge_data)
    assert result["chargeItem"]["id"] == "test-charge-1"
    assert result["chargeItem"]["status"] == "billable"

@pytest.mark.asyncio
async def test_create_invoice(mock_fhir_post):
    invoice_data = {
        "status": "draft",
        "type": {
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/invoice-type",
                "code": "professional",
                "display": "Professional"
            }]
        },
        "date": datetime.now().isoformat(),
        "subject": {"reference": "Patient/test-patient-1"}
    }
    mock_fhir_post.return_value = {
        "resourceType": "Invoice",
        "id": "test-invoice-1",
        **invoice_data
    }
    result = await __import__("fhir_mcp.tools_additional").tools_additional.create_invoice(invoice_data)
    assert result["invoice"]["id"] == "test-invoice-1"
    assert result["invoice"]["status"] == "draft"