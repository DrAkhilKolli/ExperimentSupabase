import pytest

from fhir_mcp.cds_service import (
    CDSService,
    ClinicalRule,
    CDSHookType,
    CDSRequest,
    CDSContext,
    IndicatorType,
    MLFeature,
    MLFeatureSource,
    MachineLearningModelConfig,
)


@pytest.mark.asyncio
async def test_ml_rule_produces_card_when_probability_above_threshold():
    service = CDSService()
    ml_rule = ClinicalRule(
        id="test-ml-high",
        name="Test ML High",
        description="High probability test rule",
        hook=CDSHookType.PATIENT_VIEW,
        card_template={
            "summary": "ML Alert ({probability_percent})",
            "detail": "Probability: {probability_percent}",
            "indicator": IndicatorType.WARNING,
            "source": {"label": "Unit Test"}
        },
        ml_model=MachineLearningModelConfig(
            bias=-5.0,
            threshold=0.5,
            features=[
                MLFeature(
                    name="age_years",
                    source=MLFeatureSource.AGE,
                    weight=0.1,
                    default=0.0
                )
            ]
        )
    )
    service.register_rule(ml_rule)

    request = CDSRequest(
        hook=CDSHookType.PATIENT_VIEW.value,
        hookInstance="test-hook-instance-1",
        context=CDSContext(userId="Practitioner/1", patientId="123"),
        prefetch={
            "patient": {"resourceType": "Patient", "id": "123", "birthDate": "1950-01-01"},
            "conditions": {"resourceType": "Bundle", "entry": []},
            "observations": {"resourceType": "Bundle", "entry": []}
        }
    )

    response = await service.invoke_hook("patient-view", request)
    summaries = [card.summary for card in response.cards]
    assert any(summary.startswith("ML Alert") for summary in summaries)


@pytest.mark.asyncio
async def test_ml_rule_suppressed_when_probability_below_threshold():
    service = CDSService()
    ml_rule = ClinicalRule(
        id="test-ml-low",
        name="Test ML Low",
        description="Low probability test rule",
        hook=CDSHookType.PATIENT_VIEW,
        card_template={
            "summary": "ML Alert ({probability_percent})",
            "detail": "Probability: {probability_percent}",
            "indicator": IndicatorType.WARNING,
            "source": {"label": "Unit Test"}
        },
        ml_model=MachineLearningModelConfig(
            bias=-5.0,
            threshold=0.9,
            features=[
                MLFeature(
                    name="age_years",
                    source=MLFeatureSource.AGE,
                    weight=0.05,
                    default=0.0
                )
            ]
        )
    )
    service.register_rule(ml_rule)

    request = CDSRequest(
        hook=CDSHookType.PATIENT_VIEW.value,
        hookInstance="test-hook-instance-2",
        context=CDSContext(userId="Practitioner/1", patientId="456"),
        prefetch={
            "patient": {"resourceType": "Patient", "id": "456", "birthDate": "1995-01-01"},
            "conditions": {"resourceType": "Bundle", "entry": []},
            "observations": {"resourceType": "Bundle", "entry": []}
        }
    )

    response = await service.invoke_hook("patient-view", request)
    summaries = [card.summary for card in response.cards]
    assert not any(summary.startswith("ML Alert") for summary in summaries)
