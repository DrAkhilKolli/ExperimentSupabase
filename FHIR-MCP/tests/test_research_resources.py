import pytest
from datetime import datetime, timedelta
from conftest import test_client, mock_fhir_server  # noqa: F401

# Note: These functions don't exist in tools.core yet
# from fhir_mcp.tools.core import (
#     create_evidence_report,
#     search_evidence_reports,
#     create_risk_assessment,
#     search_risk_assessments
# )
# from fhir_mcp.schemas.fhir_schemas import (
#     CreateEvidenceReportInput,
#     SearchEvidenceReportInput,
#     CreateRiskAssessmentInput,
#     SearchRiskAssessmentInput
# )


@pytest.mark.asyncio
async def test_create_evidence_report(mock_fhir_server):  # noqa: F811
    """Test creating an EvidenceReport resource."""
    report_data = CreateEvidenceReportInput(
        type={
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/evidence-report-type",
                "code": "systematic-review",
                "display": "Systematic Review"
            }]
        },
        title="Effectiveness of Treatment X for Condition Y",
        section=[{
            "title": "Methods",
            "text": {
                "status": "generated",
                "div": "<div>Systematic review methods...</div>"
            }
        }, {
            "title": "Results",
            "text": {
                "status": "generated",
                "div": "<div>Key findings...</div>"
            }
        }]
    )
    
    response = await create_evidence_report(mock_fhir_server, report_data)
    assert response["resourceType"] == "EvidenceReport"
    assert response["status"] == "draft"
    assert response["title"] == "Effectiveness of Treatment X for Condition Y"


@pytest.mark.asyncio
async def test_search_evidence_reports(mock_fhir_server):  # noqa: F811
    """Test searching for EvidenceReport resources."""
    search_params = SearchEvidenceReportInput(
        type="systematic-review",
        status="draft"
    )
    
    results = await search_evidence_reports(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "EvidenceReport"
        assert resource["status"] == "draft"


@pytest.mark.asyncio
async def test_create_risk_assessment(mock_fhir_server):  # noqa: F811
    """Test creating a RiskAssessment resource."""
    assessment_data = CreateRiskAssessmentInput(
        patient_id="test-patient-1",
        status="preliminary",
        method={
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "715515001",
                "display": "Heart disease risk assessment"
            }]
        },
        prediction=[{
            "outcome": {
                "coding": [{
                    "system": "http://snomed.info/sct",
                    "code": "22298006",
                    "display": "Myocardial infarction"
                }]
            },
            "probabilityDecimal": 0.15,
            "whenRange": {
                "low": {
                    "value": 1,
                    "unit": "year",
                    "system": "http://unitsofmeasure.org",
                    "code": "a"
                },
                "high": {
                    "value": 5,
                    "unit": "year",
                    "system": "http://unitsofmeasure.org",
                    "code": "a"
                }
            }
        }]
    )
    
    response = await create_risk_assessment(mock_fhir_server, assessment_data)
    assert response["resourceType"] == "RiskAssessment"
    assert response["status"] == "preliminary"
    assert response["subject"]["reference"] == "Patient/test-patient-1"


@pytest.mark.asyncio
async def test_search_risk_assessments(mock_fhir_server):  # noqa: F811
    """Test searching for RiskAssessment resources."""
    search_params = SearchRiskAssessmentInput(
        patient="test-patient-1",
        status="preliminary"
    )
    
    results = await search_risk_assessments(mock_fhir_server, search_params)
    assert len(results) > 0
    for entry in results:
        resource = entry["resource"]
        assert resource["resourceType"] == "RiskAssessment"
        assert resource["subject"]["reference"] == "Patient/test-patient-1"
        assert resource["status"] == "preliminary"