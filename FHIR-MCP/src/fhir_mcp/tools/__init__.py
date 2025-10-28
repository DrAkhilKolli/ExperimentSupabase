"""FHIR tool registry helpers used by the MCP server."""

from __future__ import annotations

from typing import Any, Dict

from . import core, additional, complete, generated_operations as gen_ops, terminology_tools
from .. import schemas, schemas_additional
from ..schemas import (
    fhir_schemas as schemas_fhir,
    clinical as schemas_clinical,
    medication as schemas_medication,
    financial as schemas_financial,
    research as schemas_research,
    complete_resources,
    phase1_clinical,
    phase1_base_workflow,
    phase1_requests_supplies,
    phase2_financial,
    phase3_specialized_clinical,
    terminology_schemas,
)


def build_tool_registry() -> Dict[str, Dict[str, Any]]:
    """Construct the MCP tool registry mapping names to handlers."""
    return {
        # Core Resource Operations
        "readPatient": {
            "func": lambda payload: core.read_resource("Patient", payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updatePatient": {
            "func": lambda payload: core.update_resource("Patient", payload["id"], payload["data"]),
            "requires_validation": True,
            "input_schema": schemas.ResourceUpdateInput.model_json_schema(),
        },
        "deletePatient": {
            "func": lambda payload: core.delete_resource("Patient", payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },

        # Administrative Operations
        "createLocation": {
            "func": core.create_location,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateLocationInput.model_json_schema(),
        },
        "searchLocations": {
            "func": core.search_locations,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchLocationInput.model_json_schema(),
        },
        "createSchedule": {
            "func": core.create_schedule,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateScheduleInput.model_json_schema(),
        },
        "searchSchedules": {
            "func": core.search_schedules,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchScheduleInput.model_json_schema(),
        },
        "createSlot": {
            "func": core.create_slot,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateSlotInput.model_json_schema(),
        },
        "searchSlots": {
            "func": core.search_slots,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchSlotInput.model_json_schema(),
        },
        "createAppointment": {
            "func": core.create_appointment,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateAppointmentInput.model_json_schema(),
        },
        "searchAppointments": {
            "func": core.search_appointments,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchAppointmentInput.model_json_schema(),
        },

        # Clinical Operations
        "createObservation": {
            "func": core.create_observation,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateObservationInput.model_json_schema(),
        },
        "searchObservations": {
            "func": core.search_observations,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchObservationInput.model_json_schema(),
        },
        "getObservations": {
            "func": core.search_observations,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchObservationInput.model_json_schema(),
        },
        "createEncounter": {
            "func": core.create_encounter,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateEncounterInput.model_json_schema(),
        },
        "searchEncounters": {
            "func": core.search_encounters,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchEncounterInput.model_json_schema(),
        },
        "createCondition": {
            "func": core.create_condition,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateConditionInput.model_json_schema(),
        },
        "searchConditions": {
            "func": core.search_conditions,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchConditionInput.model_json_schema(),
        },
        "createAllergyIntolerance": {
            "func": core.create_allergy_intolerance,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateAllergyIntoleranceInput.model_json_schema(),
        },
        "searchAllergyIntolerances": {
            "func": core.search_allergy_intolerances,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchAllergyIntoleranceInput.model_json_schema(),
        },
        "createProcedure": {
            "func": core.create_procedure,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateProcedureInput.model_json_schema(),
        },
        "searchProcedures": {
            "func": core.search_procedures,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchProcedureInput.model_json_schema(),
        },
        "createDiagnosticReport": {
            "func": core.create_diagnostic_report,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateDiagnosticReportInput.model_json_schema(),
        },
        "searchDiagnosticReports": {
            "func": core.search_diagnostic_reports,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchDiagnosticReportInput.model_json_schema(),
        },
        "createCarePlan": {
            "func": core.create_care_plan,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateCarePlanInput.model_json_schema(),
        },
        "searchCarePlans": {
            "func": core.search_care_plans,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchCarePlanInput.model_json_schema(),
        },
        "createServiceRequest": {
            "func": core.create_service_request,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateServiceRequestInput.model_json_schema(),
        },
        "searchServiceRequests": {
            "func": core.search_service_requests,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchServiceRequestInput.model_json_schema(),
        },

        # Foundation Operations
        "createDocumentReference": {
            "func": additional.create_document_reference,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateDocumentReferenceInput.model_json_schema(),
        },
        "searchDocumentReferences": {
            "func": additional.search_document_references,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchDocumentReferenceInput.model_json_schema(),
        },
        "createBinary": {
            "func": core.create_binary,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateBinaryInput.model_json_schema(),
        },
        "searchBinaries": {
            "func": core.search_binaries,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchBinaryInput.model_json_schema(),
        },

        # Medication Operations
        "createMedicationRequest": {
            "func": core.create_medication_request,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateMedicationRequestInput.model_json_schema(),
        },
        "searchMedicationRequests": {
            "func": core.search_medication_requests,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchMedicationRequestInput.model_json_schema(),
        },
        "createMedicationAdministration": {
            "func": core.create_medication_administration,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateMedicationAdministrationInput.model_json_schema(),
        },
        "searchMedicationAdministrations": {
            "func": core.search_medication_administrations,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchMedicationAdministrationInput.model_json_schema(),
        },
        "createMedicationDispense": {
            "func": core.create_medication_dispense,
            "requires_validation": True,
            "input_schema": schemas_medication.CreateMedicationDispenseInput.model_json_schema(),
        },
        "searchMedicationDispenses": {
            "func": core.search_medication_dispenses,
            "requires_validation": False,
            "input_schema": schemas_medication.SearchMedicationDispenseInput.model_json_schema(),
        },
        "readMedicationDispense": {
            "func": lambda payload: core.read_medication_dispense(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateMedicationDispense": {
            "func": lambda payload: core.update_medication_dispense(payload["id"], payload["data"]),
            "requires_validation": True,
            "input_schema": schemas.ResourceUpdateInput.model_json_schema(),
        },
        "deleteMedicationDispense": {
            "func": lambda payload: core.delete_medication_dispense(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "createMedicationStatement": {
            "func": core.create_medication_statement,
            "requires_validation": True,
            "input_schema": schemas_medication.CreateMedicationStatementInput.model_json_schema(),
        },
        "searchMedicationStatements": {
            "func": core.search_medication_statements,
            "requires_validation": False,
            "input_schema": schemas_medication.SearchMedicationStatementInput.model_json_schema(),
        },
        "readMedicationStatement": {
            "func": lambda payload: core.read_medication_statement(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateMedicationStatement": {
            "func": lambda payload: core.update_medication_statement(payload["id"], payload["data"]),
            "requires_validation": True,
            "input_schema": schemas.ResourceUpdateInput.model_json_schema(),
        },
        "deleteMedicationStatement": {
            "func": lambda payload: core.delete_medication_statement(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },

        # Questionnaire Operations
        "createQuestionnaire": {
            "func": core.create_questionnaire,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateQuestionnaireInput.model_json_schema(),
        },
        "searchQuestionnaires": {
            "func": core.search_questionnaires,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchQuestionnaireInput.model_json_schema(),
        },
        "createQuestionnaireResponse": {
            "func": core.create_questionnaire_response,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateQuestionnaireResponseInput.model_json_schema(),
        },
        "searchQuestionnaireResponses": {
            "func": core.search_questionnaire_responses,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchQuestionnaireResponseInput.model_json_schema(),
        },

        # Search Operations
        "searchPatient": {
            "func": core.search_patients,
            "requires_validation": False,
            "input_schema": schemas.SearchPatientInput.model_json_schema(),
        },
        "searchPractitioner": {
            "func": core.search_practitioners,
            "requires_validation": False,
            "input_schema": schemas.SearchPractitionerInput.model_json_schema(),
        },
        "searchOrganization": {
            "func": core.search_organizations,
            "requires_validation": False,
            "input_schema": schemas.SearchOrganizationInput.model_json_schema(),
        },

        # Terminology Operations
        "expandValueSet": {
            "func": core.expand_value_set,
            "requires_validation": False,
            "input_schema": schemas_fhir.ValueSetExpandInput.model_json_schema(),
        },
        "lookupCode": {
            "func": core.lookup_code,
            "requires_validation": False,
            "input_schema": schemas_fhir.CodeSystemLookupInput.model_json_schema(),
        },
        "validateCode": {
            "func": core.validate_code_in_value_set,
            "requires_validation": False,
            "input_schema": schemas_fhir.ValueSetValidateCodeInput.model_json_schema(),
        },
        "subsumesCode": {
            "func": core.subsumes_code_check,
            "requires_validation": False,
            "input_schema": schemas_fhir.CodeSystemSubsumesInput.model_json_schema(),
        },
        "translateCode": {
            "func": core.translate_code,
            "requires_validation": False,
            "input_schema": schemas_fhir.ConceptMapTranslateInput.model_json_schema(),
        },
        "batchExpandValueSets": {
            "func": core.batch_expand_value_sets,
            "requires_validation": False,
            "input_schema": schemas_fhir.BatchExpandInput.model_json_schema(),
        },
        "batchValidateCodes": {
            "func": core.batch_validate_codes,
            "requires_validation": False,
            "input_schema": schemas_fhir.BatchValidateInput.model_json_schema(),
        },
        "createConceptMap": {
            "func": core.create_concept_map,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateConceptMapInput.model_json_schema(),
        },
        "searchConceptMaps": {
            "func": core.search_concept_maps,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchConceptMapInput.model_json_schema(),
        },

        # Bulk Operations
        "bulkExport": {
            "func": core.bulk_export_resources,
            "requires_validation": False,
            "input_schema": schemas.BulkExportInput.model_json_schema(),
        },
        "transaction": {
            "func": core.execute_transaction,
            "requires_validation": True,
            "input_schema": schemas.TransactionInput.model_json_schema(),
        },

        # Composition Operations
        "createComposition": {
            "func": core.create_composition,
            "requires_validation": True,
            "input_schema": schemas_clinical.CreateCompositionInput.model_json_schema(),
        },
        "searchCompositions": {
            "func": core.search_compositions,
            "requires_validation": False,
            "input_schema": schemas_clinical.SearchCompositionInput.model_json_schema(),
        },
        "readComposition": {
            "func": lambda payload: core.read_composition(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateComposition": {
            "func": lambda payload: core.update_composition(payload["id"], payload["data"]),
            "requires_validation": True,
            "input_schema": schemas.ResourceUpdateInput.model_json_schema(),
        },
        "deleteComposition": {
            "func": lambda payload: core.delete_composition(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },

        # RiskAssessment Operations
        "createRiskAssessment": {
            "func": core.create_risk_assessment,
            "requires_validation": True,
            "input_schema": schemas_clinical.CreateRiskAssessmentInput.model_json_schema(),
        },
        "searchRiskAssessments": {
            "func": core.search_risk_assessments,
            "requires_validation": False,
            "input_schema": schemas_clinical.SearchRiskAssessmentInput.model_json_schema(),
        },
        "readRiskAssessment": {
            "func": lambda payload: core.read_risk_assessment(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateRiskAssessment": {
            "func": lambda payload: core.update_risk_assessment(payload["id"], payload["data"]),
            "requires_validation": True,
            "input_schema": schemas.ResourceUpdateInput.model_json_schema(),
        },
        "deleteRiskAssessment": {
            "func": lambda payload: core.delete_risk_assessment(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },

        # Invoice Operations
        "createInvoice": {
            "func": additional.create_invoice,
            "requires_validation": True,
            "input_schema": schemas_financial.CreateInvoiceInput.model_json_schema(),
        },
        "searchInvoices": {
            "func": additional.search_invoices,
            "requires_validation": False,
            "input_schema": schemas_financial.SearchInvoiceInput.model_json_schema(),
        },
        "readInvoice": {
            "func": lambda payload: core.read_invoice(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateInvoice": {
            "func": lambda payload: core.update_invoice(payload["id"], payload["data"]),
            "requires_validation": True,
            "input_schema": schemas.ResourceUpdateInput.model_json_schema(),
        },
        "deleteInvoice": {
            "func": lambda payload: core.delete_invoice(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },

        # ChargeItem Operations
        "createChargeItem": {
            "func": additional.create_charge_item,
            "requires_validation": True,
            "input_schema": schemas_financial.CreateChargeItemInput.model_json_schema(),
        },
        "searchChargeItems": {
            "func": additional.search_charge_items,
            "requires_validation": False,
            "input_schema": schemas_financial.SearchChargeItemInput.model_json_schema(),
        },
        "readChargeItem": {
            "func": lambda payload: core.read_charge_item(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateChargeItem": {
            "func": lambda payload: core.update_charge_item(payload["id"], payload["data"]),
            "requires_validation": True,
            "input_schema": schemas.ResourceUpdateInput.model_json_schema(),
        },
        "deleteChargeItem": {
            "func": lambda payload: core.delete_charge_item(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },

        # EvidenceReport Operations
        "createEvidenceReport": {
            "func": core.create_evidence_report,
            "requires_validation": True,
            "input_schema": schemas_research.CreateEvidenceReportInput.model_json_schema(),
        },
        "searchEvidenceReports": {
            "func": core.search_evidence_reports,
            "requires_validation": False,
            "input_schema": schemas_research.SearchEvidenceReportInput.model_json_schema(),
        },
        "readEvidenceReport": {
            "func": lambda payload: core.read_evidence_report(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateEvidenceReport": {
            "func": lambda payload: core.update_evidence_report(payload["id"], payload["data"]),
            "requires_validation": True,
            "input_schema": schemas.ResourceUpdateInput.model_json_schema(),
        },
        "deleteEvidenceReport": {
            "func": lambda payload: core.delete_evidence_report(payload["id"]),
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },

        # Additional Resource Operations
        "createClaim": {
            "func": additional.create_claim,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateClaimInput.model_json_schema(),
        },
        "searchClaims": {
            "func": additional.search_claims,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchClaimInput.model_json_schema(),
        },
        "createDevice": {
            "func": additional.create_device,
            "requires_validation": True,
            "input_schema": schemas_fhir.CreateDeviceInput.model_json_schema(),
        },
        "searchDevices": {
            "func": additional.search_devices,
            "requires_validation": False,
            "input_schema": schemas_fhir.SearchDeviceInput.model_json_schema(),
        },
        "createResearchStudy": {
            "func": additional.create_research_study,
            "requires_validation": True,
            "input_schema": schemas_additional.CreateResearchStudyInput.model_json_schema(),
        },
        "searchResearchStudies": {
            "func": additional.search_research_studies,
            "requires_validation": False,
            "input_schema": schemas_additional.SearchResearchStudyInput.model_json_schema(),
        },
        "createConsent": {
            "func": additional.create_consent,
            "requires_validation": True,
            "input_schema": schemas_additional.CreateConsentInput.model_json_schema(),
        },
        "searchConsents": {
            "func": additional.search_consents,
            "requires_validation": False,
            "input_schema": schemas_additional.SearchConsentInput.model_json_schema(),
        },
        
        # ============================================================================
        # COMPLETE RESOURCES - Extended FHIR R4B Coverage
        # ============================================================================
        "createTask": {
            "func": complete.create_task,
            "requires_validation": True,
            "input_schema": complete_resources.CreateTaskInput.model_json_schema(),
        },
        "searchTasks": {
            "func": complete.search_tasks,
            "requires_validation": False,
            "input_schema": complete_resources.SearchTaskInput.model_json_schema(),
        },
        "createServiceRequest": {
            "func": complete.create_service_request,
            "requires_validation": True,
            "input_schema": complete_resources.CreateServiceRequestInput.model_json_schema(),
        },
        "searchServiceRequests": {
            "func": complete.search_service_requests,
            "requires_validation": False,
            "input_schema": complete_resources.SearchServiceRequestInput.model_json_schema(),
        },
        "createQuestionnaireResponse": {
            "func": complete.create_questionnaire_response,
            "requires_validation": True,
            "input_schema": complete_resources.CreateQuestionnaireResponseInput.model_json_schema(),
        },
        "searchQuestionnaireResponses": {
            "func": complete.search_questionnaire_responses,
            "requires_validation": False,
            "input_schema": complete_resources.SearchQuestionnaireResponseInput.model_json_schema(),
        },
        "createDocumentReference": {
            "func": complete.create_document_reference,
            "requires_validation": True,
            "input_schema": complete_resources.CreateDocumentReferenceInput.model_json_schema(),
        },
        "searchDocumentReferences": {
            "func": complete.search_document_references,
            "requires_validation": False,
            "input_schema": complete_resources.SearchDocumentReferenceInput.model_json_schema(),
        },
        "createEncounter": {
            "func": complete.create_encounter,
            "requires_validation": True,
            "input_schema": complete_resources.CreateEncounterInput.model_json_schema(),
        },
        "searchEncounters": {
            "func": complete.search_encounters,
            "requires_validation": False,
            "input_schema": complete_resources.SearchEncounterInput.model_json_schema(),
        },
        "createAppointment": {
            "func": complete.create_appointment,
            "requires_validation": True,
            "input_schema": complete_resources.CreateAppointmentInput.model_json_schema(),
        },
        "searchAppointments": {
            "func": complete.search_appointments,
            "requires_validation": False,
            "input_schema": complete_resources.SearchAppointmentInput.model_json_schema(),
        },
        "createMedicationAdministration": {
            "func": complete.create_medication_administration,
            "requires_validation": True,
            "input_schema": complete_resources.CreateMedicationAdministrationInput.model_json_schema(),
        },
        "searchMedicationAdministrations": {
            "func": complete.search_medication_administrations,
            "requires_validation": False,
            "input_schema": complete_resources.SearchMedicationAdministrationInput.model_json_schema(),
        },
        "createImmunizationRecommendation": {
            "func": complete.create_immunization_recommendation,
            "requires_validation": True,
            "input_schema": complete_resources.CreateImmunizationRecommendationInput.model_json_schema(),
        },
        "searchImmunizationRecommendations": {
            "func": complete.search_immunization_recommendations,
            "requires_validation": False,
            "input_schema": complete_resources.SearchImmunizationRecommendationInput.model_json_schema(),
        },
        "createDiagnosticReport": {
            "func": complete.create_diagnostic_report,
            "requires_validation": True,
            "input_schema": complete_resources.CreateDiagnosticReportInput.model_json_schema(),
        },
        "searchDiagnosticReports": {
            "func": complete.search_diagnostic_reports,
            "requires_validation": False,
            "input_schema": complete_resources.SearchDiagnosticReportInput.model_json_schema(),
        },
        "createImagingStudy": {
            "func": complete.create_imaging_study,
            "requires_validation": True,
            "input_schema": complete_resources.CreateImagingStudyInput.model_json_schema(),
        },
        "searchImagingStudies": {
            "func": complete.search_imaging_studies,
            "requires_validation": False,
            "input_schema": complete_resources.SearchImagingStudyInput.model_json_schema(),
        },
        "createSpecimen": {
            "func": complete.create_specimen,
            "requires_validation": True,
            "input_schema": complete_resources.CreateSpecimenInput.model_json_schema(),
        },
        "searchSpecimens": {
            "func": complete.search_specimens,
            "requires_validation": False,
            "input_schema": complete_resources.SearchSpecimenInput.model_json_schema(),
        },
        "createDeviceDefinition": {
            "func": complete.create_device_definition,
            "requires_validation": True,
            "input_schema": complete_resources.CreateDeviceDefinitionInput.model_json_schema(),
        },
        "searchDeviceDefinitions": {
            "func": complete.search_device_definitions,
            "requires_validation": False,
            "input_schema": complete_resources.SearchDeviceDefinitionInput.model_json_schema(),
        },
        "createDeviceUseStatement": {
            "func": complete.create_device_use_statement,
            "requires_validation": True,
            "input_schema": complete_resources.CreateDeviceUseStatementInput.model_json_schema(),
        },
        "searchDeviceUseStatements": {
            "func": complete.search_device_use_statements,
            "requires_validation": False,
            "input_schema": complete_resources.SearchDeviceUseStatementInput.model_json_schema(),
        },
        "createCommunicationRequest": {
            "func": complete.create_communication_request,
            "requires_validation": True,
            "input_schema": complete_resources.CreateCommunicationRequestInput.model_json_schema(),
        },
        "searchCommunicationRequests": {
            "func": complete.search_communication_requests,
            "requires_validation": False,
            "input_schema": complete_resources.SearchCommunicationRequestInput.model_json_schema(),
        },
        "createCarePlan": {
            "func": complete.create_care_plan,
            "requires_validation": True,
            "input_schema": complete_resources.CreateCarePlanInput.model_json_schema(),
        },
        "searchCarePlans": {
            "func": complete.search_care_plans,
            "requires_validation": False,
            "input_schema": complete_resources.SearchCarePlanInput.model_json_schema(),
        },
        "createCareTeam": {
            "func": complete.create_care_team,
            "requires_validation": True,
            "input_schema": complete_resources.CreateCareTeamInput.model_json_schema(),
        },
        "searchCareTeams": {
            "func": complete.search_care_teams,
            "requires_validation": False,
            "input_schema": complete_resources.SearchCareTeamInput.model_json_schema(),
        },
        "createClaimResponse": {
            "func": complete.create_claim_response,
            "requires_validation": True,
            "input_schema": complete_resources.CreateClaimResponseInput.model_json_schema(),
        },
        "searchClaimResponses": {
            "func": complete.search_claim_responses,
            "requires_validation": False,
            "input_schema": complete_resources.SearchClaimResponseInput.model_json_schema(),
        },
        "createCoverage": {
            "func": complete.create_coverage,
            "requires_validation": True,
            "input_schema": complete_resources.CreateCoverageInput.model_json_schema(),
        },
        "searchCoverages": {
            "func": complete.search_coverages,
            "requires_validation": False,
            "input_schema": complete_resources.SearchCoverageInput.model_json_schema(),
        },
        "createEndpoint": {
            "func": complete.create_endpoint,
            "requires_validation": True,
            "input_schema": complete_resources.CreateEndpointInput.model_json_schema(),
        },
        "searchEndpoints": {
            "func": complete.search_endpoints,
            "requires_validation": False,
            "input_schema": complete_resources.SearchEndpointInput.model_json_schema(),
        },
        "createRelatedPerson": {
            "func": complete.create_related_person,
            "requires_validation": True,
            "input_schema": complete_resources.CreateRelatedPersonInput.model_json_schema(),
        },
        "searchRelatedPersons": {
            "func": complete.search_related_persons,
            "requires_validation": False,
            "input_schema": complete_resources.SearchRelatedPersonInput.model_json_schema(),
        },
        "createValueSet": {
            "func": complete.create_value_set,
            "requires_validation": True,
            "input_schema": complete_resources.CreateValueSetInput.model_json_schema(),
        },
        "searchValueSets": {
            "func": complete.search_value_sets,
            "requires_validation": False,
            "input_schema": complete_resources.SearchValueSetInput.model_json_schema(),
        },
        "createCodeSystem": {
            "func": complete.create_code_system,
            "requires_validation": True,
            "input_schema": complete_resources.CreateCodeSystemInput.model_json_schema(),
        },
        "searchCodeSystems": {
            "func": complete.search_code_systems,
            "requires_validation": False,
            "input_schema": complete_resources.SearchCodeSystemInput.model_json_schema(),
        },
        
        # =====================================================================
        # GENERATED OPERATIONS - Phase 1 (25 new resources, 195 operations)
        # Auto-generated from scripts/generate_fhir_tools.py
        # =====================================================================
        
        # Immunization Operations
        "createImmunization": {
            "func": gen_ops.create_immunization,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateImmunizationInput.model_json_schema(),
        },
        "readImmunization": {
            "func": gen_ops.read_immunization,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateImmunization": {
            "func": gen_ops.update_immunization,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateImmunizationInput.model_json_schema(),
        },
        "deleteImmunization": {
            "func": gen_ops.delete_immunization,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchImmunizations": {
            "func": gen_ops.search_immunization,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchImmunizationInput.model_json_schema(),
        },
        
        # Medication Operations
        "createMedication": {
            "func": gen_ops.create_medication,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateMedicationInput.model_json_schema(),
        },
        "readMedication": {
            "func": gen_ops.read_medication,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateMedication": {
            "func": gen_ops.update_medication,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateMedicationInput.model_json_schema(),
        },
        "deleteMedication": {
            "func": gen_ops.delete_medication,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchMedications": {
            "func": gen_ops.search_medication,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchMedicationInput.model_json_schema(),
        },
        
        # Goal Operations
        "createGoal": {
            "func": gen_ops.create_goal,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateGoalInput.model_json_schema(),
        },
        "readGoal": {
            "func": gen_ops.read_goal,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateGoal": {
            "func": gen_ops.update_goal,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateGoalInput.model_json_schema(),
        },
        "deleteGoal": {
            "func": gen_ops.delete_goal,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchGoals": {
            "func": gen_ops.search_goal,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchGoalInput.model_json_schema(),
        },
        
        # Communication Operations
        "createCommunication": {
            "func": gen_ops.create_communication,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateCommunicationInput.model_json_schema(),
        },
        "readCommunication": {
            "func": gen_ops.read_communication,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateCommunication": {
            "func": gen_ops.update_communication,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateCommunicationInput.model_json_schema(),
        },
        "deleteCommunication": {
            "func": gen_ops.delete_communication,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchCommunications": {
            "func": gen_ops.search_communication,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchCommunicationInput.model_json_schema(),
        },
        
        # FamilyMemberHistory Operations
        "createFamilyMemberHistory": {
            "func": gen_ops.create_familymemberhistory,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateFamilyMemberHistoryInput.model_json_schema(),
        },
        "readFamilyMemberHistory": {
            "func": gen_ops.read_familymemberhistory,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateFamilyMemberHistory": {
            "func": gen_ops.update_familymemberhistory,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateFamilyMemberHistoryInput.model_json_schema(),
        },
        "deleteFamilyMemberHistory": {
            "func": gen_ops.delete_familymemberhistory,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchFamilyMemberHistories": {
            "func": gen_ops.search_familymemberhistory,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchFamilyMemberHistoryInput.model_json_schema(),
        },
        
        # ClinicalImpression Operations
        "createClinicalImpression": {
            "func": gen_ops.create_clinicalimpression,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateClinicalImpressionInput.model_json_schema(),
        },
        "readClinicalImpression": {
            "func": gen_ops.read_clinicalimpression,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateClinicalImpression": {
            "func": gen_ops.update_clinicalimpression,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateClinicalImpressionInput.model_json_schema(),
        },
        "deleteClinicalImpression": {
            "func": gen_ops.delete_clinicalimpression,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchClinicalImpressions": {
            "func": gen_ops.search_clinicalimpression,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchClinicalImpressionInput.model_json_schema(),
        },
        
        # DetectedIssue Operations
        "createDetectedIssue": {
            "func": gen_ops.create_detectedissue,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateDetectedIssueInput.model_json_schema(),
        },
        "readDetectedIssue": {
            "func": gen_ops.read_detectedissue,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateDetectedIssue": {
            "func": gen_ops.update_detectedissue,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateDetectedIssueInput.model_json_schema(),
        },
        "deleteDetectedIssue": {
            "func": gen_ops.delete_detectedissue,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchDetectedIssues": {
            "func": gen_ops.search_detectedissue,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchDetectedIssueInput.model_json_schema(),
        },
        
        # Media Operations
        "createMedia": {
            "func": gen_ops.create_media,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateMediaInput.model_json_schema(),
        },
        "readMedia": {
            "func": gen_ops.read_media,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateMedia": {
            "func": gen_ops.update_media,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateMediaInput.model_json_schema(),
        },
        "deleteMedia": {
            "func": gen_ops.delete_media,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchMedias": {
            "func": gen_ops.search_media,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchMediaInput.model_json_schema(),
        },
        
        # BodyStructure Operations
        "createBodyStructure": {
            "func": gen_ops.create_bodystructure,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateBodyStructureInput.model_json_schema(),
        },
        "readBodyStructure": {
            "func": gen_ops.read_bodystructure,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateBodyStructure": {
            "func": gen_ops.update_bodystructure,
            "requires_validation": True,
            "input_schema": phase1_clinical.CreateBodyStructureInput.model_json_schema(),
        },
        "deleteBodyStructure": {
            "func": gen_ops.delete_bodystructure,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchBodyStructures": {
            "func": gen_ops.search_bodystructure,
            "requires_validation": False,
            "input_schema": phase1_clinical.SearchBodyStructureInput.model_json_schema(),
        },
        
        # PractitionerRole Operations
        "createPractitionerRole": {
            "func": gen_ops.create_practitionerrole,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreatePractitionerRoleInput.model_json_schema(),
        },
        "readPractitionerRole": {
            "func": gen_ops.read_practitionerrole,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updatePractitionerRole": {
            "func": gen_ops.update_practitionerrole,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreatePractitionerRoleInput.model_json_schema(),
        },
        "deletePractitionerRole": {
            "func": gen_ops.delete_practitionerrole,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchPractitionerRoles": {
            "func": gen_ops.search_practitionerrole,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchPractitionerRoleInput.model_json_schema(),
        },
        
        # HealthcareService Operations
        "createHealthcareService": {
            "func": gen_ops.create_healthcareservice,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateHealthcareServiceInput.model_json_schema(),
        },
        "readHealthcareService": {
            "func": gen_ops.read_healthcareservice,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateHealthcareService": {
            "func": gen_ops.update_healthcareservice,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateHealthcareServiceInput.model_json_schema(),
        },
        "deleteHealthcareService": {
            "func": gen_ops.delete_healthcareservice,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchHealthcareServices": {
            "func": gen_ops.search_healthcareservice,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchHealthcareServiceInput.model_json_schema(),
        },
        
        # OrganizationAffiliation Operations
        "createOrganizationAffiliation": {
            "func": gen_ops.create_organizationaffiliation,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateOrganizationAffiliationInput.model_json_schema(),
        },
        "readOrganizationAffiliation": {
            "func": gen_ops.read_organizationaffiliation,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateOrganizationAffiliation": {
            "func": gen_ops.update_organizationaffiliation,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateOrganizationAffiliationInput.model_json_schema(),
        },
        "deleteOrganizationAffiliation": {
            "func": gen_ops.delete_organizationaffiliation,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchOrganizationAffiliations": {
            "func": gen_ops.search_organizationaffiliation,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchOrganizationAffiliationInput.model_json_schema(),
        },
        
        # Person Operations
        "createPerson": {
            "func": gen_ops.create_person,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreatePersonInput.model_json_schema(),
        },
        "readPerson": {
            "func": gen_ops.read_person,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updatePerson": {
            "func": gen_ops.update_person,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreatePersonInput.model_json_schema(),
        },
        "deletePerson": {
            "func": gen_ops.delete_person,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchPersons": {
            "func": gen_ops.search_person,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchPersonInput.model_json_schema(),
        },
        
        # AppointmentResponse Operations
        "createAppointmentResponse": {
            "func": gen_ops.create_appointmentresponse,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateAppointmentResponseInput.model_json_schema(),
        },
        "readAppointmentResponse": {
            "func": gen_ops.read_appointmentresponse,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateAppointmentResponse": {
            "func": gen_ops.update_appointmentresponse,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateAppointmentResponseInput.model_json_schema(),
        },
        "deleteAppointmentResponse": {
            "func": gen_ops.delete_appointmentresponse,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchAppointmentResponses": {
            "func": gen_ops.search_appointmentresponse,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchAppointmentResponseInput.model_json_schema(),
        },
        
        # Group Operations
        "createGroup": {
            "func": gen_ops.create_group,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateGroupInput.model_json_schema(),
        },
        "readGroup": {
            "func": gen_ops.read_group,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateGroup": {
            "func": gen_ops.update_group,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateGroupInput.model_json_schema(),
        },
        "deleteGroup": {
            "func": gen_ops.delete_group,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchGroups": {
            "func": gen_ops.search_group,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchGroupInput.model_json_schema(),
        },
        
        # List Operations
        "createList": {
            "func": gen_ops.create_list,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateListInput.model_json_schema(),
        },
        "readList": {
            "func": gen_ops.read_list,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateList": {
            "func": gen_ops.update_list,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateListInput.model_json_schema(),
        },
        "deleteList": {
            "func": gen_ops.delete_list,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchLists": {
            "func": gen_ops.search_list,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchListInput.model_json_schema(),
        },
        
        # Flag Operations
        "createFlag": {
            "func": gen_ops.create_flag,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateFlagInput.model_json_schema(),
        },
        "readFlag": {
            "func": gen_ops.read_flag,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateFlag": {
            "func": gen_ops.update_flag,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateFlagInput.model_json_schema(),
        },
        "deleteFlag": {
            "func": gen_ops.delete_flag,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchFlags": {
            "func": gen_ops.search_flag,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchFlagInput.model_json_schema(),
        },
        
        # EpisodeOfCare Operations
        "createEpisodeOfCare": {
            "func": gen_ops.create_episodeofcare,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateEpisodeOfCareInput.model_json_schema(),
        },
        "readEpisodeOfCare": {
            "func": gen_ops.read_episodeofcare,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateEpisodeOfCare": {
            "func": gen_ops.update_episodeofcare,
            "requires_validation": True,
            "input_schema": phase1_base_workflow.CreateEpisodeOfCareInput.model_json_schema(),
        },
        "deleteEpisodeOfCare": {
            "func": gen_ops.delete_episodeofcare,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchEpisodeOfCares": {
            "func": gen_ops.search_episodeofcare,
            "requires_validation": False,
            "input_schema": phase1_base_workflow.SearchEpisodeOfCareInput.model_json_schema(),
        },
        
        # RequestGroup Operations
        "createRequestGroup": {
            "func": gen_ops.create_requestgroup,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateRequestGroupInput.model_json_schema(),
        },
        "readRequestGroup": {
            "func": gen_ops.read_requestgroup,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateRequestGroup": {
            "func": gen_ops.update_requestgroup,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateRequestGroupInput.model_json_schema(),
        },
        "deleteRequestGroup": {
            "func": gen_ops.delete_requestgroup,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchRequestGroups": {
            "func": gen_ops.search_requestgroup,
            "requires_validation": False,
            "input_schema": phase1_requests_supplies.SearchRequestGroupInput.model_json_schema(),
        },
        
        # NutritionOrder Operations
        "createNutritionOrder": {
            "func": gen_ops.create_nutritionorder,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateNutritionOrderInput.model_json_schema(),
        },
        "readNutritionOrder": {
            "func": gen_ops.read_nutritionorder,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateNutritionOrder": {
            "func": gen_ops.update_nutritionorder,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateNutritionOrderInput.model_json_schema(),
        },
        "deleteNutritionOrder": {
            "func": gen_ops.delete_nutritionorder,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchNutritionOrders": {
            "func": gen_ops.search_nutritionorder,
            "requires_validation": False,
            "input_schema": phase1_requests_supplies.SearchNutritionOrderInput.model_json_schema(),
        },
        
        # VisionPrescription Operations
        "createVisionPrescription": {
            "func": gen_ops.create_visionprescription,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateVisionPrescriptionInput.model_json_schema(),
        },
        "readVisionPrescription": {
            "func": gen_ops.read_visionprescription,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateVisionPrescription": {
            "func": gen_ops.update_visionprescription,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateVisionPrescriptionInput.model_json_schema(),
        },
        "deleteVisionPrescription": {
            "func": gen_ops.delete_visionprescription,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchVisionPrescriptions": {
            "func": gen_ops.search_visionprescription,
            "requires_validation": False,
            "input_schema": phase1_requests_supplies.SearchVisionPrescriptionInput.model_json_schema(),
        },
        
        # SupplyRequest Operations
        "createSupplyRequest": {
            "func": gen_ops.create_supplyrequest,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateSupplyRequestInput.model_json_schema(),
        },
        "readSupplyRequest": {
            "func": gen_ops.read_supplyrequest,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateSupplyRequest": {
            "func": gen_ops.update_supplyrequest,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateSupplyRequestInput.model_json_schema(),
        },
        "deleteSupplyRequest": {
            "func": gen_ops.delete_supplyrequest,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchSupplyRequests": {
            "func": gen_ops.search_supplyrequest,
            "requires_validation": False,
            "input_schema": phase1_requests_supplies.SearchSupplyRequestInput.model_json_schema(),
        },
        
        # SupplyDelivery Operations
        "createSupplyDelivery": {
            "func": gen_ops.create_supplydelivery,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateSupplyDeliveryInput.model_json_schema(),
        },
        "readSupplyDelivery": {
            "func": gen_ops.read_supplydelivery,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateSupplyDelivery": {
            "func": gen_ops.update_supplydelivery,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateSupplyDeliveryInput.model_json_schema(),
        },
        "deleteSupplyDelivery": {
            "func": gen_ops.delete_supplydelivery,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchSupplyDeliveries": {
            "func": gen_ops.search_supplydelivery,
            "requires_validation": False,
            "input_schema": phase1_requests_supplies.SearchSupplyDeliveryInput.model_json_schema(),
        },
        
        # BiologicallyDerivedProduct Operations
        "createBiologicallyDerivedProduct": {
            "func": gen_ops.create_biologicallyderivedproduct,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateBiologicallyDerivedProductInput.model_json_schema(),
        },
        "readBiologicallyDerivedProduct": {
            "func": gen_ops.read_biologicallyderivedproduct,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateBiologicallyDerivedProduct": {
            "func": gen_ops.update_biologicallyderivedproduct,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateBiologicallyDerivedProductInput.model_json_schema(),
        },
        "deleteBiologicallyDerivedProduct": {
            "func": gen_ops.delete_biologicallyderivedproduct,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchBiologicallyDerivedProducts": {
            "func": gen_ops.search_biologicallyderivedproduct,
            "requires_validation": False,
            "input_schema": phase1_requests_supplies.SearchBiologicallyDerivedProductInput.model_json_schema(),
        },
        
        # DeviceRequest Operations
        "createDeviceRequest": {
            "func": gen_ops.create_devicerequest,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateDeviceRequestInput.model_json_schema(),
        },
        "readDeviceRequest": {
            "func": gen_ops.read_devicerequest,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateDeviceRequest": {
            "func": gen_ops.update_devicerequest,
            "requires_validation": True,
            "input_schema": phase1_requests_supplies.CreateDeviceRequestInput.model_json_schema(),
        },
        "deleteDeviceRequest": {
            "func": gen_ops.delete_devicerequest,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchDeviceRequests": {
            "func": gen_ops.search_devicerequest,
            "requires_validation": False,
            "input_schema": phase1_requests_supplies.SearchDeviceRequestInput.model_json_schema(),
        },
        
        # =====================================================================
        # PHASE 2: FINANCIAL & ADMINISTRATIVE (15 resources, 75 operations)
        # =====================================================================
        
        # Account Operations
        "createAccount": {
            "func": gen_ops.create_account,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateAccountInput.model_json_schema(),
        },
        "readAccount": {
            "func": gen_ops.read_account,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateAccount": {
            "func": gen_ops.update_account,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateAccountInput.model_json_schema(),
        },
        "deleteAccount": {
            "func": gen_ops.delete_account,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchAccounts": {
            "func": gen_ops.search_account,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchAccountInput.model_json_schema(),
        },
        
        # ChargeItemDefinition Operations
        "createChargeItemDefinition": {
            "func": gen_ops.create_chargeitemdefinition,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateChargeItemDefinitionInput.model_json_schema(),
        },
        "readChargeItemDefinition": {
            "func": gen_ops.read_chargeitemdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateChargeItemDefinition": {
            "func": gen_ops.update_chargeitemdefinition,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateChargeItemDefinitionInput.model_json_schema(),
        },
        "deleteChargeItemDefinition": {
            "func": gen_ops.delete_chargeitemdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchChargeItemDefinitions": {
            "func": gen_ops.search_chargeitemdefinition,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchChargeItemDefinitionInput.model_json_schema(),
        },
        
        # Contract Operations
        "createContract": {
            "func": gen_ops.create_contract,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateContractInput.model_json_schema(),
        },
        "readContract": {
            "func": gen_ops.read_contract,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateContract": {
            "func": gen_ops.update_contract,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateContractInput.model_json_schema(),
        },
        "deleteContract": {
            "func": gen_ops.delete_contract,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchContracts": {
            "func": gen_ops.search_contract,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchContractInput.model_json_schema(),
        },
        
        # Coverage Operations (Note: Already exists in original schema, using phase2 version)
        "createCoverageFinancial": {
            "func": gen_ops.create_coverage,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateCoverageInput.model_json_schema(),
        },
        "searchCoveragesFinancial": {
            "func": gen_ops.search_coverage,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchCoverageInput.model_json_schema(),
        },
        
        # ExplanationOfBenefit Operations
        "createExplanationOfBenefit": {
            "func": gen_ops.create_explanationofbenefit,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateExplanationOfBenefitInput.model_json_schema(),
        },
        "readExplanationOfBenefit": {
            "func": gen_ops.read_explanationofbenefit,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateExplanationOfBenefit": {
            "func": gen_ops.update_explanationofbenefit,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateExplanationOfBenefitInput.model_json_schema(),
        },
        "deleteExplanationOfBenefit": {
            "func": gen_ops.delete_explanationofbenefit,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchExplanationOfBenefits": {
            "func": gen_ops.search_explanationofbenefit,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchExplanationOfBenefitInput.model_json_schema(),
        },
        
        # InsurancePlan Operations
        "createInsurancePlan": {
            "func": gen_ops.create_insuranceplan,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateInsurancePlanInput.model_json_schema(),
        },
        "readInsurancePlan": {
            "func": gen_ops.read_insuranceplan,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateInsurancePlan": {
            "func": gen_ops.update_insuranceplan,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateInsurancePlanInput.model_json_schema(),
        },
        "deleteInsurancePlan": {
            "func": gen_ops.delete_insuranceplan,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchInsurancePlans": {
            "func": gen_ops.search_insuranceplan,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchInsurancePlanInput.model_json_schema(),
        },
        
        # PaymentNotice Operations
        "createPaymentNotice": {
            "func": gen_ops.create_paymentnotice,
            "requires_validation": True,
            "input_schema": phase2_financial.CreatePaymentNoticeInput.model_json_schema(),
        },
        "readPaymentNotice": {
            "func": gen_ops.read_paymentnotice,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updatePaymentNotice": {
            "func": gen_ops.update_paymentnotice,
            "requires_validation": True,
            "input_schema": phase2_financial.CreatePaymentNoticeInput.model_json_schema(),
        },
        "deletePaymentNotice": {
            "func": gen_ops.delete_paymentnotice,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchPaymentNotices": {
            "func": gen_ops.search_paymentnotice,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchPaymentNoticeInput.model_json_schema(),
        },
        
        # PaymentReconciliation Operations
        "createPaymentReconciliation": {
            "func": gen_ops.create_paymentreconciliation,
            "requires_validation": True,
            "input_schema": phase2_financial.CreatePaymentReconciliationInput.model_json_schema(),
        },
        "readPaymentReconciliation": {
            "func": gen_ops.read_paymentreconciliation,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updatePaymentReconciliation": {
            "func": gen_ops.update_paymentreconciliation,
            "requires_validation": True,
            "input_schema": phase2_financial.CreatePaymentReconciliationInput.model_json_schema(),
        },
        "deletePaymentReconciliation": {
            "func": gen_ops.delete_paymentreconciliation,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchPaymentReconciliations": {
            "func": gen_ops.search_paymentreconciliation,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchPaymentReconciliationInput.model_json_schema(),
        },
        
        # EnrollmentRequest Operations
        "createEnrollmentRequest": {
            "func": gen_ops.create_enrollmentrequest,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateEnrollmentRequestInput.model_json_schema(),
        },
        "readEnrollmentRequest": {
            "func": gen_ops.read_enrollmentrequest,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateEnrollmentRequest": {
            "func": gen_ops.update_enrollmentrequest,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateEnrollmentRequestInput.model_json_schema(),
        },
        "deleteEnrollmentRequest": {
            "func": gen_ops.delete_enrollmentrequest,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchEnrollmentRequests": {
            "func": gen_ops.search_enrollmentrequest,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchEnrollmentRequestInput.model_json_schema(),
        },
        
        # EnrollmentResponse Operations
        "createEnrollmentResponse": {
            "func": gen_ops.create_enrollmentresponse,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateEnrollmentResponseInput.model_json_schema(),
        },
        "readEnrollmentResponse": {
            "func": gen_ops.read_enrollmentresponse,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateEnrollmentResponse": {
            "func": gen_ops.update_enrollmentresponse,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateEnrollmentResponseInput.model_json_schema(),
        },
        "deleteEnrollmentResponse": {
            "func": gen_ops.delete_enrollmentresponse,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchEnrollmentResponses": {
            "func": gen_ops.search_enrollmentresponse,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchEnrollmentResponseInput.model_json_schema(),
        },
        
        # VerificationResult Operations
        "createVerificationResult": {
            "func": gen_ops.create_verificationresult,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateVerificationResultInput.model_json_schema(),
        },
        "readVerificationResult": {
            "func": gen_ops.read_verificationresult,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateVerificationResult": {
            "func": gen_ops.update_verificationresult,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateVerificationResultInput.model_json_schema(),
        },
        "deleteVerificationResult": {
            "func": gen_ops.delete_verificationresult,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchVerificationResults": {
            "func": gen_ops.search_verificationresult,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchVerificationResultInput.model_json_schema(),
        },
        
        # SubstanceProtein Operations
        "createSubstanceProtein": {
            "func": gen_ops.create_substanceprotein,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateSubstanceProteinInput.model_json_schema(),
        },
        "readSubstanceProtein": {
            "func": gen_ops.read_substanceprotein,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateSubstanceProtein": {
            "func": gen_ops.update_substanceprotein,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateSubstanceProteinInput.model_json_schema(),
        },
        "deleteSubstanceProtein": {
            "func": gen_ops.delete_substanceprotein,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchSubstanceProteins": {
            "func": gen_ops.search_substanceprotein,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchSubstanceProteinInput.model_json_schema(),
        },
        
        # SubstanceNucleicAcid Operations
        "createSubstanceNucleicAcid": {
            "func": gen_ops.create_substancenucleicacid,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateSubstanceNucleicAcidInput.model_json_schema(),
        },
        "readSubstanceNucleicAcid": {
            "func": gen_ops.read_substancenucleicacid,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateSubstanceNucleicAcid": {
            "func": gen_ops.update_substancenucleicacid,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateSubstanceNucleicAcidInput.model_json_schema(),
        },
        "deleteSubstanceNucleicAcid": {
            "func": gen_ops.delete_substancenucleicacid,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchSubstanceNucleicAcids": {
            "func": gen_ops.search_substancenucleicacid,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchSubstanceNucleicAcidInput.model_json_schema(),
        },
        
        # SubstanceReferenceInformation Operations
        "createSubstanceReferenceInformation": {
            "func": gen_ops.create_substancereferenceinformation,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateSubstanceReferenceInformationInput.model_json_schema(),
        },
        "readSubstanceReferenceInformation": {
            "func": gen_ops.read_substancereferenceinformation,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateSubstanceReferenceInformation": {
            "func": gen_ops.update_substancereferenceinformation,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateSubstanceReferenceInformationInput.model_json_schema(),
        },
        "deleteSubstanceReferenceInformation": {
            "func": gen_ops.delete_substancereferenceinformation,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchSubstanceReferenceInformations": {
            "func": gen_ops.search_substancereferenceinformation,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchSubstanceReferenceInformationInput.model_json_schema(),
        },
        
        # SubstanceSourceMaterial Operations
        "createSubstanceSourceMaterial": {
            "func": gen_ops.create_substancesourcematerial,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateSubstanceSourceMaterialInput.model_json_schema(),
        },
        "readSubstanceSourceMaterial": {
            "func": gen_ops.read_substancesourcematerial,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateSubstanceSourceMaterial": {
            "func": gen_ops.update_substancesourcematerial,
            "requires_validation": True,
            "input_schema": phase2_financial.CreateSubstanceSourceMaterialInput.model_json_schema(),
        },
        "deleteSubstanceSourceMaterial": {
            "func": gen_ops.delete_substancesourcematerial,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchSubstanceSourceMaterials": {
            "func": gen_ops.search_substancesourcematerial,
            "requires_validation": False,
            "input_schema": phase2_financial.SearchSubstanceSourceMaterialInput.model_json_schema(),
        },
        
        # =====================================================================
        # PHASE 3: SPECIALIZED CLINICAL (17 resources, 85 operations)
        # =====================================================================
        
        # AdverseEvent Operations
        "createAdverseEvent": {
            "func": gen_ops.create_adverseevent,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateAdverseEventInput.model_json_schema(),
        },
        "readAdverseEvent": {
            "func": gen_ops.read_adverseevent,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateAdverseEvent": {
            "func": gen_ops.update_adverseevent,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateAdverseEventInput.model_json_schema(),
        },
        "deleteAdverseEvent": {
            "func": gen_ops.delete_adverseevent,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchAdverseEvents": {
            "func": gen_ops.search_adverseevent,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchAdverseEventInput.model_json_schema(),
        },
        
        # ClinicalUseDefinition Operations
        "createClinicalUseDefinition": {
            "func": gen_ops.create_clinicalusedefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateClinicalUseDefinitionInput.model_json_schema(),
        },
        "readClinicalUseDefinition": {
            "func": gen_ops.read_clinicalusedefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateClinicalUseDefinition": {
            "func": gen_ops.update_clinicalusedefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateClinicalUseDefinitionInput.model_json_schema(),
        },
        "deleteClinicalUseDefinition": {
            "func": gen_ops.delete_clinicalusedefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchClinicalUseDefinitions": {
            "func": gen_ops.search_clinicalusedefinition,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchClinicalUseDefinitionInput.model_json_schema(),
        },
        
        # DeviceMetric Operations
        "createDeviceMetric": {
            "func": gen_ops.create_devicemetric,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateDeviceMetricInput.model_json_schema(),
        },
        "readDeviceMetric": {
            "func": gen_ops.read_devicemetric,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateDeviceMetric": {
            "func": gen_ops.update_devicemetric,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateDeviceMetricInput.model_json_schema(),
        },
        "deleteDeviceMetric": {
            "func": gen_ops.delete_devicemetric,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchDeviceMetrics": {
            "func": gen_ops.search_devicemetric,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchDeviceMetricInput.model_json_schema(),
        },
        
        # GuidanceResponse Operations
        "createGuidanceResponse": {
            "func": gen_ops.create_guidanceresponse,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateGuidanceResponseInput.model_json_schema(),
        },
        "readGuidanceResponse": {
            "func": gen_ops.read_guidanceresponse,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateGuidanceResponse": {
            "func": gen_ops.update_guidanceresponse,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateGuidanceResponseInput.model_json_schema(),
        },
        "deleteGuidanceResponse": {
            "func": gen_ops.delete_guidanceresponse,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchGuidanceResponses": {
            "func": gen_ops.search_guidanceresponse,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchGuidanceResponseInput.model_json_schema(),
        },
        
        # MeasureReport Operations
        "createMeasureReport": {
            "func": gen_ops.create_measurereport,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateMeasureReportInput.model_json_schema(),
        },
        "readMeasureReport": {
            "func": gen_ops.read_measurereport,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateMeasureReport": {
            "func": gen_ops.update_measurereport,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateMeasureReportInput.model_json_schema(),
        },
        "deleteMeasureReport": {
            "func": gen_ops.delete_measurereport,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchMeasureReports": {
            "func": gen_ops.search_measurereport,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchMeasureReportInput.model_json_schema(),
        },
        
        # NutritionProduct Operations
        "createNutritionProduct": {
            "func": gen_ops.create_nutritionproduct,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateNutritionProductInput.model_json_schema(),
        },
        "readNutritionProduct": {
            "func": gen_ops.read_nutritionproduct,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateNutritionProduct": {
            "func": gen_ops.update_nutritionproduct,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateNutritionProductInput.model_json_schema(),
        },
        "deleteNutritionProduct": {
            "func": gen_ops.delete_nutritionproduct,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchNutritionProducts": {
            "func": gen_ops.search_nutritionproduct,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchNutritionProductInput.model_json_schema(),
        },
        
        # RegulatedAuthorization Operations
        "createRegulatedAuthorization": {
            "func": gen_ops.create_regulatedauthorization,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateRegulatedAuthorizationInput.model_json_schema(),
        },
        "readRegulatedAuthorization": {
            "func": gen_ops.read_regulatedauthorization,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateRegulatedAuthorization": {
            "func": gen_ops.update_regulatedauthorization,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateRegulatedAuthorizationInput.model_json_schema(),
        },
        "deleteRegulatedAuthorization": {
            "func": gen_ops.delete_regulatedauthorization,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchRegulatedAuthorizations": {
            "func": gen_ops.search_regulatedauthorization,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchRegulatedAuthorizationInput.model_json_schema(),
        },
        
        # AdministrableProductDefinition Operations
        "createAdministrableProductDefinition": {
            "func": gen_ops.create_administrableproductdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateAdministrableProductDefinitionInput.model_json_schema(),
        },
        "readAdministrableProductDefinition": {
            "func": gen_ops.read_administrableproductdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateAdministrableProductDefinition": {
            "func": gen_ops.update_administrableproductdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateAdministrableProductDefinitionInput.model_json_schema(),
        },
        "deleteAdministrableProductDefinition": {
            "func": gen_ops.delete_administrableproductdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchAdministrableProductDefinitions": {
            "func": gen_ops.search_administrableproductdefinition,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchAdministrableProductDefinitionInput.model_json_schema(),
        },
        
        # Ingredient Operations
        "createIngredient": {
            "func": gen_ops.create_ingredient,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateIngredientInput.model_json_schema(),
        },
        "readIngredient": {
            "func": gen_ops.read_ingredient,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateIngredient": {
            "func": gen_ops.update_ingredient,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateIngredientInput.model_json_schema(),
        },
        "deleteIngredient": {
            "func": gen_ops.delete_ingredient,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchIngredients": {
            "func": gen_ops.search_ingredient,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchIngredientInput.model_json_schema(),
        },
        
        # ManufacturedItemDefinition Operations
        "createManufacturedItemDefinition": {
            "func": gen_ops.create_manufactureditemdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateManufacturedItemDefinitionInput.model_json_schema(),
        },
        "readManufacturedItemDefinition": {
            "func": gen_ops.read_manufactureditemdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateManufacturedItemDefinition": {
            "func": gen_ops.update_manufactureditemdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateManufacturedItemDefinitionInput.model_json_schema(),
        },
        "deleteManufacturedItemDefinition": {
            "func": gen_ops.delete_manufactureditemdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchManufacturedItemDefinitions": {
            "func": gen_ops.search_manufactureditemdefinition,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchManufacturedItemDefinitionInput.model_json_schema(),
        },
        
        # MedicinalProductDefinition Operations
        "createMedicinalProductDefinition": {
            "func": gen_ops.create_medicinalproductdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateMedicinalProductDefinitionInput.model_json_schema(),
        },
        "readMedicinalProductDefinition": {
            "func": gen_ops.read_medicinalproductdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateMedicinalProductDefinition": {
            "func": gen_ops.update_medicinalproductdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateMedicinalProductDefinitionInput.model_json_schema(),
        },
        "deleteMedicinalProductDefinition": {
            "func": gen_ops.delete_medicinalproductdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchMedicinalProductDefinitions": {
            "func": gen_ops.search_medicinalproductdefinition,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchMedicinalProductDefinitionInput.model_json_schema(),
        },
        
        # PackagedProductDefinition Operations
        "createPackagedProductDefinition": {
            "func": gen_ops.create_packagedproductdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreatePackagedProductDefinitionInput.model_json_schema(),
        },
        "readPackagedProductDefinition": {
            "func": gen_ops.read_packagedproductdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updatePackagedProductDefinition": {
            "func": gen_ops.update_packagedproductdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreatePackagedProductDefinitionInput.model_json_schema(),
        },
        "deletePackagedProductDefinition": {
            "func": gen_ops.delete_packagedproductdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchPackagedProductDefinitions": {
            "func": gen_ops.search_packagedproductdefinition,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchPackagedProductDefinitionInput.model_json_schema(),
        },
        
        # SubstanceDefinition Operations
        "createSubstanceDefinition": {
            "func": gen_ops.create_substancedefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateSubstanceDefinitionInput.model_json_schema(),
        },
        "readSubstanceDefinition": {
            "func": gen_ops.read_substancedefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateSubstanceDefinition": {
            "func": gen_ops.update_substancedefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateSubstanceDefinitionInput.model_json_schema(),
        },
        "deleteSubstanceDefinition": {
            "func": gen_ops.delete_substancedefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchSubstanceDefinitions": {
            "func": gen_ops.search_substancedefinition,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchSubstanceDefinitionInput.model_json_schema(),
        },
        
        # Linkage Operations
        "createLinkage": {
            "func": gen_ops.create_linkage,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateLinkageInput.model_json_schema(),
        },
        "readLinkage": {
            "func": gen_ops.read_linkage,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateLinkage": {
            "func": gen_ops.update_linkage,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateLinkageInput.model_json_schema(),
        },
        "deleteLinkage": {
            "func": gen_ops.delete_linkage,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchLinkages": {
            "func": gen_ops.search_linkage,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchLinkageInput.model_json_schema(),
        },
        
        # EventDefinition Operations
        "createEventDefinition": {
            "func": gen_ops.create_eventdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateEventDefinitionInput.model_json_schema(),
        },
        "readEventDefinition": {
            "func": gen_ops.read_eventdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateEventDefinition": {
            "func": gen_ops.update_eventdefinition,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateEventDefinitionInput.model_json_schema(),
        },
        "deleteEventDefinition": {
            "func": gen_ops.delete_eventdefinition,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchEventDefinitions": {
            "func": gen_ops.search_eventdefinition,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchEventDefinitionInput.model_json_schema(),
        },
        
        # Evidence Operations
        "createEvidence": {
            "func": gen_ops.create_evidence,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateEvidenceInput.model_json_schema(),
        },
        "readEvidence": {
            "func": gen_ops.read_evidence,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateEvidence": {
            "func": gen_ops.update_evidence,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateEvidenceInput.model_json_schema(),
        },
        "deleteEvidence": {
            "func": gen_ops.delete_evidence,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchEvidences": {
            "func": gen_ops.search_evidence,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchEvidenceInput.model_json_schema(),
        },
        
        # EvidenceVariable Operations
        "createEvidenceVariable": {
            "func": gen_ops.create_evidencevariable,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateEvidenceVariableInput.model_json_schema(),
        },
        "readEvidenceVariable": {
            "func": gen_ops.read_evidencevariable,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "updateEvidenceVariable": {
            "func": gen_ops.update_evidencevariable,
            "requires_validation": True,
            "input_schema": phase3_specialized_clinical.CreateEvidenceVariableInput.model_json_schema(),
        },
        "deleteEvidenceVariable": {
            "func": gen_ops.delete_evidencevariable,
            "requires_validation": False,
            "input_schema": schemas.ResourceIdInput.model_json_schema(),
        },
        "searchEvidenceVariables": {
            "func": gen_ops.search_evidencevariable,
            "requires_validation": False,
            "input_schema": phase3_specialized_clinical.SearchEvidenceVariableInput.model_json_schema(),
        },
        
        # ============================================================================
        # Local Terminology Database Tools
        # Connect to local PostgreSQL terminology database (port 5433)
        # Support: SNOMED CT, LOINC, ICD-10-CM, CPT, FHIR CodeSystem/ValueSet
        # These complement the FHIR server terminology operations with local search
        # ============================================================================
        "searchLocalTerminology": {
            "func": terminology_tools.search_terminology,
            "requires_validation": False,
            "input_schema": terminology_schemas.SearchTerminologyInput.model_json_schema(),
            "description": "Search across all local terminology systems (SNOMED CT, LOINC, ICD-10, CPT, FHIR) using full-text search"
        },
        "lookupLocalCode": {
            "func": terminology_tools.lookup_code,
            "requires_validation": False,
            "input_schema": terminology_schemas.LookupCodeInput.model_json_schema(),
            "description": "Lookup detailed information about a specific code from local terminology database"
        },
        "validateLocalCode": {
            "func": terminology_tools.validate_code,
            "requires_validation": False,
            "input_schema": terminology_schemas.ValidateCodeInput.model_json_schema(),
            "description": "Validate that a code exists in local terminology database and optionally check display text"
        },
        "getConceptHierarchy": {
            "func": terminology_tools.get_concept_hierarchy,
            "requires_validation": False,
            "input_schema": terminology_schemas.ConceptHierarchyInput.model_json_schema(),
            "description": "Get hierarchical relationships for a concept (ancestors or descendants). Currently supports SNOMED CT"
        },
        "expandLocalValueSet": {
            "func": terminology_tools.expand_valueset,
            "requires_validation": False,
            "input_schema": terminology_schemas.ExpandValueSetInput.model_json_schema(),
            "description": "Expand a FHIR ValueSet from local terminology database to get all codes it contains"
        },
        "translateLocalCode": {
            "func": terminology_tools.translate_code,
            "requires_validation": False,
            "input_schema": terminology_schemas.TranslateCodeInput.model_json_schema(),
            "description": "Translate a code from one system to another using local ConceptMap mappings"
        },
        "getTerminologyStatistics": {
            "func": terminology_tools.get_terminology_statistics,
            "requires_validation": False,
            "input_schema": terminology_schemas.GetTerminologyStatisticsInput.model_json_schema(),
            "description": "Get statistics about loaded terminology data (code counts, versions, systems)"
        },
    }


def setup(app) -> Dict[str, Dict[str, Any]]:
    """Register all tools on application startup and stash in app state."""
    registry = build_tool_registry()
    app.state.tool_registry = registry
    return registry


def get_registry(app=None) -> Dict[str, Dict[str, Any]]:
    """Retrieve the cached registry, rebuilding if necessary."""
    if app is not None:
        return getattr(app.state, "tool_registry", build_tool_registry())
    return build_tool_registry()


__all__ = ["core", "additional", "complete", "setup", "build_tool_registry", "get_registry"]
