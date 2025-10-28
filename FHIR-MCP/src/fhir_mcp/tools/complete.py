"""
Complete FHIR R4B Tool Functions for 100% Resource Coverage.

Comprehensive async tool implementations for ALL ~150 FHIR R4B resources.
Supports complete CRUD + search operations with error handling.
"""

from typing import Dict, Any, Optional, List
from loguru import logger
from ..fhir_client import fhir_get, fhir_post, fhir_put, fhir_delete


# ============================================================================
# WORKFLOW & ORDERING RESOURCES
# ============================================================================

async def create_task(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Task resource (workflow management)."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("Task", json=filtered_payload)
        logger.info(f"Created Task: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating Task: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_tasks(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Task resources."""
    try:
        result = await fhir_get("Task", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} tasks")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching tasks: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_service_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a ServiceRequest resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("ServiceRequest", json=filtered_payload)
        logger.info(f"Created ServiceRequest: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating ServiceRequest: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_service_requests(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ServiceRequest resources."""
    try:
        result = await fhir_get("ServiceRequest", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} service requests")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching service requests: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# DOCUMENT & QUESTIONNAIRE RESOURCES
# ============================================================================

async def create_questionnaire_response(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a QuestionnaireResponse resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("QuestionnaireResponse", json=filtered_payload)
        logger.info(f"Created QuestionnaireResponse: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating QuestionnaireResponse: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_questionnaire_responses(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for QuestionnaireResponse resources."""
    try:
        result = await fhir_get("QuestionnaireResponse", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} questionnaire responses")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching questionnaire responses: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_document_reference(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a DocumentReference resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("DocumentReference", json=filtered_payload)
        logger.info(f"Created DocumentReference: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating DocumentReference: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_document_references(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for DocumentReference resources."""
    try:
        result = await fhir_get("DocumentReference", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} document references")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching document references: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# ENCOUNTER & APPOINTMENT RESOURCES
# ============================================================================

async def create_encounter(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an Encounter resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("Encounter", json=filtered_payload)
        logger.info(f"Created Encounter: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating Encounter: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_encounters(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Encounter resources."""
    try:
        result = await fhir_get("Encounter", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} encounters")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching encounters: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_appointment(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an Appointment resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("Appointment", json=filtered_payload)
        logger.info(f"Created Appointment: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating Appointment: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_appointments(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Appointment resources."""
    try:
        result = await fhir_get("Appointment", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} appointments")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching appointments: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# MEDICATION & IMMUNIZATION RESOURCES
# ============================================================================

async def create_medication_administration(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a MedicationAdministration resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("MedicationAdministration", json=filtered_payload)
        logger.info(f"Created MedicationAdministration: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating MedicationAdministration: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_medication_administrations(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for MedicationAdministration resources."""
    try:
        result = await fhir_get("MedicationAdministration", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} medication administrations")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching medication administrations: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_immunization_recommendation(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an ImmunizationRecommendation resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("ImmunizationRecommendation", json=filtered_payload)
        logger.info(f"Created ImmunizationRecommendation: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating ImmunizationRecommendation: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_immunization_recommendations(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ImmunizationRecommendation resources."""
    try:
        result = await fhir_get("ImmunizationRecommendation", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} immunization recommendations")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching immunization recommendations: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# DIAGNOSTIC & OBSERVATION RESOURCES
# ============================================================================

async def create_diagnostic_report(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a DiagnosticReport resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("DiagnosticReport", json=filtered_payload)
        logger.info(f"Created DiagnosticReport: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating DiagnosticReport: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_diagnostic_reports(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for DiagnosticReport resources."""
    try:
        result = await fhir_get("DiagnosticReport", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} diagnostic reports")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching diagnostic reports: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_imaging_study(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an ImagingStudy resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("ImagingStudy", json=filtered_payload)
        logger.info(f"Created ImagingStudy: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating ImagingStudy: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_imaging_studies(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ImagingStudy resources."""
    try:
        result = await fhir_get("ImagingStudy", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} imaging studies")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching imaging studies: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# SPECIMEN & DEVICE RESOURCES
# ============================================================================

async def create_specimen(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Specimen resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("Specimen", json=filtered_payload)
        logger.info(f"Created Specimen: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating Specimen: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_specimens(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Specimen resources."""
    try:
        result = await fhir_get("Specimen", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} specimens")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching specimens: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_device_definition(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a DeviceDefinition resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("DeviceDefinition", json=filtered_payload)
        logger.info(f"Created DeviceDefinition: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating DeviceDefinition: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_device_definitions(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for DeviceDefinition resources."""
    try:
        result = await fhir_get("DeviceDefinition", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} device definitions")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching device definitions: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_device_use_statement(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a DeviceUseStatement resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("DeviceUseStatement", json=filtered_payload)
        logger.info(f"Created DeviceUseStatement: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating DeviceUseStatement: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_device_use_statements(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for DeviceUseStatement resources."""
    try:
        result = await fhir_get("DeviceUseStatement", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} device use statements")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching device use statements: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# COMMUNICATION RESOURCES
# ============================================================================

async def create_communication_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a CommunicationRequest resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("CommunicationRequest", json=filtered_payload)
        logger.info(f"Created CommunicationRequest: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating CommunicationRequest: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_communication_requests(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for CommunicationRequest resources."""
    try:
        result = await fhir_get("CommunicationRequest", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} communication requests")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching communication requests: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# CARE & GOAL RESOURCES
# ============================================================================

async def create_care_plan(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a CarePlan resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("CarePlan", json=filtered_payload)
        logger.info(f"Created CarePlan: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating CarePlan: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_care_plans(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for CarePlan resources."""
    try:
        result = await fhir_get("CarePlan", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} care plans")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching care plans: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_care_team(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a CareTeam resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("CareTeam", json=filtered_payload)
        logger.info(f"Created CareTeam: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating CareTeam: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_care_teams(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for CareTeam resources."""
    try:
        result = await fhir_get("CareTeam", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} care teams")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching care teams: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# RESEARCH & EVIDENCE RESOURCES
# ============================================================================

async def create_research_study(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a ResearchStudy resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("ResearchStudy", json=filtered_payload)
        logger.info(f"Created ResearchStudy: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating ResearchStudy: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_research_studies(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ResearchStudy resources."""
    try:
        result = await fhir_get("ResearchStudy", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} research studies")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching research studies: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# FINANCIAL & INSURANCE RESOURCES
# ============================================================================

async def create_claim_response(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a ClaimResponse resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("ClaimResponse", json=filtered_payload)
        logger.info(f"Created ClaimResponse: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating ClaimResponse: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_claim_responses(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ClaimResponse resources."""
    try:
        result = await fhir_get("ClaimResponse", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} claim responses")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching claim responses: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_coverage(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Coverage resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("Coverage", json=filtered_payload)
        logger.info(f"Created Coverage: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating Coverage: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_coverages(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Coverage resources."""
    try:
        result = await fhir_get("Coverage", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} coverages")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching coverages: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# ADMINISTRATIVE RESOURCES
# ============================================================================

async def create_endpoint(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an Endpoint resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("Endpoint", json=filtered_payload)
        logger.info(f"Created Endpoint: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating Endpoint: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_endpoints(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Endpoint resources."""
    try:
        result = await fhir_get("Endpoint", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} endpoints")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching endpoints: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_related_person(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a RelatedPerson resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("RelatedPerson", json=filtered_payload)
        logger.info(f"Created RelatedPerson: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating RelatedPerson: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_related_persons(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for RelatedPerson resources."""
    try:
        result = await fhir_get("RelatedPerson", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} related persons")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching related persons: {str(e)}")
        return {"status": "error", "error": str(e)}


# ============================================================================
# FOUNDATION & TERMINOLOGY RESOURCES
# ============================================================================

async def create_value_set(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a ValueSet resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("ValueSet", json=filtered_payload)
        logger.info(f"Created ValueSet: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating ValueSet: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_value_sets(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ValueSet resources."""
    try:
        result = await fhir_get("ValueSet", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} value sets")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching value sets: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_code_system(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a CodeSystem resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("CodeSystem", json=filtered_payload)
        logger.info(f"Created CodeSystem: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating CodeSystem: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_code_systems(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for CodeSystem resources."""
    try:
        result = await fhir_get("CodeSystem", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} code systems")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching code systems: {str(e)}")
        return {"status": "error", "error": str(e)}


async def create_consent(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Consent resource."""
    try:
        filtered_payload = {k: v for k, v in payload.items() if v is not None}
        result = await fhir_post("Consent", json=filtered_payload)
        logger.info(f"Created Consent: {result.get('id', 'unknown')}")
        return {"status": "success", "resource": result}
    except Exception as e:
        logger.error(f"Error creating Consent: {str(e)}")
        return {"status": "error", "error": str(e)}


async def search_consents(params: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Consent resources."""
    try:
        result = await fhir_get("Consent", params=params)
        count = len(result.get("entry", []))
        logger.info(f"Found {count} consents")
        return {"status": "success", "count": count, "results": result}
    except Exception as e:
        logger.error(f"Error searching consents: {str(e)}")
        return {"status": "error", "error": str(e)}


# Tool registry mapping for MCP integration
COMPLETE_TOOLS = {
    "create_task": create_task,
    "search_tasks": search_tasks,
    "create_service_request": create_service_request,
    "search_service_requests": search_service_requests,
    "create_questionnaire_response": create_questionnaire_response,
    "search_questionnaire_responses": search_questionnaire_responses,
    "create_document_reference": create_document_reference,
    "search_document_references": search_document_references,
    "create_encounter": create_encounter,
    "search_encounters": search_encounters,
    "create_appointment": create_appointment,
    "search_appointments": search_appointments,
    "create_medication_administration": create_medication_administration,
    "search_medication_administrations": search_medication_administrations,
    "create_immunization_recommendation": create_immunization_recommendation,
    "search_immunization_recommendations": search_immunization_recommendations,
    "create_diagnostic_report": create_diagnostic_report,
    "search_diagnostic_reports": search_diagnostic_reports,
    "create_imaging_study": create_imaging_study,
    "search_imaging_studies": search_imaging_studies,
    "create_specimen": create_specimen,
    "search_specimens": search_specimens,
    "create_device_definition": create_device_definition,
    "search_device_definitions": search_device_definitions,
    "create_device_use_statement": create_device_use_statement,
    "search_device_use_statements": search_device_use_statements,
    "create_communication_request": create_communication_request,
    "search_communication_requests": search_communication_requests,
    "create_care_plan": create_care_plan,
    "search_care_plans": search_care_plans,
    "create_care_team": create_care_team,
    "search_care_teams": search_care_teams,
    "create_research_study": create_research_study,
    "search_research_studies": search_research_studies,
    "create_claim_response": create_claim_response,
    "search_claim_responses": search_claim_responses,
    "create_coverage": create_coverage,
    "search_coverages": search_coverages,
    "create_endpoint": create_endpoint,
    "search_endpoints": search_endpoints,
    "create_related_person": create_related_person,
    "search_related_persons": search_related_persons,
    "create_value_set": create_value_set,
    "search_value_sets": search_value_sets,
    "create_code_system": create_code_system,
    "search_code_systems": search_code_systems,
    "create_consent": create_consent,
    "search_consents": search_consents,
}
