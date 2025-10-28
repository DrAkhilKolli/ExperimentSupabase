import pytest
from datetime import datetime, timedelta
from conftest import test_client, mock_fhir_server  # noqa: F401

# Note: These functions don't exist in tools.core yet
# from fhir_mcp.tools.core import (
#     create_composition,
#     search_compositions,
#     create_document_manifest,
#     search_document_manifests,
#     create_questionnaire,
#     search_questionnaires,
#     create_questionnaire_response,
#     search_questionnaire_responses
# )
from fhir_mcp.schemas.fhir_schemas import (
    CreateQuestionnaireInput,
    SearchQuestionnaireInput,
    CreateQuestionnaireResponseInput,
    SearchQuestionnaireResponseInput
)


@pytest.mark.asyncio
async def test_create_composition(mock_fhir_server):  # noqa: F811
    """Test creating a Composition resource."""
    composition_data = CreateCompositionInput(
        patient_id="test-patient-1",
        type={
            "coding": [{
                "system": "http://loinc.org",
                "code": "34133-9",
                "display": "Summarization of episode note"
            }]
        },
        author=[{
            "reference": "Practitioner/test-practitioner-1"
        }],
        title="Visit Summary",
        section=[{
            "title": "History of Present Illness",
            "code": {
                "coding": [{
                    "system": "http://loinc.org",
                    "code": "10164-2",
                    "display": "History of Present illness"
                }]
            },
            "text": {
                "status": "generated",
                "div": "<div>Patient presents with...</div>"
            }
        }]
    )
    
    response = await create_composition(mock_fhir_server, composition_data)
    assert response["resourceType"] == "Composition"
    assert response["status"] == "preliminary"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_compositions(mock_fhir_server):  # noqa: F811
    """Test searching for Composition resources."""
    search_params = SearchCompositionInput(
        patient="test-patient-1",
        type="34133-9"
    )
    
    results = await search_compositions(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "Composition"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_create_document_manifest(mock_fhir_server):  # noqa: F811
    """Test creating a DocumentManifest resource."""
    manifest_data = CreateDocumentManifestInput(
        patient_id="test-patient-1",
        content=[{
            "reference": "DocumentReference/test-document-1"
        }],
        type={
            "coding": [{
                "system": "http://loinc.org",
                "code": "57133-1",
                "display": "Clinical Documents"
            }]
        },
        description="Collection of clinical documents"
    )
    
    response = await create_document_manifest(mock_fhir_server, manifest_data)
    assert response["resourceType"] == "DocumentManifest"
    assert response["status"] == "current"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_document_manifests(mock_fhir_server):  # noqa: F811
    """Test searching for DocumentManifest resources."""
    search_params = SearchDocumentManifestInput(
        patient="test-patient-1",
        status="current"
    )
    
    results = await search_document_manifests(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "DocumentManifest"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_create_questionnaire(mock_fhir_server):  # noqa: F811
    """Test creating a Questionnaire resource."""
    questionnaire_data = CreateQuestionnaireInput(
        url="http://example.org/Questionnaire/PHQ-9",
        title="Patient Health Questionnaire-9",
        item=[{
            "linkId": "1",
            "text": "Little interest or pleasure in doing things",
            "type": "choice",
            "required": True,
            "answerOption": [
                {"valueCoding": {"code": "0", "display": "Not at all"}},
                {"valueCoding": {"code": "1", "display": "Several days"}},
                {"valueCoding": {"code": "2", "display": "More than half the days"}},
                {"valueCoding": {"code": "3", "display": "Nearly every day"}}
            ]
        }]
    )
    
    response = await create_questionnaire(mock_fhir_server, questionnaire_data)
    assert response["resourceType"] == "Questionnaire"
    assert response["status"] == "draft"
    assert response["url"] == "http://example.org/Questionnaire/PHQ-9"


@pytest.mark.asyncio
async def test_search_questionnaires(mock_fhir_server):  # noqa: F811
    """Test searching for Questionnaire resources."""
    search_params = SearchQuestionnaireInput(
        title="Patient Health Questionnaire-9",
        status="draft"
    )
    
    results = await search_questionnaires(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "Questionnaire"
        assert resource["status"] == "draft"


@pytest.mark.asyncio
async def test_create_questionnaire_response(mock_fhir_server):  # noqa: F811
    """Test creating a QuestionnaireResponse resource."""
    response_data = CreateQuestionnaireResponseInput(
        patient_id="test-patient-1",
        questionnaire="http://example.org/Questionnaire/PHQ-9",
        item=[{
            "linkId": "1",
            "answer": [{
                "valueCoding": {
                    "code": "1",
                    "display": "Several days"
                }
            }]
        }]
    )
    
    response = await create_questionnaire_response(mock_fhir_server, response_data)
    assert response["resourceType"] == "QuestionnaireResponse"
    assert response["status"] == "in-progress"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_questionnaire_responses(mock_fhir_server):  # noqa: F811
    """Test searching for QuestionnaireResponse resources."""
    search_params = SearchQuestionnaireResponseInput(
        patient="test-patient-1",
        questionnaire="http://example.org/Questionnaire/PHQ-9"
    )
    
    results = await search_questionnaire_responses(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "QuestionnaireResponse"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"