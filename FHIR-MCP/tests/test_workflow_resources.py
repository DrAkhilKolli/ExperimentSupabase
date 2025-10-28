import pytest
from datetime import datetime, timedelta
from conftest import test_client, mock_fhir_server  # noqa: F401

# Note: Task and Communication functions exist, others don't
# from fhir_mcp.tools.core import (
#     create_task,
#     search_tasks,
#     create_communication,
#     search_communications,
#     create_communication_request,
#     search_communication_requests,
#     create_referral_request,
#     search_referral_requests
# )
from fhir_mcp.schemas.fhir_schemas import (
    CreateTaskInput,
    SearchTaskInput,
    CreateCommunicationInput,
    SearchCommunicationInput,
    CreateCommunicationRequestInput,
    SearchCommunicationRequestInput
    # CreateReferralRequestInput,  # Not implemented yet
    # SearchReferralRequestInput
)


@pytest.mark.asyncio
async def test_create_task(mock_fhir_server):  # noqa: F811
    """Test creating a Task resource."""
    task_data = CreateTaskInput(
        patient_id="test-patient-1",
        status="requested",
        intent="order",
        description="Follow up appointment scheduling",
        priority="routine",
        code={
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "308335008",
                "display": "Patient encounter procedure"
            }]
        }
    )
    
    response = await create_task(mock_fhir_server, task_data)
    assert response["resourceType"] == "Task"
    assert response["status"] == "requested"
    assert response["intent"] == "order"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_tasks(mock_fhir_server):  # noqa: F811
    """Test searching for Task resources."""
    search_params = SearchTaskInput(
        patient="test-patient-1",
        status="requested"
    )
    
    results = await search_tasks(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "Task"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"
        assert resource["status"] == "requested"


@pytest.mark.asyncio
async def test_create_communication(mock_fhir_server):  # noqa: F811
    """Test creating a Communication resource."""
    communication_data = CreateCommunicationInput(
        patient_id="test-patient-1",
        status="preparation",
        priority="routine",
        category=[{
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/communication-category",
                "code": "alert",
                "display": "Alert"
            }]
        }],
        payload=[{
            "contentString": "Please schedule follow up appointment"
        }]
    )
    
    response = await create_communication(mock_fhir_server, communication_data)
    assert response["resourceType"] == "Communication"
    assert response["status"] == "preparation"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_communications(mock_fhir_server):  # noqa: F811
    """Test searching for Communication resources."""
    search_params = SearchCommunicationInput(
        patient="test-patient-1",
        status="preparation"
    )
    
    results = await search_communications(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "Communication"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"
        assert resource["status"] == "preparation"


@pytest.mark.asyncio
async def test_create_communication_request(mock_fhir_server):  # noqa: F811
    """Test creating a CommunicationRequest resource."""
    request_data = CreateCommunicationRequestInput(
        patient_id="test-patient-1",
        status="active",
        priority="routine",
        category=[{
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/communication-category",
                "code": "notification",
                "display": "Notification"
            }]
        }],
        payload=[{
            "contentString": "Please contact patient for follow up"
        }],
        recipient=[{
            "reference": "Practitioner/test-practitioner-1"
        }]
    )
    
    response = await create_communication_request(mock_fhir_server, request_data)
    assert response["resourceType"] == "CommunicationRequest"
    assert response["status"] == "active"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_communication_requests(mock_fhir_server):  # noqa: F811
    """Test searching for CommunicationRequest resources."""
    search_params = SearchCommunicationRequestInput(
        patient="test-patient-1",
        status="active"
    )
    
    results = await search_communication_requests(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "CommunicationRequest"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"
        assert resource["status"] == "active"


@pytest.mark.asyncio
async def test_create_referral_request(mock_fhir_server):  # noqa: F811
    """Test creating a ReferralRequest resource."""
    request_data = CreateReferralRequestInput(
        patient_id="test-patient-1",
        status="active",
        intent="order",
        type={
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "306206005",
                "display": "Referral to service"
            }]
        },
        serviceRequested=[{
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "185389009",
                "display": "Follow up visit"
            }]
        }],
        requester={
            "reference": "Practitioner/test-practitioner-1"
        }
    )
    
    response = await create_referral_request(mock_fhir_server, request_data)
    assert response["resourceType"] == "ReferralRequest"
    assert response["status"] == "active"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_referral_requests(mock_fhir_server):  # noqa: F811
    """Test searching for ReferralRequest resources."""
    search_params = SearchReferralRequestInput(
        patient="test-patient-1",
        status="active"
    )
    
    results = await search_referral_requests(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "ReferralRequest"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"
        assert resource["status"] == "active"