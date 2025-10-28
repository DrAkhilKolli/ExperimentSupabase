"""Test cases for FHIR content negotiation functionality"""

import pytest
from fastapi import Request
from fastapi.responses import JSONResponse
from fhir_mcp.content_negotiation import (
    ContentType,
    XMLResponse,
    FHIRContentNegotiator
)
from fhir_mcp.error_handling import FHIROperationError


@pytest.fixture
def sample_fhir_resource():
    """Sample FHIR resource for testing"""
    return {
        "resourceType": "Patient",
        "id": "test-patient",
        "active": True,
        "name": [{"family": "Doe", "given": ["John"]}],
        "gender": "male",
        "birthDate": "1970-01-01"
    }

@pytest.fixture
def mock_request():
    """Mock FastAPI request"""
    class MockRequest:
        def __init__(self, accept=None):
            self.headers = {"accept": accept} if accept else {}
    return MockRequest


def test_content_type_constants():
    """Test content type constants are correct"""
    assert ContentType.FHIR_JSON == "application/fhir+json"
    assert ContentType.FHIR_XML == "application/fhir+xml"
    assert ContentType.JSON == "application/json"
    assert ContentType.XML == "application/xml"
    
    supported = ContentType.supported_types()
    assert len(supported) == 4
    assert all(typ in supported for typ in [
        ContentType.FHIR_JSON,
        ContentType.FHIR_XML,
        ContentType.JSON,
        ContentType.XML
    ])


@pytest.mark.asyncio
async def test_json_response(mock_request, sample_fhir_resource):
    """Test JSON response negotiation"""
    request = mock_request("application/fhir+json")
    response = await FHIRContentNegotiator.negotiate_response(request, sample_fhir_resource)
    
    assert isinstance(response, JSONResponse)
    assert response.media_type == "application/fhir+json"
    assert response.headers["FHIR-Version"] == "4.3.0"
    assert response.status_code == 200
    
    # Check content
    content = response.body.decode()
    assert "test-patient" in content
    assert "John" in content
    assert "Doe" in content

@pytest.mark.asyncio
async def test_xml_response(mock_request, sample_fhir_resource):
    """Test XML response negotiation"""
    request = mock_request("application/fhir+xml")
    response = await FHIRContentNegotiator.negotiate_response(request, sample_fhir_resource)
    
    assert isinstance(response, XMLResponse)
    assert response.media_type == "application/fhir+xml"
    assert response.headers["FHIR-Version"] == "4.3.0"
    assert response.status_code == 200
    
    # Check content
    content = response.body.decode()
    assert "test-patient" in content
    assert "John" in content
    assert "Doe" in content
    assert "<?xml" in content

@pytest.mark.asyncio
async def test_default_to_fhir_json(mock_request, sample_fhir_resource):
    """Test default to FHIR JSON when no Accept header"""
    request = mock_request()
    response = await FHIRContentNegotiator.negotiate_response(request, sample_fhir_resource)
    
    assert isinstance(response, JSONResponse)
    assert response.media_type == "application/fhir+json"

@pytest.mark.asyncio
async def test_unsupported_mime_type_fallback(mock_request, sample_fhir_resource):
    """Test fallback to FHIR JSON for unsupported MIME type"""
    request = mock_request("application/unsupported")
    response = await FHIRContentNegotiator.negotiate_response(request, sample_fhir_resource)
    
    assert isinstance(response, JSONResponse)
    assert response.media_type == "application/fhir+json"

@pytest.mark.asyncio
async def test_serialization_error(mock_request):
    """Test error handling for serialization failures"""
    request = mock_request("application/fhir+json")
    
    # Create a resource with invalid data that can't be serialized
    bad_resource = {"key": object()}
    
    with pytest.raises(FHIROperationError) as exc:
        await FHIRContentNegotiator.negotiate_response(request, bad_resource)
    
    assert "Failed to serialize response" in str(exc.value)