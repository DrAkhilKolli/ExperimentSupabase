"""
Auto-generated FHIR resource operation stubs for all app resources referenced in the tool registry.
Each resource has async create/read/update/delete/search functions using the generic FHIR client pattern.
All functions are exported in __all__ for import visibility.
"""

"""
Auto-generated FHIR resource operation stubs for all app resources referenced in the tool registry.
Each resource has async create/read/update/delete/search functions using the generic FHIR client pattern.
All functions are exported in __all__ for import visibility.
"""

from ..fhir_client import fhir_post, fhir_get, fhir_put, fhir_delete
from ..schemas.phase1_clinical import *
from ..schemas.phase2_financial import *
from ..schemas.phase3_specialized_clinical import *
from ..schemas.phase4_foundation_metadata import *
from ..schemas.phase5_remaining import *

# ---- AUTO-GENERATED CRUD/SEARCH STUBS ----


from ..schemas.phase1_clinical import CreateOrganizationAffiliationInput, SearchOrganizationAffiliationInput


async def create_organizationaffiliation(input: CreateOrganizationAffiliationInput) -> dict:
    """
    Create a new OrganizationAffiliation resource.
    Args:
        input: OrganizationAffiliation creation parameters
    Returns:
        Created OrganizationAffiliation resource
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("OrganizationAffiliation", data)



# Import per-resource operation modules
from .operations.organizationaffiliation import *
from .operations.immunization import *
from .operations.medication import *

    """
    Create a new Medication resource.
    Args:
        input: Medication creation parameters
    Returns:
        Created Medication resource
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Medication", data)

  
async def read_medication(id: str) -> dict:
    """
    Read Medication resource by ID.
    Args:
        id: Medication resource ID

    CreateRelatedPersonInput,
    CreateResearchStudyInput,
    SearchCareTeamInput,
    SearchClaimResponseInput,
    SearchConsentInput,
    SearchDeviceDefinitionInput,
    SearchDeviceUseStatementInput,
    SearchImmunizationRecommendationInput,
    SearchRelatedPersonInput,
    SearchResearchStudyInput,
)

from ..schemas.comprehensive_resources import (
    CreateBiologicallyDerivedProductInput,
    CreateDeviceRequestInput,
    CreateNutritionOrderInput,
    CreateProvenanceInput,
    CreateSupplyRequestInput,
    SearchNutritionOrderInput,
    SearchProvenanceInput,
)

from ..schemas.fhir_schemas import (
    CreateAllergyIntoleranceInput,
    CreateAppointmentInput,
    CreateAppointmentResponseInput,
    CreateBinaryInput,
    CreateBodyStructureInput,
    CreateCarePlanInput,
    CreateChargeItemInput,
    CreateClaimInput,
    CreateClinicalImpressionInput,
    CreateCodeSystemInput,
    CreateCommunicationInput,
    CreateCommunicationRequestInput,
    CreateCompositionInput,
    CreateConceptMapInput,
    CreateConditionInput,
    CreateCoverageInput,
    CreateDeviceInput,
    CreateDiagnosticReportInput,
    CreateDocumentReferenceInput,
    CreateEligibilityRequestInput,
    CreateEligibilityResponseInput,
    CreateEncounterInput,
    CreateEndpointInput,
    CreateEvidenceReportInput,
    CreateExplanationOfBenefitInput,
    CreateFamilyMemberHistoryInput,
    CreateGoalInput,
    CreateGroupInput,
    CreateHealthcareServiceInput,
    CreateImagingStudyInput,
    CreateImmunizationInput,
    CreateInvoiceInput,
    CreateLocationInput,
    CreateMeasureInput,
    CreateMeasureReportInput,
    CreateMediaInput,
    CreateMedicationAdministrationInput,
    CreateMedicationDispenseInput,
    CreateMedicationKnowledgeInput,
    CreateMedicationRequestInput,
    CreateMedicationStatementInput,
    CreateMessageHeaderInput,
    CreateMolecularSequenceInput,
    CreateObservationInput,
    CreateOrganizationInput,
    CreatePatientInput,
    CreatePersonInput,
    CreatePlanDefinitionInput,
    CreatePractitionerInput,
    CreatePractitionerRoleInput,
    CreateProcedureInput,
    CreateQuestionnaireInput,
    CreateQuestionnaireResponseInput,
    CreateRiskAssessmentInput,
    CreateScheduleInput,
    CreateServiceRequestInput,
    CreateSlotInput,
    CreateSpecimenInput,
    CreateSubscriptionInput,
    CreateSubscriptionTopicInput,
    CreateSubstanceInput,
    CreateTaskInput,
    CreateValueSetInput,
    SearchAllergyIntoleranceInput,
    SearchAppointmentInput,
    SearchAppointmentResponseInput,
    SearchBinaryInput,
    SearchBodyStructureInput,
    SearchCarePlanInput,
    SearchChargeItemInput,
    SearchClaimInput,
    SearchClinicalImpressionInput,
    SearchCodeSystemInput,
    SearchCommunicationInput,
    SearchCommunicationRequestInput,
    SearchCompositionInput,
    SearchConceptMapInput,
    SearchConditionInput,
    SearchCoverageInput,
    SearchDeviceInput,
    SearchDiagnosticReportInput,
    SearchDocumentReferenceInput,
    SearchEligibilityRequestInput,
    SearchEligibilityResponseInput,
    SearchEncounterInput,
    SearchEndpointInput,
    SearchEvidenceReportInput,
    SearchExplanationOfBenefitInput,
    SearchFamilyMemberHistoryInput,
    SearchGoalInput,
    SearchGroupInput,
    SearchHealthcareServiceInput,
    SearchImagingStudyInput,
    SearchImmunizationInput,
    SearchInvoiceInput,
    SearchLocationInput,
    SearchMeasureInput,
    SearchMeasureReportInput,
    SearchMediaInput,
    SearchMedicationAdministrationInput,
    SearchMedicationDispenseInput,
    SearchMedicationKnowledgeInput,
    SearchMedicationRequestInput,
    SearchMedicationStatementInput,
    SearchMessageHeaderInput,
    SearchMolecularSequenceInput,
    SearchObservationInput,
    SearchOrganizationInput,
    SearchPatientInput,
    SearchPersonInput,
    SearchPlanDefinitionInput,
    SearchPractitionerInput,
    SearchPractitionerRoleInput,
    SearchProcedureInput,
    SearchQuestionnaireInput,
    SearchQuestionnaireResponseInput,
    SearchRiskAssessmentInput,
    SearchScheduleInput,
    SearchServiceRequestInput,
    SearchSlotInput,
    SearchSpecimenInput,
    SearchSubscriptionInput,
    SearchSubscriptionTopicInput,
    SearchSubstanceInput,
    SearchTaskInput,
    SearchValueSetInput,
)

from ..schemas.phase2_financial import (
    CreateAccountInput,
    CreateChargeItemDefinitionInput,
    CreateContractInput,
    CreateEnrollmentRequestInput,
    CreateEnrollmentResponseInput,
    CreateInsurancePlanInput,
    CreatePaymentNoticeInput,
    CreatePaymentReconciliationInput,
    CreateSubstanceNucleicAcidInput,
    CreateSubstanceProteinInput,
    CreateSubstanceReferenceInformationInput,
    CreateSubstanceSourceMaterialInput,
    CreateVerificationResultInput,
    SearchAccountInput,
    SearchChargeItemDefinitionInput,
    SearchContractInput,
    SearchEnrollmentRequestInput,
    SearchEnrollmentResponseInput,
    SearchInsurancePlanInput,
    SearchPaymentNoticeInput,
    SearchPaymentReconciliationInput,
    SearchSubstanceNucleicAcidInput,
    SearchSubstanceProteinInput,
    SearchSubstanceReferenceInformationInput,
    SearchSubstanceSourceMaterialInput,
    SearchVerificationResultInput,
)

from ..schemas.phase3_specialized_clinical import (
    CreateAdministrableProductDefinitionInput,
    CreateAdverseEventInput,
    CreateClinicalUseDefinitionInput,
    CreateDeviceMetricInput,
    CreateEventDefinitionInput,
    CreateEvidenceInput,
    CreateEvidenceVariableInput,
    CreateGuidanceResponseInput,
    CreateIngredientInput,
    CreateLinkageInput,
    CreateManufacturedItemDefinitionInput,
    CreateMedicinalProductDefinitionInput,
    CreateNutritionProductInput,
    CreatePackagedProductDefinitionInput,
    CreateRegulatedAuthorizationInput,
    CreateSubstanceDefinitionInput,
    SearchAdministrableProductDefinitionInput,
    SearchAdverseEventInput,
    SearchClinicalUseDefinitionInput,
    SearchDeviceMetricInput,
    SearchEventDefinitionInput,
    SearchEvidenceInput,
    SearchEvidenceVariableInput,
    SearchGuidanceResponseInput,
    SearchIngredientInput,
    SearchLinkageInput,
    SearchManufacturedItemDefinitionInput,
    SearchMedicinalProductDefinitionInput,
    SearchNutritionProductInput,
    SearchPackagedProductDefinitionInput,
    SearchRegulatedAuthorizationInput,
    SearchSubstanceDefinitionInput,
)

from ..schemas.phase4_foundation_metadata import (
    CreateActivityDefinitionInput,
    CreateCapabilityStatementInput,
    CreateCompartmentDefinitionInput,
    CreateExampleScenarioInput,
    CreateGraphDefinitionInput,
    CreateImplementationGuideInput,
    CreateLibraryInput,
    CreateMessageDefinitionInput,
    CreateNamingSystemInput,
    CreateOperationDefinitionInput,
    CreateSearchParameterInput,
    CreateStructureDefinitionInput,
    CreateStructureMapInput,
    CreateTerminologyCapabilitiesInput,
    SearchActivityDefinitionInput,
    SearchCapabilityStatementInput,
    SearchCompartmentDefinitionInput,
    SearchExampleScenarioInput,
    SearchGraphDefinitionInput,
    SearchImplementationGuideInput,
    SearchLibraryInput,
    SearchMessageDefinitionInput,
    SearchNamingSystemInput,
    SearchOperationDefinitionInput,
    SearchSearchParameterInput,
    SearchStructureDefinitionInput,
    SearchStructureMapInput,
    SearchTerminologyCapabilitiesInput,
)

from ..schemas.phase5_remaining import (
    CreateAuditEventInput,
    CreateBasicInput,
    CreateBundleInput,
    CreateCitationInput,
    CreateCoverageEligibilityRequestInput,
    CreateCoverageEligibilityResponseInput,
    CreateDocumentManifestInput,
    CreateImmunizationEvaluationInput,
    CreateObservationDefinitionInput,
    CreateOperationOutcomeInput,
    CreateResearchDefinitionInput,
    CreateResearchElementDefinitionInput,
    CreateResearchSubjectInput,
    CreateSpecimenDefinitionInput,
    CreateSubscriptionStatusInput,
    CreateSubstancePolymerInput,
    CreateTestReportInput,
    CreateTestScriptInput,
    SearchAuditEventInput,
    SearchBasicInput,
    SearchBundleInput,
    SearchCitationInput,
    SearchCoverageEligibilityRequestInput,
    SearchCoverageEligibilityResponseInput,
    SearchDocumentManifestInput,
    SearchImmunizationEvaluationInput,
    SearchObservationDefinitionInput,
    SearchOperationOutcomeInput,
    SearchResearchDefinitionInput,
    SearchResearchElementDefinitionInput,
    SearchResearchSubjectInput,
    SearchSpecimenDefinitionInput,
    SearchSubscriptionStatusInput,
    SearchSubstancePolymerInput,
    SearchTestReportInput,
    SearchTestScriptInput,
)


# =============================================================================
# AUTO-GENERATED OPERATIONS
# =============================================================================


# =============================================================================
# ACCOUNT OPERATIONS
# =============================================================================


async def create_account(input: CreateAccountInput) -> dict:
    """
    Create a new Account resource.
    
    Args:
        input: Account creation parameters
        
    Returns:
        Created Account resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Account", data)


async def read_account(id: str) -> dict:
    """
    Read Account resource by ID.
    
    Args:
        id: Account resource ID
        
    Returns:
        Account resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Account/{id}")


async def update_account(id: str, input: CreateAccountInput) -> dict:
    """
    Update existing Account resource.
    
    Args:
        id: Account resource ID
        input: Updated Account parameters
        
    Returns:
        Updated Account resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Account/{id}", data)


async def delete_account(id: str) -> dict:
    """
    Delete Account resource by ID.
    
    Args:
        id: Account resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Account/{id}")


async def search_account(params: SearchAccountInput) -> dict:
    """
    Search for Account resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Account resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Account", params=query_params)


# =============================================================================
# ACTIVITYDEFINITION OPERATIONS
# =============================================================================


async def create_activitydefinition(input: CreateActivityDefinitionInput) -> dict:
    """
    Create a new ActivityDefinition resource.
    
    Args:
        input: ActivityDefinition creation parameters
        
    Returns:
        Created ActivityDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ActivityDefinition", data)


async def read_activitydefinition(id: str) -> dict:
    """
    Read ActivityDefinition resource by ID.
    
    Args:
        id: ActivityDefinition resource ID
        
    Returns:
        ActivityDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ActivityDefinition/{id}")


async def update_activitydefinition(id: str, input: CreateActivityDefinitionInput) -> dict:
    """
    Update existing ActivityDefinition resource.
    
    Args:
        id: ActivityDefinition resource ID
        input: Updated ActivityDefinition parameters
        
    Returns:
        Updated ActivityDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ActivityDefinition/{id}", data)


async def delete_activitydefinition(id: str) -> dict:
    """
    Delete ActivityDefinition resource by ID.
    
    Args:
        id: ActivityDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ActivityDefinition/{id}")


async def search_activitydefinition(params: SearchActivityDefinitionInput) -> dict:
    """
    Search for ActivityDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ActivityDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ActivityDefinition", params=query_params)


# =============================================================================
# ADMINISTRABLEPRODUCTDEFINITION OPERATIONS
# =============================================================================


async def create_administrableproductdefinition(input: CreateAdministrableProductDefinitionInput) -> dict:
    """
    Create a new AdministrableProductDefinition resource.
    
    Args:
        input: AdministrableProductDefinition creation parameters
        
    Returns:
        Created AdministrableProductDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("AdministrableProductDefinition", data)


async def read_administrableproductdefinition(id: str) -> dict:
    """
    Read AdministrableProductDefinition resource by ID.
    
    Args:
        id: AdministrableProductDefinition resource ID
        
    Returns:
        AdministrableProductDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"AdministrableProductDefinition/{id}")


async def update_administrableproductdefinition(id: str, input: CreateAdministrableProductDefinitionInput) -> dict:
    """
    Update existing AdministrableProductDefinition resource.
    
    Args:
        id: AdministrableProductDefinition resource ID
        input: Updated AdministrableProductDefinition parameters
        
    Returns:
        Updated AdministrableProductDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"AdministrableProductDefinition/{id}", data)


async def delete_administrableproductdefinition(id: str) -> dict:
    """
    Delete AdministrableProductDefinition resource by ID.
    
    Args:
        id: AdministrableProductDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"AdministrableProductDefinition/{id}")


async def search_administrableproductdefinition(params: SearchAdministrableProductDefinitionInput) -> dict:
    """
    Search for AdministrableProductDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of AdministrableProductDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("AdministrableProductDefinition", params=query_params)


# =============================================================================
# ADVERSEEVENT OPERATIONS
# =============================================================================


async def create_adverseevent(input: CreateAdverseEventInput) -> dict:
    """
    Create a new AdverseEvent resource.
    
    Args:
        input: AdverseEvent creation parameters
        
    Returns:
        Created AdverseEvent resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("AdverseEvent", data)


async def read_adverseevent(id: str) -> dict:
    """
    Read AdverseEvent resource by ID.
    
    Args:
        id: AdverseEvent resource ID
        
    Returns:
        AdverseEvent resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"AdverseEvent/{id}")


async def update_adverseevent(id: str, input: CreateAdverseEventInput) -> dict:
    """
    Update existing AdverseEvent resource.
    
    Args:
        id: AdverseEvent resource ID
        input: Updated AdverseEvent parameters
        
    Returns:
        Updated AdverseEvent resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"AdverseEvent/{id}", data)


async def delete_adverseevent(id: str) -> dict:
    """
    Delete AdverseEvent resource by ID.
    
    Args:
        id: AdverseEvent resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"AdverseEvent/{id}")


async def search_adverseevent(params: SearchAdverseEventInput) -> dict:
    """
    Search for AdverseEvent resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of AdverseEvent resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("AdverseEvent", params=query_params)


# =============================================================================
# ALLERGYINTOLERANCE OPERATIONS
# =============================================================================


async def create_allergyintolerance(input: CreateAllergyIntoleranceInput) -> dict:
    """
    Create a new AllergyIntolerance resource.
    
    Args:
        input: AllergyIntolerance creation parameters
        
    Returns:
        Created AllergyIntolerance resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("AllergyIntolerance", data)


async def read_allergyintolerance(id: str) -> dict:
    """
    Read AllergyIntolerance resource by ID.
    
    Args:
        id: AllergyIntolerance resource ID
        
    Returns:
        AllergyIntolerance resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"AllergyIntolerance/{id}")


async def update_allergyintolerance(id: str, input: CreateAllergyIntoleranceInput) -> dict:
    """
    Update existing AllergyIntolerance resource.
    
    Args:
        id: AllergyIntolerance resource ID
        input: Updated AllergyIntolerance parameters
        
    Returns:
        Updated AllergyIntolerance resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"AllergyIntolerance/{id}", data)


async def delete_allergyintolerance(id: str) -> dict:
    """
    Delete AllergyIntolerance resource by ID.
    
    Args:
        id: AllergyIntolerance resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"AllergyIntolerance/{id}")


async def search_allergyintolerance(params: SearchAllergyIntoleranceInput) -> dict:
    """
    Search for AllergyIntolerance resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of AllergyIntolerance resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("AllergyIntolerance", params=query_params)


# =============================================================================
# APPOINTMENT OPERATIONS
# =============================================================================


async def create_appointment(input: CreateAppointmentInput) -> dict:
    """
    Create a new Appointment resource.
    
    Args:
        input: Appointment creation parameters
        
    Returns:
        Created Appointment resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Appointment", data)


async def read_appointment(id: str) -> dict:
    """
    Read Appointment resource by ID.
    
    Args:
        id: Appointment resource ID
        
    Returns:
        Appointment resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Appointment/{id}")


async def update_appointment(id: str, input: CreateAppointmentInput) -> dict:
    """
    Update existing Appointment resource.
    
    Args:
        id: Appointment resource ID
        input: Updated Appointment parameters
        
    Returns:
        Updated Appointment resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Appointment/{id}", data)


async def delete_appointment(id: str) -> dict:
    """
    Delete Appointment resource by ID.
    
    Args:
        id: Appointment resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Appointment/{id}")


async def search_appointment(params: SearchAppointmentInput) -> dict:
    """
    Search for Appointment resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Appointment resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Appointment", params=query_params)


# =============================================================================
# APPOINTMENTRESPONSE OPERATIONS
# =============================================================================


async def create_appointmentresponse(input: CreateAppointmentResponseInput) -> dict:
    """
    Create a new AppointmentResponse resource.
    
    Args:
        input: AppointmentResponse creation parameters
        
    Returns:
        Created AppointmentResponse resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("AppointmentResponse", data)


async def read_appointmentresponse(id: str) -> dict:
    """
    Read AppointmentResponse resource by ID.
    
    Args:
        id: AppointmentResponse resource ID
        
    Returns:
        AppointmentResponse resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"AppointmentResponse/{id}")


async def update_appointmentresponse(id: str, input: CreateAppointmentResponseInput) -> dict:
    """
    Update existing AppointmentResponse resource.
    
    Args:
        id: AppointmentResponse resource ID
        input: Updated AppointmentResponse parameters
        
    Returns:
        Updated AppointmentResponse resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"AppointmentResponse/{id}", data)


async def delete_appointmentresponse(id: str) -> dict:
    """
    Delete AppointmentResponse resource by ID.
    
    Args:
        id: AppointmentResponse resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"AppointmentResponse/{id}")


async def search_appointmentresponse(params: SearchAppointmentResponseInput) -> dict:
    """
    Search for AppointmentResponse resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of AppointmentResponse resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("AppointmentResponse", params=query_params)


# =============================================================================
# AUDITEVENT OPERATIONS
# =============================================================================


async def create_auditevent(input: CreateAuditEventInput) -> dict:
    """
    Create a new AuditEvent resource.
    
    Args:
        input: AuditEvent creation parameters
        
    Returns:
        Created AuditEvent resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("AuditEvent", data)


async def read_auditevent(id: str) -> dict:
    """
    Read AuditEvent resource by ID.
    
    Args:
        id: AuditEvent resource ID
        
    Returns:
        AuditEvent resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"AuditEvent/{id}")


async def update_auditevent(id: str, input: CreateAuditEventInput) -> dict:
    """
    Update existing AuditEvent resource.
    
    Args:
        id: AuditEvent resource ID
        input: Updated AuditEvent parameters
        
    Returns:
        Updated AuditEvent resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"AuditEvent/{id}", data)


async def delete_auditevent(id: str) -> dict:
    """
    Delete AuditEvent resource by ID.
    
    Args:
        id: AuditEvent resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"AuditEvent/{id}")


async def search_auditevent(params: SearchAuditEventInput) -> dict:
    """
    Search for AuditEvent resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of AuditEvent resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("AuditEvent", params=query_params)


# =============================================================================
# BASIC OPERATIONS
# =============================================================================


async def create_basic(input: CreateBasicInput) -> dict:
    """
    Create a new Basic resource.
    
    Args:
        input: Basic creation parameters
        
    Returns:
        Created Basic resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Basic", data)


async def read_basic(id: str) -> dict:
    """
    Read Basic resource by ID.
    
    Args:
        id: Basic resource ID
        
    Returns:
        Basic resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Basic/{id}")


async def update_basic(id: str, input: CreateBasicInput) -> dict:
    """
    Update existing Basic resource.
    
    Args:
        id: Basic resource ID
        input: Updated Basic parameters
        
    Returns:
        Updated Basic resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Basic/{id}", data)


async def delete_basic(id: str) -> dict:
    """
    Delete Basic resource by ID.
    
    Args:
        id: Basic resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Basic/{id}")


async def search_basic(params: SearchBasicInput) -> dict:
    """
    Search for Basic resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Basic resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Basic", params=query_params)


# =============================================================================
# BINARY OPERATIONS
# =============================================================================


async def create_binary(input: CreateBinaryInput) -> dict:
    """
    Create a new Binary resource.
    
    Args:
        input: Binary creation parameters
        
    Returns:
        Created Binary resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Binary", data)


async def read_binary(id: str) -> dict:
    """
    Read Binary resource by ID.
    
    Args:
        id: Binary resource ID
        
    Returns:
        Binary resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Binary/{id}")


async def update_binary(id: str, input: CreateBinaryInput) -> dict:
    """
    Update existing Binary resource.
    
    Args:
        id: Binary resource ID
        input: Updated Binary parameters
        
    Returns:
        Updated Binary resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Binary/{id}", data)


async def delete_binary(id: str) -> dict:
    """
    Delete Binary resource by ID.
    
    Args:
        id: Binary resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Binary/{id}")


async def search_binary(params: SearchBinaryInput) -> dict:
    """
    Search for Binary resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Binary resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Binary", params=query_params)


# =============================================================================
# BIOLOGICALLYDERIVEDPRODUCT OPERATIONS
# =============================================================================


async def create_biologicallyderivedproduct(input: CreateBiologicallyDerivedProductInput) -> dict:
    """
    Create a new BiologicallyDerivedProduct resource.
    
    Args:
        input: BiologicallyDerivedProduct creation parameters
        
    Returns:
        Created BiologicallyDerivedProduct resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("BiologicallyDerivedProduct", data)


async def read_biologicallyderivedproduct(id: str) -> dict:
    """
    Read BiologicallyDerivedProduct resource by ID.
    
    Args:
        id: BiologicallyDerivedProduct resource ID
        
    Returns:
        BiologicallyDerivedProduct resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"BiologicallyDerivedProduct/{id}")


async def update_biologicallyderivedproduct(id: str, input: CreateBiologicallyDerivedProductInput) -> dict:
    """
    Update existing BiologicallyDerivedProduct resource.
    
    Args:
        id: BiologicallyDerivedProduct resource ID
        input: Updated BiologicallyDerivedProduct parameters
        
    Returns:
        Updated BiologicallyDerivedProduct resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"BiologicallyDerivedProduct/{id}", data)


async def delete_biologicallyderivedproduct(id: str) -> dict:
    """
    Delete BiologicallyDerivedProduct resource by ID.
    
    Args:
        id: BiologicallyDerivedProduct resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"BiologicallyDerivedProduct/{id}")


# =============================================================================
# BODYSTRUCTURE OPERATIONS
# =============================================================================


async def create_bodystructure(input: CreateBodyStructureInput) -> dict:
    """
    Create a new BodyStructure resource.
    
    Args:
        input: BodyStructure creation parameters
        
    Returns:
        Created BodyStructure resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("BodyStructure", data)


async def read_bodystructure(id: str) -> dict:
    """
    Read BodyStructure resource by ID.
    
    Args:
        id: BodyStructure resource ID
        
    Returns:
        BodyStructure resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"BodyStructure/{id}")


async def update_bodystructure(id: str, input: CreateBodyStructureInput) -> dict:
    """
    Update existing BodyStructure resource.
    
    Args:
        id: BodyStructure resource ID
        input: Updated BodyStructure parameters
        
    Returns:
        Updated BodyStructure resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"BodyStructure/{id}", data)


async def delete_bodystructure(id: str) -> dict:
    """
    Delete BodyStructure resource by ID.
    
    Args:
        id: BodyStructure resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"BodyStructure/{id}")


async def search_bodystructure(params: SearchBodyStructureInput) -> dict:
    """
    Search for BodyStructure resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of BodyStructure resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("BodyStructure", params=query_params)


# =============================================================================
# BUNDLE OPERATIONS
# =============================================================================


async def create_bundle(input: CreateBundleInput) -> dict:
    """
    Create a new Bundle resource.
    
    Args:
        input: Bundle creation parameters
        
    Returns:
        Created Bundle resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Bundle", data)


async def read_bundle(id: str) -> dict:
    """
    Read Bundle resource by ID.
    
    Args:
        id: Bundle resource ID
        
    Returns:
        Bundle resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Bundle/{id}")


async def update_bundle(id: str, input: CreateBundleInput) -> dict:
    """
    Update existing Bundle resource.
    
    Args:
        id: Bundle resource ID
        input: Updated Bundle parameters
        
    Returns:
        Updated Bundle resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Bundle/{id}", data)


async def delete_bundle(id: str) -> dict:
    """
    Delete Bundle resource by ID.
    
    Args:
        id: Bundle resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Bundle/{id}")


async def search_bundle(params: SearchBundleInput) -> dict:
    """
    Search for Bundle resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Bundle resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Bundle", params=query_params)


# =============================================================================
# CAPABILITYSTATEMENT OPERATIONS
# =============================================================================


async def create_capabilitystatement(input: CreateCapabilityStatementInput) -> dict:
    """
    Create a new CapabilityStatement resource.
    
    Args:
        input: CapabilityStatement creation parameters
        
    Returns:
        Created CapabilityStatement resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("CapabilityStatement", data)


async def read_capabilitystatement(id: str) -> dict:
    """
    Read CapabilityStatement resource by ID.
    
    Args:
        id: CapabilityStatement resource ID
        
    Returns:
        CapabilityStatement resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"CapabilityStatement/{id}")


async def update_capabilitystatement(id: str, input: CreateCapabilityStatementInput) -> dict:
    """
    Update existing CapabilityStatement resource.
    
    Args:
        id: CapabilityStatement resource ID
        input: Updated CapabilityStatement parameters
        
    Returns:
        Updated CapabilityStatement resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"CapabilityStatement/{id}", data)


async def delete_capabilitystatement(id: str) -> dict:
    """
    Delete CapabilityStatement resource by ID.
    
    Args:
        id: CapabilityStatement resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"CapabilityStatement/{id}")


async def search_capabilitystatement(params: SearchCapabilityStatementInput) -> dict:
    """
    Search for CapabilityStatement resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of CapabilityStatement resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("CapabilityStatement", params=query_params)


# =============================================================================
# CAREPLAN OPERATIONS
# =============================================================================


async def create_careplan(input: CreateCarePlanInput) -> dict:
    """
    Create a new CarePlan resource.
    
    Args:
        input: CarePlan creation parameters
        
    Returns:
        Created CarePlan resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("CarePlan", data)


async def read_careplan(id: str) -> dict:
    """
    Read CarePlan resource by ID.
    
    Args:
        id: CarePlan resource ID
        
    Returns:
        CarePlan resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"CarePlan/{id}")


async def update_careplan(id: str, input: CreateCarePlanInput) -> dict:
    """
    Update existing CarePlan resource.
    
    Args:
        id: CarePlan resource ID
        input: Updated CarePlan parameters
        
    Returns:
        Updated CarePlan resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"CarePlan/{id}", data)


async def delete_careplan(id: str) -> dict:
    """
    Delete CarePlan resource by ID.
    
    Args:
        id: CarePlan resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"CarePlan/{id}")


async def search_careplan(params: SearchCarePlanInput) -> dict:
    """
    Search for CarePlan resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of CarePlan resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("CarePlan", params=query_params)


# =============================================================================
# CARETEAM OPERATIONS
# =============================================================================


async def create_careteam(input: CreateCareTeamInput) -> dict:
    """
    Create a new CareTeam resource.
    
    Args:
        input: CareTeam creation parameters
        
    Returns:
        Created CareTeam resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("CareTeam", data)


async def read_careteam(id: str) -> dict:
    """
    Read CareTeam resource by ID.
    
    Args:
        id: CareTeam resource ID
        
    Returns:
        CareTeam resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"CareTeam/{id}")


async def update_careteam(id: str, input: CreateCareTeamInput) -> dict:
    """
    Update existing CareTeam resource.
    
    Args:
        id: CareTeam resource ID
        input: Updated CareTeam parameters
        
    Returns:
        Updated CareTeam resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"CareTeam/{id}", data)


async def delete_careteam(id: str) -> dict:
    """
    Delete CareTeam resource by ID.
    
    Args:
        id: CareTeam resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"CareTeam/{id}")


async def search_careteam(params: SearchCareTeamInput) -> dict:
    """
    Search for CareTeam resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of CareTeam resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("CareTeam", params=query_params)


# =============================================================================
# CHARGEITEM OPERATIONS
# =============================================================================


async def create_chargeitem(input: CreateChargeItemInput) -> dict:
    """
    Create a new ChargeItem resource.
    
    Args:
        input: ChargeItem creation parameters
        
    Returns:
        Created ChargeItem resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ChargeItem", data)


async def read_chargeitem(id: str) -> dict:
    """
    Read ChargeItem resource by ID.
    
    Args:
        id: ChargeItem resource ID
        
    Returns:
        ChargeItem resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ChargeItem/{id}")


async def update_chargeitem(id: str, input: CreateChargeItemInput) -> dict:
    """
    Update existing ChargeItem resource.
    
    Args:
        id: ChargeItem resource ID
        input: Updated ChargeItem parameters
        
    Returns:
        Updated ChargeItem resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ChargeItem/{id}", data)


async def delete_chargeitem(id: str) -> dict:
    """
    Delete ChargeItem resource by ID.
    
    Args:
        id: ChargeItem resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ChargeItem/{id}")


async def search_chargeitem(params: SearchChargeItemInput) -> dict:
    """
    Search for ChargeItem resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ChargeItem resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ChargeItem", params=query_params)


# =============================================================================
# CHARGEITEMDEFINITION OPERATIONS
# =============================================================================


async def create_chargeitemdefinition(input: CreateChargeItemDefinitionInput) -> dict:
    """
    Create a new ChargeItemDefinition resource.
    
    Args:
        input: ChargeItemDefinition creation parameters
        
    Returns:
        Created ChargeItemDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ChargeItemDefinition", data)


async def read_chargeitemdefinition(id: str) -> dict:
    """
    Read ChargeItemDefinition resource by ID.
    
    Args:
        id: ChargeItemDefinition resource ID
        
    Returns:
        ChargeItemDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ChargeItemDefinition/{id}")


async def update_chargeitemdefinition(id: str, input: CreateChargeItemDefinitionInput) -> dict:
    """
    Update existing ChargeItemDefinition resource.
    
    Args:
        id: ChargeItemDefinition resource ID
        input: Updated ChargeItemDefinition parameters
        
    Returns:
        Updated ChargeItemDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ChargeItemDefinition/{id}", data)


async def delete_chargeitemdefinition(id: str) -> dict:
    """
    Delete ChargeItemDefinition resource by ID.
    
    Args:
        id: ChargeItemDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ChargeItemDefinition/{id}")


async def search_chargeitemdefinition(params: SearchChargeItemDefinitionInput) -> dict:
    """
    Search for ChargeItemDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ChargeItemDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ChargeItemDefinition", params=query_params)


# =============================================================================
# CITATION OPERATIONS
# =============================================================================


async def create_citation(input: CreateCitationInput) -> dict:
    """
    Create a new Citation resource.
    
    Args:
        input: Citation creation parameters
        
    Returns:
        Created Citation resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Citation", data)


async def read_citation(id: str) -> dict:
    """
    Read Citation resource by ID.
    
    Args:
        id: Citation resource ID
        
    Returns:
        Citation resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Citation/{id}")


async def update_citation(id: str, input: CreateCitationInput) -> dict:
    """
    Update existing Citation resource.
    
    Args:
        id: Citation resource ID
        input: Updated Citation parameters
        
    Returns:
        Updated Citation resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Citation/{id}", data)


async def delete_citation(id: str) -> dict:
    """
    Delete Citation resource by ID.
    
    Args:
        id: Citation resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Citation/{id}")


async def search_citation(params: SearchCitationInput) -> dict:
    """
    Search for Citation resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Citation resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Citation", params=query_params)


# =============================================================================
# CLAIM OPERATIONS
# =============================================================================


async def create_claim(input: CreateClaimInput) -> dict:
    """
    Create a new Claim resource.
    
    Args:
        input: Claim creation parameters
        
    Returns:
        Created Claim resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Claim", data)


async def read_claim(id: str) -> dict:
    """
    Read Claim resource by ID.
    
    Args:
        id: Claim resource ID
        
    Returns:
        Claim resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Claim/{id}")


async def update_claim(id: str, input: CreateClaimInput) -> dict:
    """
    Update existing Claim resource.
    
    Args:
        id: Claim resource ID
        input: Updated Claim parameters
        
    Returns:
        Updated Claim resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Claim/{id}", data)


async def delete_claim(id: str) -> dict:
    """
    Delete Claim resource by ID.
    
    Args:
        id: Claim resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Claim/{id}")


async def search_claim(params: SearchClaimInput) -> dict:
    """
    Search for Claim resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Claim resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Claim", params=query_params)


# =============================================================================
# CLAIMRESPONSE OPERATIONS
# =============================================================================


async def create_claimresponse(input: CreateClaimResponseInput) -> dict:
    """
    Create a new ClaimResponse resource.
    
    Args:
        input: ClaimResponse creation parameters
        
    Returns:
        Created ClaimResponse resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ClaimResponse", data)


async def read_claimresponse(id: str) -> dict:
    """
    Read ClaimResponse resource by ID.
    
    Args:
        id: ClaimResponse resource ID
        
    Returns:
        ClaimResponse resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ClaimResponse/{id}")


async def update_claimresponse(id: str, input: CreateClaimResponseInput) -> dict:
    """
    Update existing ClaimResponse resource.
    
    Args:
        id: ClaimResponse resource ID
        input: Updated ClaimResponse parameters
        
    Returns:
        Updated ClaimResponse resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ClaimResponse/{id}", data)


async def delete_claimresponse(id: str) -> dict:
    """
    Delete ClaimResponse resource by ID.
    
    Args:
        id: ClaimResponse resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ClaimResponse/{id}")


async def search_claimresponse(params: SearchClaimResponseInput) -> dict:
    """
    Search for ClaimResponse resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ClaimResponse resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ClaimResponse", params=query_params)


# =============================================================================
# CLINICALIMPRESSION OPERATIONS
# =============================================================================


async def create_clinicalimpression(input: CreateClinicalImpressionInput) -> dict:
    """
    Create a new ClinicalImpression resource.
    
    Args:
        input: ClinicalImpression creation parameters
        
    Returns:
        Created ClinicalImpression resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ClinicalImpression", data)


async def read_clinicalimpression(id: str) -> dict:
    """
    Read ClinicalImpression resource by ID.
    
    Args:
        id: ClinicalImpression resource ID
        
    Returns:
        ClinicalImpression resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ClinicalImpression/{id}")


async def update_clinicalimpression(id: str, input: CreateClinicalImpressionInput) -> dict:
    """
    Update existing ClinicalImpression resource.
    
    Args:
        id: ClinicalImpression resource ID
        input: Updated ClinicalImpression parameters
        
    Returns:
        Updated ClinicalImpression resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ClinicalImpression/{id}", data)


async def delete_clinicalimpression(id: str) -> dict:
    """
    Delete ClinicalImpression resource by ID.
    
    Args:
        id: ClinicalImpression resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ClinicalImpression/{id}")


async def search_clinicalimpression(params: SearchClinicalImpressionInput) -> dict:
    """
    Search for ClinicalImpression resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ClinicalImpression resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ClinicalImpression", params=query_params)


# =============================================================================
# CLINICALUSEDEFINITION OPERATIONS
# =============================================================================


async def create_clinicalusedefinition(input: CreateClinicalUseDefinitionInput) -> dict:
    """
    Create a new ClinicalUseDefinition resource.
    
    Args:
        input: ClinicalUseDefinition creation parameters
        
    Returns:
        Created ClinicalUseDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ClinicalUseDefinition", data)


async def read_clinicalusedefinition(id: str) -> dict:
    """
    Read ClinicalUseDefinition resource by ID.
    
    Args:
        id: ClinicalUseDefinition resource ID
        
    Returns:
        ClinicalUseDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ClinicalUseDefinition/{id}")


async def update_clinicalusedefinition(id: str, input: CreateClinicalUseDefinitionInput) -> dict:
    """
    Update existing ClinicalUseDefinition resource.
    
    Args:
        id: ClinicalUseDefinition resource ID
        input: Updated ClinicalUseDefinition parameters
        
    Returns:
        Updated ClinicalUseDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ClinicalUseDefinition/{id}", data)


async def delete_clinicalusedefinition(id: str) -> dict:
    """
    Delete ClinicalUseDefinition resource by ID.
    
    Args:
        id: ClinicalUseDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ClinicalUseDefinition/{id}")


async def search_clinicalusedefinition(params: SearchClinicalUseDefinitionInput) -> dict:
    """
    Search for ClinicalUseDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ClinicalUseDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ClinicalUseDefinition", params=query_params)


# =============================================================================
# CODESYSTEM OPERATIONS
# =============================================================================


async def create_codesystem(input: CreateCodeSystemInput) -> dict:
    """
    Create a new CodeSystem resource.
    
    Args:
        input: CodeSystem creation parameters
        
    Returns:
        Created CodeSystem resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("CodeSystem", data)


async def read_codesystem(id: str) -> dict:
    """
    Read CodeSystem resource by ID.
    
    Args:
        id: CodeSystem resource ID
        
    Returns:
        CodeSystem resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"CodeSystem/{id}")


async def update_codesystem(id: str, input: CreateCodeSystemInput) -> dict:
    """
    Update existing CodeSystem resource.
    
    Args:
        id: CodeSystem resource ID
        input: Updated CodeSystem parameters
        
    Returns:
        Updated CodeSystem resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"CodeSystem/{id}", data)


async def delete_codesystem(id: str) -> dict:
    """
    Delete CodeSystem resource by ID.
    
    Args:
        id: CodeSystem resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"CodeSystem/{id}")


async def search_codesystem(params: SearchCodeSystemInput) -> dict:
    """
    Search for CodeSystem resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of CodeSystem resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("CodeSystem", params=query_params)


# =============================================================================
# COMMUNICATION OPERATIONS
# =============================================================================


async def create_communication(input: CreateCommunicationInput) -> dict:
    """
    Create a new Communication resource.
    
    Args:
        input: Communication creation parameters
        
    Returns:
        Created Communication resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Communication", data)


async def read_communication(id: str) -> dict:
    """
    Read Communication resource by ID.
    
    Args:
        id: Communication resource ID
        
    Returns:
        Communication resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Communication/{id}")


async def update_communication(id: str, input: CreateCommunicationInput) -> dict:
    """
    Update existing Communication resource.
    
    Args:
        id: Communication resource ID
        input: Updated Communication parameters
        
    Returns:
        Updated Communication resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Communication/{id}", data)


async def delete_communication(id: str) -> dict:
    """
    Delete Communication resource by ID.
    
    Args:
        id: Communication resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Communication/{id}")


async def search_communication(params: SearchCommunicationInput) -> dict:
    """
    Search for Communication resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Communication resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Communication", params=query_params)


# =============================================================================
# COMMUNICATIONREQUEST OPERATIONS
# =============================================================================


async def create_communicationrequest(input: CreateCommunicationRequestInput) -> dict:
    """
    Create a new CommunicationRequest resource.
    
    Args:
        input: CommunicationRequest creation parameters
        
    Returns:
        Created CommunicationRequest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("CommunicationRequest", data)


async def read_communicationrequest(id: str) -> dict:
    """
    Read CommunicationRequest resource by ID.
    
    Args:
        id: CommunicationRequest resource ID
        
    Returns:
        CommunicationRequest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"CommunicationRequest/{id}")


async def update_communicationrequest(id: str, input: CreateCommunicationRequestInput) -> dict:
    """
    Update existing CommunicationRequest resource.
    
    Args:
        id: CommunicationRequest resource ID
        input: Updated CommunicationRequest parameters
        
    Returns:
        Updated CommunicationRequest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"CommunicationRequest/{id}", data)


async def delete_communicationrequest(id: str) -> dict:
    """
    Delete CommunicationRequest resource by ID.
    
    Args:
        id: CommunicationRequest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"CommunicationRequest/{id}")


async def search_communicationrequest(params: SearchCommunicationRequestInput) -> dict:
    """
    Search for CommunicationRequest resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of CommunicationRequest resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("CommunicationRequest", params=query_params)


# =============================================================================
# COMPARTMENTDEFINITION OPERATIONS
# =============================================================================


async def create_compartmentdefinition(input: CreateCompartmentDefinitionInput) -> dict:
    """
    Create a new CompartmentDefinition resource.
    
    Args:
        input: CompartmentDefinition creation parameters
        
    Returns:
        Created CompartmentDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("CompartmentDefinition", data)


async def read_compartmentdefinition(id: str) -> dict:
    """
    Read CompartmentDefinition resource by ID.
    
    Args:
        id: CompartmentDefinition resource ID
        
    Returns:
        CompartmentDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"CompartmentDefinition/{id}")


async def update_compartmentdefinition(id: str, input: CreateCompartmentDefinitionInput) -> dict:
    """
    Update existing CompartmentDefinition resource.
    
    Args:
        id: CompartmentDefinition resource ID
        input: Updated CompartmentDefinition parameters
        
    Returns:
        Updated CompartmentDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"CompartmentDefinition/{id}", data)


async def delete_compartmentdefinition(id: str) -> dict:
    """
    Delete CompartmentDefinition resource by ID.
    
    Args:
        id: CompartmentDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"CompartmentDefinition/{id}")


async def search_compartmentdefinition(params: SearchCompartmentDefinitionInput) -> dict:
    """
    Search for CompartmentDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of CompartmentDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("CompartmentDefinition", params=query_params)


# =============================================================================
# COMPOSITION OPERATIONS
# =============================================================================


async def create_composition(input: CreateCompositionInput) -> dict:
    """
    Create a new Composition resource.
    
    Args:
        input: Composition creation parameters
        
    Returns:
        Created Composition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Composition", data)


async def read_composition(id: str) -> dict:
    """
    Read Composition resource by ID.
    
    Args:
        id: Composition resource ID
        
    Returns:
        Composition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Composition/{id}")


async def update_composition(id: str, input: CreateCompositionInput) -> dict:
    """
    Update existing Composition resource.
    
    Args:
        id: Composition resource ID
        input: Updated Composition parameters
        
    Returns:
        Updated Composition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Composition/{id}", data)


async def delete_composition(id: str) -> dict:
    """
    Delete Composition resource by ID.
    
    Args:
        id: Composition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Composition/{id}")


async def search_composition(params: SearchCompositionInput) -> dict:
    """
    Search for Composition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Composition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Composition", params=query_params)


# =============================================================================
# CONCEPTMAP OPERATIONS
# =============================================================================


async def create_conceptmap(input: CreateConceptMapInput) -> dict:
    """
    Create a new ConceptMap resource.
    
    Args:
        input: ConceptMap creation parameters
        
    Returns:
        Created ConceptMap resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ConceptMap", data)


async def read_conceptmap(id: str) -> dict:
    """
    Read ConceptMap resource by ID.
    
    Args:
        id: ConceptMap resource ID
        
    Returns:
        ConceptMap resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ConceptMap/{id}")


async def update_conceptmap(id: str, input: CreateConceptMapInput) -> dict:
    """
    Update existing ConceptMap resource.
    
    Args:
        id: ConceptMap resource ID
        input: Updated ConceptMap parameters
        
    Returns:
        Updated ConceptMap resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ConceptMap/{id}", data)


async def delete_conceptmap(id: str) -> dict:
    """
    Delete ConceptMap resource by ID.
    
    Args:
        id: ConceptMap resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ConceptMap/{id}")


async def search_conceptmap(params: SearchConceptMapInput) -> dict:
    """
    Search for ConceptMap resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ConceptMap resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ConceptMap", params=query_params)


# =============================================================================
# CONDITION OPERATIONS
# =============================================================================


async def create_condition(input: CreateConditionInput) -> dict:
    """
    Create a new Condition resource.
    
    Args:
        input: Condition creation parameters
        
    Returns:
        Created Condition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Condition", data)


async def read_condition(id: str) -> dict:
    """
    Read Condition resource by ID.
    
    Args:
        id: Condition resource ID
        
    Returns:
        Condition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Condition/{id}")


async def update_condition(id: str, input: CreateConditionInput) -> dict:
    """
    Update existing Condition resource.
    
    Args:
        id: Condition resource ID
        input: Updated Condition parameters
        
    Returns:
        Updated Condition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Condition/{id}", data)


async def delete_condition(id: str) -> dict:
    """
    Delete Condition resource by ID.
    
    Args:
        id: Condition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Condition/{id}")


async def search_condition(params: SearchConditionInput) -> dict:
    """
    Search for Condition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Condition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Condition", params=query_params)


# =============================================================================
# CONSENT OPERATIONS
# =============================================================================


async def create_consent(input: CreateConsentInput) -> dict:
    """
    Create a new Consent resource.
    
    Args:
        input: Consent creation parameters
        
    Returns:
        Created Consent resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Consent", data)


async def read_consent(id: str) -> dict:
    """
    Read Consent resource by ID.
    
    Args:
        id: Consent resource ID
        
    Returns:
        Consent resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Consent/{id}")


async def update_consent(id: str, input: CreateConsentInput) -> dict:
    """
    Update existing Consent resource.
    
    Args:
        id: Consent resource ID
        input: Updated Consent parameters
        
    Returns:
        Updated Consent resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Consent/{id}", data)


async def delete_consent(id: str) -> dict:
    """
    Delete Consent resource by ID.
    
    Args:
        id: Consent resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Consent/{id}")


async def search_consent(params: SearchConsentInput) -> dict:
    """
    Search for Consent resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Consent resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Consent", params=query_params)


# =============================================================================
# CONTRACT OPERATIONS
# =============================================================================


async def create_contract(input: CreateContractInput) -> dict:
    """
    Create a new Contract resource.
    
    Args:
        input: Contract creation parameters
        
    Returns:
        Created Contract resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Contract", data)


async def read_contract(id: str) -> dict:
    """
    Read Contract resource by ID.
    
    Args:
        id: Contract resource ID
        
    Returns:
        Contract resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Contract/{id}")


async def update_contract(id: str, input: CreateContractInput) -> dict:
    """
    Update existing Contract resource.
    
    Args:
        id: Contract resource ID
        input: Updated Contract parameters
        
    Returns:
        Updated Contract resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Contract/{id}", data)


async def delete_contract(id: str) -> dict:
    """
    Delete Contract resource by ID.
    
    Args:
        id: Contract resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Contract/{id}")


async def search_contract(params: SearchContractInput) -> dict:
    """
    Search for Contract resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Contract resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Contract", params=query_params)


# =============================================================================
# COVERAGE OPERATIONS
# =============================================================================


async def create_coverage(input: CreateCoverageInput) -> dict:
    """
    Create a new Coverage resource.
    
    Args:
        input: Coverage creation parameters
        
    Returns:
        Created Coverage resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Coverage", data)


async def read_coverage(id: str) -> dict:
    """
    Read Coverage resource by ID.
    
    Args:
        id: Coverage resource ID
        
    Returns:
        Coverage resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Coverage/{id}")


async def update_coverage(id: str, input: CreateCoverageInput) -> dict:
    """
    Update existing Coverage resource.
    
    Args:
        id: Coverage resource ID
        input: Updated Coverage parameters
        
    Returns:
        Updated Coverage resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Coverage/{id}", data)


async def delete_coverage(id: str) -> dict:
    """
    Delete Coverage resource by ID.
    
    Args:
        id: Coverage resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Coverage/{id}")


async def search_coverage(params: SearchCoverageInput) -> dict:
    """
    Search for Coverage resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Coverage resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Coverage", params=query_params)


# =============================================================================
# COVERAGEELIGIBILITYREQUEST OPERATIONS
# =============================================================================


async def create_coverageeligibilityrequest(input: CreateCoverageEligibilityRequestInput) -> dict:
    """
    Create a new CoverageEligibilityRequest resource.
    
    Args:
        input: CoverageEligibilityRequest creation parameters
        
    Returns:
        Created CoverageEligibilityRequest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("CoverageEligibilityRequest", data)


async def read_coverageeligibilityrequest(id: str) -> dict:
    """
    Read CoverageEligibilityRequest resource by ID.
    
    Args:
        id: CoverageEligibilityRequest resource ID
        
    Returns:
        CoverageEligibilityRequest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"CoverageEligibilityRequest/{id}")


async def update_coverageeligibilityrequest(id: str, input: CreateCoverageEligibilityRequestInput) -> dict:
    """
    Update existing CoverageEligibilityRequest resource.
    
    Args:
        id: CoverageEligibilityRequest resource ID
        input: Updated CoverageEligibilityRequest parameters
        
    Returns:
        Updated CoverageEligibilityRequest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"CoverageEligibilityRequest/{id}", data)


async def delete_coverageeligibilityrequest(id: str) -> dict:
    """
    Delete CoverageEligibilityRequest resource by ID.
    
    Args:
        id: CoverageEligibilityRequest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"CoverageEligibilityRequest/{id}")


async def search_coverageeligibilityrequest(params: SearchCoverageEligibilityRequestInput) -> dict:
    """
    Search for CoverageEligibilityRequest resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of CoverageEligibilityRequest resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("CoverageEligibilityRequest", params=query_params)


# =============================================================================
# COVERAGEELIGIBILITYRESPONSE OPERATIONS
# =============================================================================


async def create_coverageeligibilityresponse(input: CreateCoverageEligibilityResponseInput) -> dict:
    """
    Create a new CoverageEligibilityResponse resource.
    
    Args:
        input: CoverageEligibilityResponse creation parameters
        
    Returns:
        Created CoverageEligibilityResponse resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("CoverageEligibilityResponse", data)


async def read_coverageeligibilityresponse(id: str) -> dict:
    """
    Read CoverageEligibilityResponse resource by ID.
    
    Args:
        id: CoverageEligibilityResponse resource ID
        
    Returns:
        CoverageEligibilityResponse resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"CoverageEligibilityResponse/{id}")


async def update_coverageeligibilityresponse(id: str, input: CreateCoverageEligibilityResponseInput) -> dict:
    """
    Update existing CoverageEligibilityResponse resource.
    
    Args:
        id: CoverageEligibilityResponse resource ID
        input: Updated CoverageEligibilityResponse parameters
        
    Returns:
        Updated CoverageEligibilityResponse resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"CoverageEligibilityResponse/{id}", data)


async def delete_coverageeligibilityresponse(id: str) -> dict:
    """
    Delete CoverageEligibilityResponse resource by ID.
    
    Args:
        id: CoverageEligibilityResponse resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"CoverageEligibilityResponse/{id}")


async def search_coverageeligibilityresponse(params: SearchCoverageEligibilityResponseInput) -> dict:
    """
    Search for CoverageEligibilityResponse resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of CoverageEligibilityResponse resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("CoverageEligibilityResponse", params=query_params)


# =============================================================================
# DEVICE OPERATIONS
# =============================================================================


async def create_device(input: CreateDeviceInput) -> dict:
    """
    Create a new Device resource.
    
    Args:
        input: Device creation parameters
        
    Returns:
        Created Device resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Device", data)


async def read_device(id: str) -> dict:
    """
    Read Device resource by ID.
    
    Args:
        id: Device resource ID
        
    Returns:
        Device resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Device/{id}")


async def update_device(id: str, input: CreateDeviceInput) -> dict:
    """
    Update existing Device resource.
    
    Args:
        id: Device resource ID
        input: Updated Device parameters
        
    Returns:
        Updated Device resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Device/{id}", data)


async def delete_device(id: str) -> dict:
    """
    Delete Device resource by ID.
    
    Args:
        id: Device resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Device/{id}")


async def search_device(params: SearchDeviceInput) -> dict:
    """
    Search for Device resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Device resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Device", params=query_params)


# =============================================================================
# DEVICEDEFINITION OPERATIONS
# =============================================================================


async def create_devicedefinition(input: CreateDeviceDefinitionInput) -> dict:
    """
    Create a new DeviceDefinition resource.
    
    Args:
        input: DeviceDefinition creation parameters
        
    Returns:
        Created DeviceDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("DeviceDefinition", data)


async def read_devicedefinition(id: str) -> dict:
    """
    Read DeviceDefinition resource by ID.
    
    Args:
        id: DeviceDefinition resource ID
        
    Returns:
        DeviceDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"DeviceDefinition/{id}")


async def update_devicedefinition(id: str, input: CreateDeviceDefinitionInput) -> dict:
    """
    Update existing DeviceDefinition resource.
    
    Args:
        id: DeviceDefinition resource ID
        input: Updated DeviceDefinition parameters
        
    Returns:
        Updated DeviceDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"DeviceDefinition/{id}", data)


async def delete_devicedefinition(id: str) -> dict:
    """
    Delete DeviceDefinition resource by ID.
    
    Args:
        id: DeviceDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"DeviceDefinition/{id}")


async def search_devicedefinition(params: SearchDeviceDefinitionInput) -> dict:
    """
    Search for DeviceDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of DeviceDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("DeviceDefinition", params=query_params)


# =============================================================================
# DEVICEMETRIC OPERATIONS
# =============================================================================


async def create_devicemetric(input: CreateDeviceMetricInput) -> dict:
    """
    Create a new DeviceMetric resource.
    
    Args:
        input: DeviceMetric creation parameters
        
    Returns:
        Created DeviceMetric resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("DeviceMetric", data)


async def read_devicemetric(id: str) -> dict:
    """
    Read DeviceMetric resource by ID.
    
    Args:
        id: DeviceMetric resource ID
        
    Returns:
        DeviceMetric resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"DeviceMetric/{id}")


async def update_devicemetric(id: str, input: CreateDeviceMetricInput) -> dict:
    """
    Update existing DeviceMetric resource.
    
    Args:
        id: DeviceMetric resource ID
        input: Updated DeviceMetric parameters
        
    Returns:
        Updated DeviceMetric resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"DeviceMetric/{id}", data)


async def delete_devicemetric(id: str) -> dict:
    """
    Delete DeviceMetric resource by ID.
    
    Args:
        id: DeviceMetric resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"DeviceMetric/{id}")


async def search_devicemetric(params: SearchDeviceMetricInput) -> dict:
    """
    Search for DeviceMetric resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of DeviceMetric resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("DeviceMetric", params=query_params)


# =============================================================================
# DEVICEREQUEST OPERATIONS
# =============================================================================


async def create_devicerequest(input: CreateDeviceRequestInput) -> dict:
    """
    Create a new DeviceRequest resource.
    
    Args:
        input: DeviceRequest creation parameters
        
    Returns:
        Created DeviceRequest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("DeviceRequest", data)


async def read_devicerequest(id: str) -> dict:
    """
    Read DeviceRequest resource by ID.
    
    Args:
        id: DeviceRequest resource ID
        
    Returns:
        DeviceRequest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"DeviceRequest/{id}")


async def update_devicerequest(id: str, input: CreateDeviceRequestInput) -> dict:
    """
    Update existing DeviceRequest resource.
    
    Args:
        id: DeviceRequest resource ID
        input: Updated DeviceRequest parameters
        
    Returns:
        Updated DeviceRequest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"DeviceRequest/{id}", data)


async def delete_devicerequest(id: str) -> dict:
    """
    Delete DeviceRequest resource by ID.
    
    Args:
        id: DeviceRequest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"DeviceRequest/{id}")


# =============================================================================
# DEVICEUSESTATEMENT OPERATIONS
# =============================================================================


async def create_deviceusestatement(input: CreateDeviceUseStatementInput) -> dict:
    """
    Create a new DeviceUseStatement resource.
    
    Args:
        input: DeviceUseStatement creation parameters
        
    Returns:
        Created DeviceUseStatement resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("DeviceUseStatement", data)


async def read_deviceusestatement(id: str) -> dict:
    """
    Read DeviceUseStatement resource by ID.
    
    Args:
        id: DeviceUseStatement resource ID
        
    Returns:
        DeviceUseStatement resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"DeviceUseStatement/{id}")


async def update_deviceusestatement(id: str, input: CreateDeviceUseStatementInput) -> dict:
    """
    Update existing DeviceUseStatement resource.
    
    Args:
        id: DeviceUseStatement resource ID
        input: Updated DeviceUseStatement parameters
        
    Returns:
        Updated DeviceUseStatement resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"DeviceUseStatement/{id}", data)


async def delete_deviceusestatement(id: str) -> dict:
    """
    Delete DeviceUseStatement resource by ID.
    
    Args:
        id: DeviceUseStatement resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"DeviceUseStatement/{id}")


async def search_deviceusestatement(params: SearchDeviceUseStatementInput) -> dict:
    """
    Search for DeviceUseStatement resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of DeviceUseStatement resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("DeviceUseStatement", params=query_params)


# =============================================================================
# DIAGNOSTICREPORT OPERATIONS
# =============================================================================


async def create_diagnosticreport(input: CreateDiagnosticReportInput) -> dict:
    """
    Create a new DiagnosticReport resource.
    
    Args:
        input: DiagnosticReport creation parameters
        
    Returns:
        Created DiagnosticReport resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("DiagnosticReport", data)


async def read_diagnosticreport(id: str) -> dict:
    """
    Read DiagnosticReport resource by ID.
    
    Args:
        id: DiagnosticReport resource ID
        
    Returns:
        DiagnosticReport resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"DiagnosticReport/{id}")


async def update_diagnosticreport(id: str, input: CreateDiagnosticReportInput) -> dict:
    """
    Update existing DiagnosticReport resource.
    
    Args:
        id: DiagnosticReport resource ID
        input: Updated DiagnosticReport parameters
        
    Returns:
        Updated DiagnosticReport resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"DiagnosticReport/{id}", data)


async def delete_diagnosticreport(id: str) -> dict:
    """
    Delete DiagnosticReport resource by ID.
    
    Args:
        id: DiagnosticReport resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"DiagnosticReport/{id}")


async def search_diagnosticreport(params: SearchDiagnosticReportInput) -> dict:
    """
    Search for DiagnosticReport resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of DiagnosticReport resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("DiagnosticReport", params=query_params)


# =============================================================================
# DOCUMENTMANIFEST OPERATIONS
# =============================================================================


async def create_documentmanifest(input: CreateDocumentManifestInput) -> dict:
    """
    Create a new DocumentManifest resource.
    
    Args:
        input: DocumentManifest creation parameters
        
    Returns:
        Created DocumentManifest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("DocumentManifest", data)


async def read_documentmanifest(id: str) -> dict:
    """
    Read DocumentManifest resource by ID.
    
    Args:
        id: DocumentManifest resource ID
        
    Returns:
        DocumentManifest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"DocumentManifest/{id}")


async def update_documentmanifest(id: str, input: CreateDocumentManifestInput) -> dict:
    """
    Update existing DocumentManifest resource.
    
    Args:
        id: DocumentManifest resource ID
        input: Updated DocumentManifest parameters
        
    Returns:
        Updated DocumentManifest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"DocumentManifest/{id}", data)


async def delete_documentmanifest(id: str) -> dict:
    """
    Delete DocumentManifest resource by ID.
    
    Args:
        id: DocumentManifest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"DocumentManifest/{id}")


async def search_documentmanifest(params: SearchDocumentManifestInput) -> dict:
    """
    Search for DocumentManifest resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of DocumentManifest resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("DocumentManifest", params=query_params)


# =============================================================================
# DOCUMENTREFERENCE OPERATIONS
# =============================================================================


async def create_documentreference(input: CreateDocumentReferenceInput) -> dict:
    """
    Create a new DocumentReference resource.
    
    Args:
        input: DocumentReference creation parameters
        
    Returns:
        Created DocumentReference resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("DocumentReference", data)


async def read_documentreference(id: str) -> dict:
    """
    Read DocumentReference resource by ID.
    
    Args:
        id: DocumentReference resource ID
        
    Returns:
        DocumentReference resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"DocumentReference/{id}")


async def update_documentreference(id: str, input: CreateDocumentReferenceInput) -> dict:
    """
    Update existing DocumentReference resource.
    
    Args:
        id: DocumentReference resource ID
        input: Updated DocumentReference parameters
        
    Returns:
        Updated DocumentReference resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"DocumentReference/{id}", data)


async def delete_documentreference(id: str) -> dict:
    """
    Delete DocumentReference resource by ID.
    
    Args:
        id: DocumentReference resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"DocumentReference/{id}")


async def search_documentreference(params: SearchDocumentReferenceInput) -> dict:
    """
    Search for DocumentReference resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of DocumentReference resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("DocumentReference", params=query_params)


# =============================================================================
# ELIGIBILITYREQUEST OPERATIONS
# =============================================================================


async def create_eligibilityrequest(input: CreateEligibilityRequestInput) -> dict:
    """
    Create a new EligibilityRequest resource.
    
    Args:
        input: EligibilityRequest creation parameters
        
    Returns:
        Created EligibilityRequest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("EligibilityRequest", data)


async def read_eligibilityrequest(id: str) -> dict:
    """
    Read EligibilityRequest resource by ID.
    
    Args:
        id: EligibilityRequest resource ID
        
    Returns:
        EligibilityRequest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"EligibilityRequest/{id}")


async def update_eligibilityrequest(id: str, input: CreateEligibilityRequestInput) -> dict:
    """
    Update existing EligibilityRequest resource.
    
    Args:
        id: EligibilityRequest resource ID
        input: Updated EligibilityRequest parameters
        
    Returns:
        Updated EligibilityRequest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"EligibilityRequest/{id}", data)


async def delete_eligibilityrequest(id: str) -> dict:
    """
    Delete EligibilityRequest resource by ID.
    
    Args:
        id: EligibilityRequest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"EligibilityRequest/{id}")


async def search_eligibilityrequest(params: SearchEligibilityRequestInput) -> dict:
    """
    Search for EligibilityRequest resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of EligibilityRequest resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("EligibilityRequest", params=query_params)


# =============================================================================
# ELIGIBILITYRESPONSE OPERATIONS
# =============================================================================


async def create_eligibilityresponse(input: CreateEligibilityResponseInput) -> dict:
    """
    Create a new EligibilityResponse resource.
    
    Args:
        input: EligibilityResponse creation parameters
        
    Returns:
        Created EligibilityResponse resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("EligibilityResponse", data)


async def read_eligibilityresponse(id: str) -> dict:
    """
    Read EligibilityResponse resource by ID.
    
    Args:
        id: EligibilityResponse resource ID
        
    Returns:
        EligibilityResponse resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"EligibilityResponse/{id}")


async def update_eligibilityresponse(id: str, input: CreateEligibilityResponseInput) -> dict:
    """
    Update existing EligibilityResponse resource.
    
    Args:
        id: EligibilityResponse resource ID
        input: Updated EligibilityResponse parameters
        
    Returns:
        Updated EligibilityResponse resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"EligibilityResponse/{id}", data)


async def delete_eligibilityresponse(id: str) -> dict:
    """
    Delete EligibilityResponse resource by ID.
    
    Args:
        id: EligibilityResponse resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"EligibilityResponse/{id}")


async def search_eligibilityresponse(params: SearchEligibilityResponseInput) -> dict:
    """
    Search for EligibilityResponse resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of EligibilityResponse resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("EligibilityResponse", params=query_params)


# =============================================================================
# ENCOUNTER OPERATIONS
# =============================================================================


async def create_encounter(input: CreateEncounterInput) -> dict:
    """
    Create a new Encounter resource.
    
    Args:
        input: Encounter creation parameters
        
    Returns:
        Created Encounter resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Encounter", data)


async def read_encounter(id: str) -> dict:
    """
    Read Encounter resource by ID.
    
    Args:
        id: Encounter resource ID
        
    Returns:
        Encounter resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Encounter/{id}")


async def update_encounter(id: str, input: CreateEncounterInput) -> dict:
    """
    Update existing Encounter resource.
    
    Args:
        id: Encounter resource ID
        input: Updated Encounter parameters
        
    Returns:
        Updated Encounter resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Encounter/{id}", data)


async def delete_encounter(id: str) -> dict:
    """
    Delete Encounter resource by ID.
    
    Args:
        id: Encounter resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Encounter/{id}")


async def search_encounter(params: SearchEncounterInput) -> dict:
    """
    Search for Encounter resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Encounter resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Encounter", params=query_params)


# =============================================================================
# ENDPOINT OPERATIONS
# =============================================================================


async def create_endpoint(input: CreateEndpointInput) -> dict:
    """
    Create a new Endpoint resource.
    
    Args:
        input: Endpoint creation parameters
        
    Returns:
        Created Endpoint resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Endpoint", data)


async def read_endpoint(id: str) -> dict:
    """
    Read Endpoint resource by ID.
    
    Args:
        id: Endpoint resource ID
        
    Returns:
        Endpoint resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Endpoint/{id}")


async def update_endpoint(id: str, input: CreateEndpointInput) -> dict:
    """
    Update existing Endpoint resource.
    
    Args:
        id: Endpoint resource ID
        input: Updated Endpoint parameters
        
    Returns:
        Updated Endpoint resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Endpoint/{id}", data)


async def delete_endpoint(id: str) -> dict:
    """
    Delete Endpoint resource by ID.
    
    Args:
        id: Endpoint resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Endpoint/{id}")


async def search_endpoint(params: SearchEndpointInput) -> dict:
    """
    Search for Endpoint resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Endpoint resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Endpoint", params=query_params)


# =============================================================================
# ENROLLMENTREQUEST OPERATIONS
# =============================================================================


async def create_enrollmentrequest(input: CreateEnrollmentRequestInput) -> dict:
    """
    Create a new EnrollmentRequest resource.
    
    Args:
        input: EnrollmentRequest creation parameters
        
    Returns:
        Created EnrollmentRequest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("EnrollmentRequest", data)


async def read_enrollmentrequest(id: str) -> dict:
    """
    Read EnrollmentRequest resource by ID.
    
    Args:
        id: EnrollmentRequest resource ID
        
    Returns:
        EnrollmentRequest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"EnrollmentRequest/{id}")


async def update_enrollmentrequest(id: str, input: CreateEnrollmentRequestInput) -> dict:
    """
    Update existing EnrollmentRequest resource.
    
    Args:
        id: EnrollmentRequest resource ID
        input: Updated EnrollmentRequest parameters
        
    Returns:
        Updated EnrollmentRequest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"EnrollmentRequest/{id}", data)


async def delete_enrollmentrequest(id: str) -> dict:
    """
    Delete EnrollmentRequest resource by ID.
    
    Args:
        id: EnrollmentRequest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"EnrollmentRequest/{id}")


async def search_enrollmentrequest(params: SearchEnrollmentRequestInput) -> dict:
    """
    Search for EnrollmentRequest resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of EnrollmentRequest resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("EnrollmentRequest", params=query_params)


# =============================================================================
# ENROLLMENTRESPONSE OPERATIONS
# =============================================================================


async def create_enrollmentresponse(input: CreateEnrollmentResponseInput) -> dict:
    """
    Create a new EnrollmentResponse resource.
    
    Args:
        input: EnrollmentResponse creation parameters
        
    Returns:
        Created EnrollmentResponse resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("EnrollmentResponse", data)


async def read_enrollmentresponse(id: str) -> dict:
    """
    Read EnrollmentResponse resource by ID.
    
    Args:
        id: EnrollmentResponse resource ID
        
    Returns:
        EnrollmentResponse resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"EnrollmentResponse/{id}")


async def update_enrollmentresponse(id: str, input: CreateEnrollmentResponseInput) -> dict:
    """
    Update existing EnrollmentResponse resource.
    
    Args:
        id: EnrollmentResponse resource ID
        input: Updated EnrollmentResponse parameters
        
    Returns:
        Updated EnrollmentResponse resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"EnrollmentResponse/{id}", data)


async def delete_enrollmentresponse(id: str) -> dict:
    """
    Delete EnrollmentResponse resource by ID.
    
    Args:
        id: EnrollmentResponse resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"EnrollmentResponse/{id}")


async def search_enrollmentresponse(params: SearchEnrollmentResponseInput) -> dict:
    """
    Search for EnrollmentResponse resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of EnrollmentResponse resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("EnrollmentResponse", params=query_params)


# =============================================================================
# EVENTDEFINITION OPERATIONS
# =============================================================================


async def create_eventdefinition(input: CreateEventDefinitionInput) -> dict:
    """
    Create a new EventDefinition resource.
    
    Args:
        input: EventDefinition creation parameters
        
    Returns:
        Created EventDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("EventDefinition", data)


async def read_eventdefinition(id: str) -> dict:
    """
    Read EventDefinition resource by ID.
    
    Args:
        id: EventDefinition resource ID
        
    Returns:
        EventDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"EventDefinition/{id}")


async def update_eventdefinition(id: str, input: CreateEventDefinitionInput) -> dict:
    """
    Update existing EventDefinition resource.
    
    Args:
        id: EventDefinition resource ID
        input: Updated EventDefinition parameters
        
    Returns:
        Updated EventDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"EventDefinition/{id}", data)


async def delete_eventdefinition(id: str) -> dict:
    """
    Delete EventDefinition resource by ID.
    
    Args:
        id: EventDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"EventDefinition/{id}")


async def search_eventdefinition(params: SearchEventDefinitionInput) -> dict:
    """
    Search for EventDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of EventDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("EventDefinition", params=query_params)


# =============================================================================
# EVIDENCE OPERATIONS
# =============================================================================


async def create_evidence(input: CreateEvidenceInput) -> dict:
    """
    Create a new Evidence resource.
    
    Args:
        input: Evidence creation parameters
        
    Returns:
        Created Evidence resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Evidence", data)


async def read_evidence(id: str) -> dict:
    """
    Read Evidence resource by ID.
    
    Args:
        id: Evidence resource ID
        
    Returns:
        Evidence resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Evidence/{id}")


async def update_evidence(id: str, input: CreateEvidenceInput) -> dict:
    """
    Update existing Evidence resource.
    
    Args:
        id: Evidence resource ID
        input: Updated Evidence parameters
        
    Returns:
        Updated Evidence resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Evidence/{id}", data)


async def delete_evidence(id: str) -> dict:
    """
    Delete Evidence resource by ID.
    
    Args:
        id: Evidence resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Evidence/{id}")


async def search_evidence(params: SearchEvidenceInput) -> dict:
    """
    Search for Evidence resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Evidence resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Evidence", params=query_params)


# =============================================================================
# EVIDENCEREPORT OPERATIONS
# =============================================================================


async def create_evidencereport(input: CreateEvidenceReportInput) -> dict:
    """
    Create a new EvidenceReport resource.
    
    Args:
        input: EvidenceReport creation parameters
        
    Returns:
        Created EvidenceReport resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("EvidenceReport", data)


async def read_evidencereport(id: str) -> dict:
    """
    Read EvidenceReport resource by ID.
    
    Args:
        id: EvidenceReport resource ID
        
    Returns:
        EvidenceReport resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"EvidenceReport/{id}")


async def update_evidencereport(id: str, input: CreateEvidenceReportInput) -> dict:
    """
    Update existing EvidenceReport resource.
    
    Args:
        id: EvidenceReport resource ID
        input: Updated EvidenceReport parameters
        
    Returns:
        Updated EvidenceReport resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"EvidenceReport/{id}", data)


async def delete_evidencereport(id: str) -> dict:
    """
    Delete EvidenceReport resource by ID.
    
    Args:
        id: EvidenceReport resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"EvidenceReport/{id}")


async def search_evidencereport(params: SearchEvidenceReportInput) -> dict:
    """
    Search for EvidenceReport resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of EvidenceReport resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("EvidenceReport", params=query_params)


# =============================================================================
# EVIDENCEVARIABLE OPERATIONS
# =============================================================================


async def create_evidencevariable(input: CreateEvidenceVariableInput) -> dict:
    """
    Create a new EvidenceVariable resource.
    
    Args:
        input: EvidenceVariable creation parameters
        
    Returns:
        Created EvidenceVariable resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("EvidenceVariable", data)


async def read_evidencevariable(id: str) -> dict:
    """
    Read EvidenceVariable resource by ID.
    
    Args:
        id: EvidenceVariable resource ID
        
    Returns:
        EvidenceVariable resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"EvidenceVariable/{id}")


async def update_evidencevariable(id: str, input: CreateEvidenceVariableInput) -> dict:
    """
    Update existing EvidenceVariable resource.
    
    Args:
        id: EvidenceVariable resource ID
        input: Updated EvidenceVariable parameters
        
    Returns:
        Updated EvidenceVariable resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"EvidenceVariable/{id}", data)


async def delete_evidencevariable(id: str) -> dict:
    """
    Delete EvidenceVariable resource by ID.
    
    Args:
        id: EvidenceVariable resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"EvidenceVariable/{id}")


async def search_evidencevariable(params: SearchEvidenceVariableInput) -> dict:
    """
    Search for EvidenceVariable resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of EvidenceVariable resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("EvidenceVariable", params=query_params)


# =============================================================================
# EXAMPLESCENARIO OPERATIONS
# =============================================================================


async def create_examplescenario(input: CreateExampleScenarioInput) -> dict:
    """
    Create a new ExampleScenario resource.
    
    Args:
        input: ExampleScenario creation parameters
        
    Returns:
        Created ExampleScenario resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ExampleScenario", data)


async def read_examplescenario(id: str) -> dict:
    """
    Read ExampleScenario resource by ID.
    
    Args:
        id: ExampleScenario resource ID
        
    Returns:
        ExampleScenario resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ExampleScenario/{id}")


async def update_examplescenario(id: str, input: CreateExampleScenarioInput) -> dict:
    """
    Update existing ExampleScenario resource.
    
    Args:
        id: ExampleScenario resource ID
        input: Updated ExampleScenario parameters
        
    Returns:
        Updated ExampleScenario resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ExampleScenario/{id}", data)


async def delete_examplescenario(id: str) -> dict:
    """
    Delete ExampleScenario resource by ID.
    
    Args:
        id: ExampleScenario resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ExampleScenario/{id}")


async def search_examplescenario(params: SearchExampleScenarioInput) -> dict:
    """
    Search for ExampleScenario resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ExampleScenario resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ExampleScenario", params=query_params)


# =============================================================================
# EXPLANATIONOFBENEFIT OPERATIONS
# =============================================================================


async def create_explanationofbenefit(input: CreateExplanationOfBenefitInput) -> dict:
    """
    Create a new ExplanationOfBenefit resource.
    
    Args:
        input: ExplanationOfBenefit creation parameters
        
    Returns:
        Created ExplanationOfBenefit resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ExplanationOfBenefit", data)


async def read_explanationofbenefit(id: str) -> dict:
    """
    Read ExplanationOfBenefit resource by ID.
    
    Args:
        id: ExplanationOfBenefit resource ID
        
    Returns:
        ExplanationOfBenefit resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ExplanationOfBenefit/{id}")


async def update_explanationofbenefit(id: str, input: CreateExplanationOfBenefitInput) -> dict:
    """
    Update existing ExplanationOfBenefit resource.
    
    Args:
        id: ExplanationOfBenefit resource ID
        input: Updated ExplanationOfBenefit parameters
        
    Returns:
        Updated ExplanationOfBenefit resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ExplanationOfBenefit/{id}", data)


async def delete_explanationofbenefit(id: str) -> dict:
    """
    Delete ExplanationOfBenefit resource by ID.
    
    Args:
        id: ExplanationOfBenefit resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ExplanationOfBenefit/{id}")


async def search_explanationofbenefit(params: SearchExplanationOfBenefitInput) -> dict:
    """
    Search for ExplanationOfBenefit resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ExplanationOfBenefit resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ExplanationOfBenefit", params=query_params)


# =============================================================================
# FAMILYMEMBERHISTORY OPERATIONS
# =============================================================================


async def create_familymemberhistory(input: CreateFamilyMemberHistoryInput) -> dict:
    """
    Create a new FamilyMemberHistory resource.
    
    Args:
        input: FamilyMemberHistory creation parameters
        
    Returns:
        Created FamilyMemberHistory resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("FamilyMemberHistory", data)


async def read_familymemberhistory(id: str) -> dict:
    """
    Read FamilyMemberHistory resource by ID.
    
    Args:
        id: FamilyMemberHistory resource ID
        
    Returns:
        FamilyMemberHistory resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"FamilyMemberHistory/{id}")


async def update_familymemberhistory(id: str, input: CreateFamilyMemberHistoryInput) -> dict:
    """
    Update existing FamilyMemberHistory resource.
    
    Args:
        id: FamilyMemberHistory resource ID
        input: Updated FamilyMemberHistory parameters
        
    Returns:
        Updated FamilyMemberHistory resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"FamilyMemberHistory/{id}", data)


async def delete_familymemberhistory(id: str) -> dict:
    """
    Delete FamilyMemberHistory resource by ID.
    
    Args:
        id: FamilyMemberHistory resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"FamilyMemberHistory/{id}")


async def search_familymemberhistory(params: SearchFamilyMemberHistoryInput) -> dict:
    """
    Search for FamilyMemberHistory resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of FamilyMemberHistory resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("FamilyMemberHistory", params=query_params)


# =============================================================================
# GOAL OPERATIONS
# =============================================================================


async def create_goal(input: CreateGoalInput) -> dict:
    """
    Create a new Goal resource.
    
    Args:
        input: Goal creation parameters
        
    Returns:
        Created Goal resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Goal", data)


async def read_goal(id: str) -> dict:
    """
    Read Goal resource by ID.
    
    Args:
        id: Goal resource ID
        
    Returns:
        Goal resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Goal/{id}")


async def update_goal(id: str, input: CreateGoalInput) -> dict:
    """
    Update existing Goal resource.
    
    Args:
        id: Goal resource ID
        input: Updated Goal parameters
        
    Returns:
        Updated Goal resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Goal/{id}", data)


async def delete_goal(id: str) -> dict:
    """
    Delete Goal resource by ID.
    
    Args:
        id: Goal resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Goal/{id}")


async def search_goal(params: SearchGoalInput) -> dict:
    """
    Search for Goal resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Goal resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Goal", params=query_params)


# =============================================================================
# GRAPHDEFINITION OPERATIONS
# =============================================================================


async def create_graphdefinition(input: CreateGraphDefinitionInput) -> dict:
    """
    Create a new GraphDefinition resource.
    
    Args:
        input: GraphDefinition creation parameters
        
    Returns:
        Created GraphDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("GraphDefinition", data)


async def read_graphdefinition(id: str) -> dict:
    """
    Read GraphDefinition resource by ID.
    
    Args:
        id: GraphDefinition resource ID
        
    Returns:
        GraphDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"GraphDefinition/{id}")


async def update_graphdefinition(id: str, input: CreateGraphDefinitionInput) -> dict:
    """
    Update existing GraphDefinition resource.
    
    Args:
        id: GraphDefinition resource ID
        input: Updated GraphDefinition parameters
        
    Returns:
        Updated GraphDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"GraphDefinition/{id}", data)


async def delete_graphdefinition(id: str) -> dict:
    """
    Delete GraphDefinition resource by ID.
    
    Args:
        id: GraphDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"GraphDefinition/{id}")


async def search_graphdefinition(params: SearchGraphDefinitionInput) -> dict:
    """
    Search for GraphDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of GraphDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("GraphDefinition", params=query_params)


# =============================================================================
# GROUP OPERATIONS
# =============================================================================


async def create_group(input: CreateGroupInput) -> dict:
    """
    Create a new Group resource.
    
    Args:
        input: Group creation parameters
        
    Returns:
        Created Group resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Group", data)


async def read_group(id: str) -> dict:
    """
    Read Group resource by ID.
    
    Args:
        id: Group resource ID
        
    Returns:
        Group resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Group/{id}")


async def update_group(id: str, input: CreateGroupInput) -> dict:
    """
    Update existing Group resource.
    
    Args:
        id: Group resource ID
        input: Updated Group parameters
        
    Returns:
        Updated Group resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Group/{id}", data)


async def delete_group(id: str) -> dict:
    """
    Delete Group resource by ID.
    
    Args:
        id: Group resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Group/{id}")


async def search_group(params: SearchGroupInput) -> dict:
    """
    Search for Group resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Group resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Group", params=query_params)


# =============================================================================
# GUIDANCERESPONSE OPERATIONS
# =============================================================================


async def create_guidanceresponse(input: CreateGuidanceResponseInput) -> dict:
    """
    Create a new GuidanceResponse resource.
    
    Args:
        input: GuidanceResponse creation parameters
        
    Returns:
        Created GuidanceResponse resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("GuidanceResponse", data)


async def read_guidanceresponse(id: str) -> dict:
    """
    Read GuidanceResponse resource by ID.
    
    Args:
        id: GuidanceResponse resource ID
        
    Returns:
        GuidanceResponse resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"GuidanceResponse/{id}")


async def update_guidanceresponse(id: str, input: CreateGuidanceResponseInput) -> dict:
    """
    Update existing GuidanceResponse resource.
    
    Args:
        id: GuidanceResponse resource ID
        input: Updated GuidanceResponse parameters
        
    Returns:
        Updated GuidanceResponse resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"GuidanceResponse/{id}", data)


async def delete_guidanceresponse(id: str) -> dict:
    """
    Delete GuidanceResponse resource by ID.
    
    Args:
        id: GuidanceResponse resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"GuidanceResponse/{id}")


async def search_guidanceresponse(params: SearchGuidanceResponseInput) -> dict:
    """
    Search for GuidanceResponse resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of GuidanceResponse resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("GuidanceResponse", params=query_params)


# =============================================================================
# HEALTHCARESERVICE OPERATIONS
# =============================================================================


async def create_healthcareservice(input: CreateHealthcareServiceInput) -> dict:
    """
    Create a new HealthcareService resource.
    
    Args:
        input: HealthcareService creation parameters
        
    Returns:
        Created HealthcareService resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("HealthcareService", data)


async def read_healthcareservice(id: str) -> dict:
    """
    Read HealthcareService resource by ID.
    
    Args:
        id: HealthcareService resource ID
        
    Returns:
        HealthcareService resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"HealthcareService/{id}")


async def update_healthcareservice(id: str, input: CreateHealthcareServiceInput) -> dict:
    """
    Update existing HealthcareService resource.
    
    Args:
        id: HealthcareService resource ID
        input: Updated HealthcareService parameters
        
    Returns:
        Updated HealthcareService resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"HealthcareService/{id}", data)


async def delete_healthcareservice(id: str) -> dict:
    """
    Delete HealthcareService resource by ID.
    
    Args:
        id: HealthcareService resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"HealthcareService/{id}")


async def search_healthcareservice(params: SearchHealthcareServiceInput) -> dict:
    """
    Search for HealthcareService resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of HealthcareService resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("HealthcareService", params=query_params)


# =============================================================================
# IMAGINGSTUDY OPERATIONS
# =============================================================================


async def create_imagingstudy(input: CreateImagingStudyInput) -> dict:
    """
    Create a new ImagingStudy resource.
    
    Args:
        input: ImagingStudy creation parameters
        
    Returns:
        Created ImagingStudy resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ImagingStudy", data)


async def read_imagingstudy(id: str) -> dict:
    """
    Read ImagingStudy resource by ID.
    
    Args:
        id: ImagingStudy resource ID
        
    Returns:
        ImagingStudy resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ImagingStudy/{id}")


async def update_imagingstudy(id: str, input: CreateImagingStudyInput) -> dict:
    """
    Update existing ImagingStudy resource.
    
    Args:
        id: ImagingStudy resource ID
        input: Updated ImagingStudy parameters
        
    Returns:
        Updated ImagingStudy resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ImagingStudy/{id}", data)


async def delete_imagingstudy(id: str) -> dict:
    """
    Delete ImagingStudy resource by ID.
    
    Args:
        id: ImagingStudy resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ImagingStudy/{id}")


async def search_imagingstudy(params: SearchImagingStudyInput) -> dict:
    """
    Search for ImagingStudy resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ImagingStudy resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ImagingStudy", params=query_params)


# =============================================================================
# IMMUNIZATION OPERATIONS
# =============================================================================


async def create_immunization(input: CreateImmunizationInput) -> dict:
    """
    Create a new Immunization resource.
    
    Args:
        input: Immunization creation parameters
        
    Returns:
        Created Immunization resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Immunization", data)


async def read_immunization(id: str) -> dict:
    """
    Read Immunization resource by ID.
    
    Args:
        id: Immunization resource ID
        
    Returns:
        Immunization resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Immunization/{id}")


async def update_immunization(id: str, input: CreateImmunizationInput) -> dict:
    """
    Update existing Immunization resource.
    
    Args:
        id: Immunization resource ID
        input: Updated Immunization parameters
        
    Returns:
        Updated Immunization resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Immunization/{id}", data)


async def delete_immunization(id: str) -> dict:
    """
    Delete Immunization resource by ID.
    
    Args:
        id: Immunization resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Immunization/{id}")


async def search_immunization(params: SearchImmunizationInput) -> dict:
    """
    Search for Immunization resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Immunization resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Immunization", params=query_params)


# =============================================================================
# IMMUNIZATIONEVALUATION OPERATIONS
# =============================================================================


async def create_immunizationevaluation(input: CreateImmunizationEvaluationInput) -> dict:
    """
    Create a new ImmunizationEvaluation resource.
    
    Args:
        input: ImmunizationEvaluation creation parameters
        
    Returns:
        Created ImmunizationEvaluation resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ImmunizationEvaluation", data)


async def read_immunizationevaluation(id: str) -> dict:
    """
    Read ImmunizationEvaluation resource by ID.
    
    Args:
        id: ImmunizationEvaluation resource ID
        
    Returns:
        ImmunizationEvaluation resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ImmunizationEvaluation/{id}")


async def update_immunizationevaluation(id: str, input: CreateImmunizationEvaluationInput) -> dict:
    """
    Update existing ImmunizationEvaluation resource.
    
    Args:
        id: ImmunizationEvaluation resource ID
        input: Updated ImmunizationEvaluation parameters
        
    Returns:
        Updated ImmunizationEvaluation resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ImmunizationEvaluation/{id}", data)


async def delete_immunizationevaluation(id: str) -> dict:
    """
    Delete ImmunizationEvaluation resource by ID.
    
    Args:
        id: ImmunizationEvaluation resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ImmunizationEvaluation/{id}")


async def search_immunizationevaluation(params: SearchImmunizationEvaluationInput) -> dict:
    """
    Search for ImmunizationEvaluation resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ImmunizationEvaluation resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ImmunizationEvaluation", params=query_params)


# =============================================================================
# IMMUNIZATIONRECOMMENDATION OPERATIONS
# =============================================================================


async def create_immunizationrecommendation(input: CreateImmunizationRecommendationInput) -> dict:
    """
    Create a new ImmunizationRecommendation resource.
    
    Args:
        input: ImmunizationRecommendation creation parameters
        
    Returns:
        Created ImmunizationRecommendation resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ImmunizationRecommendation", data)


async def read_immunizationrecommendation(id: str) -> dict:
    """
    Read ImmunizationRecommendation resource by ID.
    
    Args:
        id: ImmunizationRecommendation resource ID
        
    Returns:
        ImmunizationRecommendation resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ImmunizationRecommendation/{id}")


async def update_immunizationrecommendation(id: str, input: CreateImmunizationRecommendationInput) -> dict:
    """
    Update existing ImmunizationRecommendation resource.
    
    Args:
        id: ImmunizationRecommendation resource ID
        input: Updated ImmunizationRecommendation parameters
        
    Returns:
        Updated ImmunizationRecommendation resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ImmunizationRecommendation/{id}", data)


async def delete_immunizationrecommendation(id: str) -> dict:
    """
    Delete ImmunizationRecommendation resource by ID.
    
    Args:
        id: ImmunizationRecommendation resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ImmunizationRecommendation/{id}")


async def search_immunizationrecommendation(params: SearchImmunizationRecommendationInput) -> dict:
    """
    Search for ImmunizationRecommendation resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ImmunizationRecommendation resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ImmunizationRecommendation", params=query_params)


# =============================================================================
# IMPLEMENTATIONGUIDE OPERATIONS
# =============================================================================


async def create_implementationguide(input: CreateImplementationGuideInput) -> dict:
    """
    Create a new ImplementationGuide resource.
    
    Args:
        input: ImplementationGuide creation parameters
        
    Returns:
        Created ImplementationGuide resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ImplementationGuide", data)


async def read_implementationguide(id: str) -> dict:
    """
    Read ImplementationGuide resource by ID.
    
    Args:
        id: ImplementationGuide resource ID
        
    Returns:
        ImplementationGuide resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ImplementationGuide/{id}")


async def update_implementationguide(id: str, input: CreateImplementationGuideInput) -> dict:
    """
    Update existing ImplementationGuide resource.
    
    Args:
        id: ImplementationGuide resource ID
        input: Updated ImplementationGuide parameters
        
    Returns:
        Updated ImplementationGuide resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ImplementationGuide/{id}", data)


async def delete_implementationguide(id: str) -> dict:
    """
    Delete ImplementationGuide resource by ID.
    
    Args:
        id: ImplementationGuide resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ImplementationGuide/{id}")


async def search_implementationguide(params: SearchImplementationGuideInput) -> dict:
    """
    Search for ImplementationGuide resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ImplementationGuide resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ImplementationGuide", params=query_params)


# =============================================================================
# INGREDIENT OPERATIONS
# =============================================================================


async def create_ingredient(input: CreateIngredientInput) -> dict:
    """
    Create a new Ingredient resource.
    
    Args:
        input: Ingredient creation parameters
        
    Returns:
        Created Ingredient resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Ingredient", data)


async def read_ingredient(id: str) -> dict:
    """
    Read Ingredient resource by ID.
    
    Args:
        id: Ingredient resource ID
        
    Returns:
        Ingredient resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Ingredient/{id}")


async def update_ingredient(id: str, input: CreateIngredientInput) -> dict:
    """
    Update existing Ingredient resource.
    
    Args:
        id: Ingredient resource ID
        input: Updated Ingredient parameters
        
    Returns:
        Updated Ingredient resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Ingredient/{id}", data)


async def delete_ingredient(id: str) -> dict:
    """
    Delete Ingredient resource by ID.
    
    Args:
        id: Ingredient resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Ingredient/{id}")


async def search_ingredient(params: SearchIngredientInput) -> dict:
    """
    Search for Ingredient resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Ingredient resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Ingredient", params=query_params)


# =============================================================================
# INSURANCEPLAN OPERATIONS
# =============================================================================


async def create_insuranceplan(input: CreateInsurancePlanInput) -> dict:
    """
    Create a new InsurancePlan resource.
    
    Args:
        input: InsurancePlan creation parameters
        
    Returns:
        Created InsurancePlan resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("InsurancePlan", data)


async def read_insuranceplan(id: str) -> dict:
    """
    Read InsurancePlan resource by ID.
    
    Args:
        id: InsurancePlan resource ID
        
    Returns:
        InsurancePlan resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"InsurancePlan/{id}")


async def update_insuranceplan(id: str, input: CreateInsurancePlanInput) -> dict:
    """
    Update existing InsurancePlan resource.
    
    Args:
        id: InsurancePlan resource ID
        input: Updated InsurancePlan parameters
        
    Returns:
        Updated InsurancePlan resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"InsurancePlan/{id}", data)


async def delete_insuranceplan(id: str) -> dict:
    """
    Delete InsurancePlan resource by ID.
    
    Args:
        id: InsurancePlan resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"InsurancePlan/{id}")


async def search_insuranceplan(params: SearchInsurancePlanInput) -> dict:
    """
    Search for InsurancePlan resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of InsurancePlan resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("InsurancePlan", params=query_params)


# =============================================================================
# INVOICE OPERATIONS
# =============================================================================


async def create_invoice(input: CreateInvoiceInput) -> dict:
    """
    Create a new Invoice resource.
    
    Args:
        input: Invoice creation parameters
        
    Returns:
        Created Invoice resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Invoice", data)


async def read_invoice(id: str) -> dict:
    """
    Read Invoice resource by ID.
    
    Args:
        id: Invoice resource ID
        
    Returns:
        Invoice resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Invoice/{id}")


async def update_invoice(id: str, input: CreateInvoiceInput) -> dict:
    """
    Update existing Invoice resource.
    
    Args:
        id: Invoice resource ID
        input: Updated Invoice parameters
        
    Returns:
        Updated Invoice resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Invoice/{id}", data)


async def delete_invoice(id: str) -> dict:
    """
    Delete Invoice resource by ID.
    
    Args:
        id: Invoice resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Invoice/{id}")


async def search_invoice(params: SearchInvoiceInput) -> dict:
    """
    Search for Invoice resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Invoice resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Invoice", params=query_params)


# =============================================================================
# LIBRARY OPERATIONS
# =============================================================================


async def create_library(input: CreateLibraryInput) -> dict:
    """
    Create a new Library resource.
    
    Args:
        input: Library creation parameters
        
    Returns:
        Created Library resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Library", data)


async def read_library(id: str) -> dict:
    """
    Read Library resource by ID.
    
    Args:
        id: Library resource ID
        
    Returns:
        Library resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Library/{id}")


async def update_library(id: str, input: CreateLibraryInput) -> dict:
    """
    Update existing Library resource.
    
    Args:
        id: Library resource ID
        input: Updated Library parameters
        
    Returns:
        Updated Library resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Library/{id}", data)


async def delete_library(id: str) -> dict:
    """
    Delete Library resource by ID.
    
    Args:
        id: Library resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Library/{id}")


async def search_library(params: SearchLibraryInput) -> dict:
    """
    Search for Library resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Library resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Library", params=query_params)


# =============================================================================
# LINKAGE OPERATIONS
# =============================================================================


async def create_linkage(input: CreateLinkageInput) -> dict:
    """
    Create a new Linkage resource.
    
    Args:
        input: Linkage creation parameters
        
    Returns:
        Created Linkage resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Linkage", data)


async def read_linkage(id: str) -> dict:
    """
    Read Linkage resource by ID.
    
    Args:
        id: Linkage resource ID
        
    Returns:
        Linkage resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Linkage/{id}")


async def update_linkage(id: str, input: CreateLinkageInput) -> dict:
    """
    Update existing Linkage resource.
    
    Args:
        id: Linkage resource ID
        input: Updated Linkage parameters
        
    Returns:
        Updated Linkage resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Linkage/{id}", data)


async def delete_linkage(id: str) -> dict:
    """
    Delete Linkage resource by ID.
    
    Args:
        id: Linkage resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Linkage/{id}")


async def search_linkage(params: SearchLinkageInput) -> dict:
    """
    Search for Linkage resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Linkage resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Linkage", params=query_params)


# =============================================================================
# LOCATION OPERATIONS
# =============================================================================


async def create_location(input: CreateLocationInput) -> dict:
    """
    Create a new Location resource.
    
    Args:
        input: Location creation parameters
        
    Returns:
        Created Location resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Location", data)


async def read_location(id: str) -> dict:
    """
    Read Location resource by ID.
    
    Args:
        id: Location resource ID
        
    Returns:
        Location resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Location/{id}")


async def update_location(id: str, input: CreateLocationInput) -> dict:
    """
    Update existing Location resource.
    
    Args:
        id: Location resource ID
        input: Updated Location parameters
        
    Returns:
        Updated Location resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Location/{id}", data)


async def delete_location(id: str) -> dict:
    """
    Delete Location resource by ID.
    
    Args:
        id: Location resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Location/{id}")


async def search_location(params: SearchLocationInput) -> dict:
    """
    Search for Location resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Location resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Location", params=query_params)


# =============================================================================
# MANUFACTUREDITEMDEFINITION OPERATIONS
# =============================================================================


async def create_manufactureditemdefinition(input: CreateManufacturedItemDefinitionInput) -> dict:
    """
    Create a new ManufacturedItemDefinition resource.
    
    Args:
        input: ManufacturedItemDefinition creation parameters
        
    Returns:
        Created ManufacturedItemDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ManufacturedItemDefinition", data)


async def read_manufactureditemdefinition(id: str) -> dict:
    """
    Read ManufacturedItemDefinition resource by ID.
    
    Args:
        id: ManufacturedItemDefinition resource ID
        
    Returns:
        ManufacturedItemDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ManufacturedItemDefinition/{id}")


async def update_manufactureditemdefinition(id: str, input: CreateManufacturedItemDefinitionInput) -> dict:
    """
    Update existing ManufacturedItemDefinition resource.
    
    Args:
        id: ManufacturedItemDefinition resource ID
        input: Updated ManufacturedItemDefinition parameters
        
    Returns:
        Updated ManufacturedItemDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ManufacturedItemDefinition/{id}", data)


async def delete_manufactureditemdefinition(id: str) -> dict:
    """
    Delete ManufacturedItemDefinition resource by ID.
    
    Args:
        id: ManufacturedItemDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ManufacturedItemDefinition/{id}")


async def search_manufactureditemdefinition(params: SearchManufacturedItemDefinitionInput) -> dict:
    """
    Search for ManufacturedItemDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ManufacturedItemDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ManufacturedItemDefinition", params=query_params)


# =============================================================================
# MEASURE OPERATIONS
# =============================================================================


async def create_measure(input: CreateMeasureInput) -> dict:
    """
    Create a new Measure resource.
    
    Args:
        input: Measure creation parameters
        
    Returns:
        Created Measure resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Measure", data)


async def read_measure(id: str) -> dict:
    """
    Read Measure resource by ID.
    
    Args:
        id: Measure resource ID
        
    Returns:
        Measure resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Measure/{id}")


async def update_measure(id: str, input: CreateMeasureInput) -> dict:
    """
    Update existing Measure resource.
    
    Args:
        id: Measure resource ID
        input: Updated Measure parameters
        
    Returns:
        Updated Measure resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Measure/{id}", data)


async def delete_measure(id: str) -> dict:
    """
    Delete Measure resource by ID.
    
    Args:
        id: Measure resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Measure/{id}")


async def search_measure(params: SearchMeasureInput) -> dict:
    """
    Search for Measure resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Measure resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Measure", params=query_params)


# =============================================================================
# MEASUREREPORT OPERATIONS
# =============================================================================


async def create_measurereport(input: CreateMeasureReportInput) -> dict:
    """
    Create a new MeasureReport resource.
    
    Args:
        input: MeasureReport creation parameters
        
    Returns:
        Created MeasureReport resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MeasureReport", data)


async def read_measurereport(id: str) -> dict:
    """
    Read MeasureReport resource by ID.
    
    Args:
        id: MeasureReport resource ID
        
    Returns:
        MeasureReport resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MeasureReport/{id}")


async def update_measurereport(id: str, input: CreateMeasureReportInput) -> dict:
    """
    Update existing MeasureReport resource.
    
    Args:
        id: MeasureReport resource ID
        input: Updated MeasureReport parameters
        
    Returns:
        Updated MeasureReport resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MeasureReport/{id}", data)


async def delete_measurereport(id: str) -> dict:
    """
    Delete MeasureReport resource by ID.
    
    Args:
        id: MeasureReport resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MeasureReport/{id}")


async def search_measurereport(params: SearchMeasureReportInput) -> dict:
    """
    Search for MeasureReport resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MeasureReport resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MeasureReport", params=query_params)


# =============================================================================
# MEDIA OPERATIONS
# =============================================================================


async def create_media(input: CreateMediaInput) -> dict:
    """
    Create a new Media resource.
    
    Args:
        input: Media creation parameters
        
    Returns:
        Created Media resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Media", data)


async def read_media(id: str) -> dict:
    """
    Read Media resource by ID.
    
    Args:
        id: Media resource ID
        
    Returns:
        Media resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Media/{id}")


async def update_media(id: str, input: CreateMediaInput) -> dict:
    """
    Update existing Media resource.
    
    Args:
        id: Media resource ID
        input: Updated Media parameters
        
    Returns:
        Updated Media resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Media/{id}", data)


async def delete_media(id: str) -> dict:
    """
    Delete Media resource by ID.
    
    Args:
        id: Media resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Media/{id}")


async def search_media(params: SearchMediaInput) -> dict:
    """
    Search for Media resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Media resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Media", params=query_params)


# =============================================================================
# MEDICATION OPERATIONS
# =============================================================================


async def read_medication(id: str) -> dict:
    """
    Read Medication resource by ID.
    
    Args:
        id: Medication resource ID
        
    Returns:
        Medication resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Medication/{id}")


async def delete_medication(id: str) -> dict:
    """
    Delete Medication resource by ID.
    
    Args:
        id: Medication resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Medication/{id}")


# =============================================================================
# MEDICATIONADMINISTRATION OPERATIONS
# =============================================================================


async def create_medicationadministration(input: CreateMedicationAdministrationInput) -> dict:
    """
    Create a new MedicationAdministration resource.
    
    Args:
        input: MedicationAdministration creation parameters
        
    Returns:
        Created MedicationAdministration resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MedicationAdministration", data)


async def read_medicationadministration(id: str) -> dict:
    """
    Read MedicationAdministration resource by ID.
    
    Args:
        id: MedicationAdministration resource ID
        
    Returns:
        MedicationAdministration resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MedicationAdministration/{id}")


async def update_medicationadministration(id: str, input: CreateMedicationAdministrationInput) -> dict:
    """
    Update existing MedicationAdministration resource.
    
    Args:
        id: MedicationAdministration resource ID
        input: Updated MedicationAdministration parameters
        
    Returns:
        Updated MedicationAdministration resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MedicationAdministration/{id}", data)


async def delete_medicationadministration(id: str) -> dict:
    """
    Delete MedicationAdministration resource by ID.
    
    Args:
        id: MedicationAdministration resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MedicationAdministration/{id}")


async def search_medicationadministration(params: SearchMedicationAdministrationInput) -> dict:
    """
    Search for MedicationAdministration resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MedicationAdministration resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MedicationAdministration", params=query_params)


# =============================================================================
# MEDICATIONDISPENSE OPERATIONS
# =============================================================================


async def create_medicationdispense(input: CreateMedicationDispenseInput) -> dict:
    """
    Create a new MedicationDispense resource.
    
    Args:
        input: MedicationDispense creation parameters
        
    Returns:
        Created MedicationDispense resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MedicationDispense", data)


async def read_medicationdispense(id: str) -> dict:
    """
    Read MedicationDispense resource by ID.
    
    Args:
        id: MedicationDispense resource ID
        
    Returns:
        MedicationDispense resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MedicationDispense/{id}")


async def update_medicationdispense(id: str, input: CreateMedicationDispenseInput) -> dict:
    """
    Update existing MedicationDispense resource.
    
    Args:
        id: MedicationDispense resource ID
        input: Updated MedicationDispense parameters
        
    Returns:
        Updated MedicationDispense resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MedicationDispense/{id}", data)


async def delete_medicationdispense(id: str) -> dict:
    """
    Delete MedicationDispense resource by ID.
    
    Args:
        id: MedicationDispense resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MedicationDispense/{id}")


async def search_medicationdispense(params: SearchMedicationDispenseInput) -> dict:
    """
    Search for MedicationDispense resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MedicationDispense resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MedicationDispense", params=query_params)


# =============================================================================
# MEDICATIONKNOWLEDGE OPERATIONS
# =============================================================================


async def create_medicationknowledge(input: CreateMedicationKnowledgeInput) -> dict:
    """
    Create a new MedicationKnowledge resource.
    
    Args:
        input: MedicationKnowledge creation parameters
        
    Returns:
        Created MedicationKnowledge resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MedicationKnowledge", data)


async def read_medicationknowledge(id: str) -> dict:
    """
    Read MedicationKnowledge resource by ID.
    
    Args:
        id: MedicationKnowledge resource ID
        
    Returns:
        MedicationKnowledge resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MedicationKnowledge/{id}")


async def update_medicationknowledge(id: str, input: CreateMedicationKnowledgeInput) -> dict:
    """
    Update existing MedicationKnowledge resource.
    
    Args:
        id: MedicationKnowledge resource ID
        input: Updated MedicationKnowledge parameters
        
    Returns:
        Updated MedicationKnowledge resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MedicationKnowledge/{id}", data)


async def delete_medicationknowledge(id: str) -> dict:
    """
    Delete MedicationKnowledge resource by ID.
    
    Args:
        id: MedicationKnowledge resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MedicationKnowledge/{id}")


async def search_medicationknowledge(params: SearchMedicationKnowledgeInput) -> dict:
    """
    Search for MedicationKnowledge resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MedicationKnowledge resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MedicationKnowledge", params=query_params)


# =============================================================================
# MEDICATIONREQUEST OPERATIONS
# =============================================================================


async def create_medicationrequest(input: CreateMedicationRequestInput) -> dict:
    """
    Create a new MedicationRequest resource.
    
    Args:
        input: MedicationRequest creation parameters
        
    Returns:
        Created MedicationRequest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MedicationRequest", data)


async def read_medicationrequest(id: str) -> dict:
    """
    Read MedicationRequest resource by ID.
    
    Args:
        id: MedicationRequest resource ID
        
    Returns:
        MedicationRequest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MedicationRequest/{id}")


async def update_medicationrequest(id: str, input: CreateMedicationRequestInput) -> dict:
    """
    Update existing MedicationRequest resource.
    
    Args:
        id: MedicationRequest resource ID
        input: Updated MedicationRequest parameters
        
    Returns:
        Updated MedicationRequest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MedicationRequest/{id}", data)


async def delete_medicationrequest(id: str) -> dict:
    """
    Delete MedicationRequest resource by ID.
    
    Args:
        id: MedicationRequest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MedicationRequest/{id}")


async def search_medicationrequest(params: SearchMedicationRequestInput) -> dict:
    """
    Search for MedicationRequest resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MedicationRequest resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MedicationRequest", params=query_params)


# =============================================================================
# MEDICATIONSTATEMENT OPERATIONS
# =============================================================================


async def create_medicationstatement(input: CreateMedicationStatementInput) -> dict:
    """
    Create a new MedicationStatement resource.
    
    Args:
        input: MedicationStatement creation parameters
        
    Returns:
        Created MedicationStatement resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MedicationStatement", data)


async def read_medicationstatement(id: str) -> dict:
    """
    Read MedicationStatement resource by ID.
    
    Args:
        id: MedicationStatement resource ID
        
    Returns:
        MedicationStatement resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MedicationStatement/{id}")


async def update_medicationstatement(id: str, input: CreateMedicationStatementInput) -> dict:
    """
    Update existing MedicationStatement resource.
    
    Args:
        id: MedicationStatement resource ID
        input: Updated MedicationStatement parameters
        
    Returns:
        Updated MedicationStatement resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MedicationStatement/{id}", data)


async def delete_medicationstatement(id: str) -> dict:
    """
    Delete MedicationStatement resource by ID.
    
    Args:
        id: MedicationStatement resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MedicationStatement/{id}")


async def search_medicationstatement(params: SearchMedicationStatementInput) -> dict:
    """
    Search for MedicationStatement resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MedicationStatement resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MedicationStatement", params=query_params)


# =============================================================================
# MEDICINALPRODUCTDEFINITION OPERATIONS
# =============================================================================


async def create_medicinalproductdefinition(input: CreateMedicinalProductDefinitionInput) -> dict:
    """
    Create a new MedicinalProductDefinition resource.
    
    Args:
        input: MedicinalProductDefinition creation parameters
        
    Returns:
        Created MedicinalProductDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MedicinalProductDefinition", data)


async def read_medicinalproductdefinition(id: str) -> dict:
    """
    Read MedicinalProductDefinition resource by ID.
    
    Args:
        id: MedicinalProductDefinition resource ID
        
    Returns:
        MedicinalProductDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MedicinalProductDefinition/{id}")


async def update_medicinalproductdefinition(id: str, input: CreateMedicinalProductDefinitionInput) -> dict:
    """
    Update existing MedicinalProductDefinition resource.
    
    Args:
        id: MedicinalProductDefinition resource ID
        input: Updated MedicinalProductDefinition parameters
        
    Returns:
        Updated MedicinalProductDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MedicinalProductDefinition/{id}", data)


async def delete_medicinalproductdefinition(id: str) -> dict:
    """
    Delete MedicinalProductDefinition resource by ID.
    
    Args:
        id: MedicinalProductDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MedicinalProductDefinition/{id}")


async def search_medicinalproductdefinition(params: SearchMedicinalProductDefinitionInput) -> dict:
    """
    Search for MedicinalProductDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MedicinalProductDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MedicinalProductDefinition", params=query_params)


# =============================================================================
# MESSAGEDEFINITION OPERATIONS
# =============================================================================


async def create_messagedefinition(input: CreateMessageDefinitionInput) -> dict:
    """
    Create a new MessageDefinition resource.
    
    Args:
        input: MessageDefinition creation parameters
        
    Returns:
        Created MessageDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MessageDefinition", data)


async def read_messagedefinition(id: str) -> dict:
    """
    Read MessageDefinition resource by ID.
    
    Args:
        id: MessageDefinition resource ID
        
    Returns:
        MessageDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MessageDefinition/{id}")


async def update_messagedefinition(id: str, input: CreateMessageDefinitionInput) -> dict:
    """
    Update existing MessageDefinition resource.
    
    Args:
        id: MessageDefinition resource ID
        input: Updated MessageDefinition parameters
        
    Returns:
        Updated MessageDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MessageDefinition/{id}", data)


async def delete_messagedefinition(id: str) -> dict:
    """
    Delete MessageDefinition resource by ID.
    
    Args:
        id: MessageDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MessageDefinition/{id}")


async def search_messagedefinition(params: SearchMessageDefinitionInput) -> dict:
    """
    Search for MessageDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MessageDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MessageDefinition", params=query_params)


# =============================================================================
# MESSAGEHEADER OPERATIONS
# =============================================================================


async def create_messageheader(input: CreateMessageHeaderInput) -> dict:
    """
    Create a new MessageHeader resource.
    
    Args:
        input: MessageHeader creation parameters
        
    Returns:
        Created MessageHeader resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MessageHeader", data)


async def read_messageheader(id: str) -> dict:
    """
    Read MessageHeader resource by ID.
    
    Args:
        id: MessageHeader resource ID
        
    Returns:
        MessageHeader resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MessageHeader/{id}")


async def update_messageheader(id: str, input: CreateMessageHeaderInput) -> dict:
    """
    Update existing MessageHeader resource.
    
    Args:
        id: MessageHeader resource ID
        input: Updated MessageHeader parameters
        
    Returns:
        Updated MessageHeader resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MessageHeader/{id}", data)


async def delete_messageheader(id: str) -> dict:
    """
    Delete MessageHeader resource by ID.
    
    Args:
        id: MessageHeader resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MessageHeader/{id}")


async def search_messageheader(params: SearchMessageHeaderInput) -> dict:
    """
    Search for MessageHeader resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MessageHeader resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MessageHeader", params=query_params)


# =============================================================================
# MOLECULARSEQUENCE OPERATIONS
# =============================================================================


async def create_molecularsequence(input: CreateMolecularSequenceInput) -> dict:
    """
    Create a new MolecularSequence resource.
    
    Args:
        input: MolecularSequence creation parameters
        
    Returns:
        Created MolecularSequence resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("MolecularSequence", data)


async def read_molecularsequence(id: str) -> dict:
    """
    Read MolecularSequence resource by ID.
    
    Args:
        id: MolecularSequence resource ID
        
    Returns:
        MolecularSequence resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"MolecularSequence/{id}")


async def update_molecularsequence(id: str, input: CreateMolecularSequenceInput) -> dict:
    """
    Update existing MolecularSequence resource.
    
    Args:
        id: MolecularSequence resource ID
        input: Updated MolecularSequence parameters
        
    Returns:
        Updated MolecularSequence resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"MolecularSequence/{id}", data)


async def delete_molecularsequence(id: str) -> dict:
    """
    Delete MolecularSequence resource by ID.
    
    Args:
        id: MolecularSequence resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"MolecularSequence/{id}")


async def search_molecularsequence(params: SearchMolecularSequenceInput) -> dict:
    """
    Search for MolecularSequence resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of MolecularSequence resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("MolecularSequence", params=query_params)


# =============================================================================
# NAMINGSYSTEM OPERATIONS
# =============================================================================


async def create_namingsystem(input: CreateNamingSystemInput) -> dict:
    """
    Create a new NamingSystem resource.
    
    Args:
        input: NamingSystem creation parameters
        
    Returns:
        Created NamingSystem resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("NamingSystem", data)


async def read_namingsystem(id: str) -> dict:
    """
    Read NamingSystem resource by ID.
    
    Args:
        id: NamingSystem resource ID
        
    Returns:
        NamingSystem resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"NamingSystem/{id}")


async def update_namingsystem(id: str, input: CreateNamingSystemInput) -> dict:
    """
    Update existing NamingSystem resource.
    
    Args:
        id: NamingSystem resource ID
        input: Updated NamingSystem parameters
        
    Returns:
        Updated NamingSystem resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"NamingSystem/{id}", data)


async def delete_namingsystem(id: str) -> dict:
    """
    Delete NamingSystem resource by ID.
    
    Args:
        id: NamingSystem resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"NamingSystem/{id}")


async def search_namingsystem(params: SearchNamingSystemInput) -> dict:
    """
    Search for NamingSystem resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of NamingSystem resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("NamingSystem", params=query_params)


# =============================================================================
# NUTRITIONORDER OPERATIONS
# =============================================================================


async def create_nutritionorder(input: CreateNutritionOrderInput) -> dict:
    """
    Create a new NutritionOrder resource.
    
    Args:
        input: NutritionOrder creation parameters
        
    Returns:
        Created NutritionOrder resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("NutritionOrder", data)


async def read_nutritionorder(id: str) -> dict:
    """
    Read NutritionOrder resource by ID.
    
    Args:
        id: NutritionOrder resource ID
        
    Returns:
        NutritionOrder resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"NutritionOrder/{id}")


async def update_nutritionorder(id: str, input: CreateNutritionOrderInput) -> dict:
    """
    Update existing NutritionOrder resource.
    
    Args:
        id: NutritionOrder resource ID
        input: Updated NutritionOrder parameters
        
    Returns:
        Updated NutritionOrder resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"NutritionOrder/{id}", data)


async def delete_nutritionorder(id: str) -> dict:
    """
    Delete NutritionOrder resource by ID.
    
    Args:
        id: NutritionOrder resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"NutritionOrder/{id}")


async def search_nutritionorder(params: SearchNutritionOrderInput) -> dict:
    """
    Search for NutritionOrder resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of NutritionOrder resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("NutritionOrder", params=query_params)


# =============================================================================
# NUTRITIONPRODUCT OPERATIONS
# =============================================================================


async def create_nutritionproduct(input: CreateNutritionProductInput) -> dict:
    """
    Create a new NutritionProduct resource.
    
    Args:
        input: NutritionProduct creation parameters
        
    Returns:
        Created NutritionProduct resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("NutritionProduct", data)


async def read_nutritionproduct(id: str) -> dict:
    """
    Read NutritionProduct resource by ID.
    
    Args:
        id: NutritionProduct resource ID
        
    Returns:
        NutritionProduct resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"NutritionProduct/{id}")


async def update_nutritionproduct(id: str, input: CreateNutritionProductInput) -> dict:
    """
    Update existing NutritionProduct resource.
    
    Args:
        id: NutritionProduct resource ID
        input: Updated NutritionProduct parameters
        
    Returns:
        Updated NutritionProduct resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"NutritionProduct/{id}", data)


async def delete_nutritionproduct(id: str) -> dict:
    """
    Delete NutritionProduct resource by ID.
    
    Args:
        id: NutritionProduct resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"NutritionProduct/{id}")


async def search_nutritionproduct(params: SearchNutritionProductInput) -> dict:
    """
    Search for NutritionProduct resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of NutritionProduct resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("NutritionProduct", params=query_params)


# =============================================================================
# OBSERVATION OPERATIONS
# =============================================================================


async def create_observation(input: CreateObservationInput) -> dict:
    """
    Create a new Observation resource.
    
    Args:
        input: Observation creation parameters
        
    Returns:
        Created Observation resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Observation", data)


async def read_observation(id: str) -> dict:
    """
    Read Observation resource by ID.
    
    Args:
        id: Observation resource ID
        
    Returns:
        Observation resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Observation/{id}")


async def update_observation(id: str, input: CreateObservationInput) -> dict:
    """
    Update existing Observation resource.
    
    Args:
        id: Observation resource ID
        input: Updated Observation parameters
        
    Returns:
        Updated Observation resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Observation/{id}", data)


async def delete_observation(id: str) -> dict:
    """
    Delete Observation resource by ID.
    
    Args:
        id: Observation resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Observation/{id}")


async def search_observation(params: SearchObservationInput) -> dict:
    """
    Search for Observation resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Observation resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Observation", params=query_params)


# =============================================================================
# OBSERVATIONDEFINITION OPERATIONS
# =============================================================================


async def create_observationdefinition(input: CreateObservationDefinitionInput) -> dict:
    """
    Create a new ObservationDefinition resource.
    
    Args:
        input: ObservationDefinition creation parameters
        
    Returns:
        Created ObservationDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ObservationDefinition", data)


async def read_observationdefinition(id: str) -> dict:
    """
    Read ObservationDefinition resource by ID.
    
    Args:
        id: ObservationDefinition resource ID
        
    Returns:
        ObservationDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ObservationDefinition/{id}")


async def update_observationdefinition(id: str, input: CreateObservationDefinitionInput) -> dict:
    """
    Update existing ObservationDefinition resource.
    
    Args:
        id: ObservationDefinition resource ID
        input: Updated ObservationDefinition parameters
        
    Returns:
        Updated ObservationDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ObservationDefinition/{id}", data)


async def delete_observationdefinition(id: str) -> dict:
    """
    Delete ObservationDefinition resource by ID.
    
    Args:
        id: ObservationDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ObservationDefinition/{id}")


async def search_observationdefinition(params: SearchObservationDefinitionInput) -> dict:
    """
    Search for ObservationDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ObservationDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ObservationDefinition", params=query_params)


# =============================================================================
# OPERATIONDEFINITION OPERATIONS
# =============================================================================


async def create_operationdefinition(input: CreateOperationDefinitionInput) -> dict:
    """
    Create a new OperationDefinition resource.
    
    Args:
        input: OperationDefinition creation parameters
        
    Returns:
        Created OperationDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("OperationDefinition", data)


async def read_operationdefinition(id: str) -> dict:
    """
    Read OperationDefinition resource by ID.
    
    Args:
        id: OperationDefinition resource ID
        
    Returns:
        OperationDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"OperationDefinition/{id}")


async def update_operationdefinition(id: str, input: CreateOperationDefinitionInput) -> dict:
    """
    Update existing OperationDefinition resource.
    
    Args:
        id: OperationDefinition resource ID
        input: Updated OperationDefinition parameters
        
    Returns:
        Updated OperationDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"OperationDefinition/{id}", data)


async def delete_operationdefinition(id: str) -> dict:
    """
    Delete OperationDefinition resource by ID.
    
    Args:
        id: OperationDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"OperationDefinition/{id}")


async def search_operationdefinition(params: SearchOperationDefinitionInput) -> dict:
    """
    Search for OperationDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of OperationDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("OperationDefinition", params=query_params)


# =============================================================================
# OPERATIONOUTCOME OPERATIONS
# =============================================================================


async def create_operationoutcome(input: CreateOperationOutcomeInput) -> dict:
    """
    Create a new OperationOutcome resource.
    
    Args:
        input: OperationOutcome creation parameters
        
    Returns:
        Created OperationOutcome resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("OperationOutcome", data)


async def read_operationoutcome(id: str) -> dict:
    """
    Read OperationOutcome resource by ID.
    
    Args:
        id: OperationOutcome resource ID
        
    Returns:
        OperationOutcome resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"OperationOutcome/{id}")


async def update_operationoutcome(id: str, input: CreateOperationOutcomeInput) -> dict:
    """
    Update existing OperationOutcome resource.
    
    Args:
        id: OperationOutcome resource ID
        input: Updated OperationOutcome parameters
        
    Returns:
        Updated OperationOutcome resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"OperationOutcome/{id}", data)


async def delete_operationoutcome(id: str) -> dict:
    """
    Delete OperationOutcome resource by ID.
    
    Args:
        id: OperationOutcome resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"OperationOutcome/{id}")


async def search_operationoutcome(params: SearchOperationOutcomeInput) -> dict:
    """
    Search for OperationOutcome resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of OperationOutcome resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("OperationOutcome", params=query_params)


# =============================================================================
# ORGANIZATION OPERATIONS
# =============================================================================


async def create_organization(input: CreateOrganizationInput) -> dict:
    """
    Create a new Organization resource.
    
    Args:
        input: Organization creation parameters
        
    Returns:
        Created Organization resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Organization", data)


async def read_organization(id: str) -> dict:
    """
    Read Organization resource by ID.
    
    Args:
        id: Organization resource ID
        
    Returns:
        Organization resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Organization/{id}")


async def update_organization(id: str, input: CreateOrganizationInput) -> dict:
    """
    Update existing Organization resource.
    
    Args:
        id: Organization resource ID
        input: Updated Organization parameters
        
    Returns:
        Updated Organization resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Organization/{id}", data)


async def delete_organization(id: str) -> dict:
    """
    Delete Organization resource by ID.
    
    Args:
        id: Organization resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Organization/{id}")


async def search_organization(params: SearchOrganizationInput) -> dict:
    """
    Search for Organization resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Organization resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Organization", params=query_params)


# =============================================================================
# PACKAGEDPRODUCTDEFINITION OPERATIONS
# =============================================================================


async def create_packagedproductdefinition(input: CreatePackagedProductDefinitionInput) -> dict:
    """
    Create a new PackagedProductDefinition resource.
    
    Args:
        input: PackagedProductDefinition creation parameters
        
    Returns:
        Created PackagedProductDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("PackagedProductDefinition", data)


async def read_packagedproductdefinition(id: str) -> dict:
    """
    Read PackagedProductDefinition resource by ID.
    
    Args:
        id: PackagedProductDefinition resource ID
        
    Returns:
        PackagedProductDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"PackagedProductDefinition/{id}")


async def update_packagedproductdefinition(id: str, input: CreatePackagedProductDefinitionInput) -> dict:
    """
    Update existing PackagedProductDefinition resource.
    
    Args:
        id: PackagedProductDefinition resource ID
        input: Updated PackagedProductDefinition parameters
        
    Returns:
        Updated PackagedProductDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"PackagedProductDefinition/{id}", data)


async def delete_packagedproductdefinition(id: str) -> dict:
    """
    Delete PackagedProductDefinition resource by ID.
    
    Args:
        id: PackagedProductDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"PackagedProductDefinition/{id}")


async def search_packagedproductdefinition(params: SearchPackagedProductDefinitionInput) -> dict:
    """
    Search for PackagedProductDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of PackagedProductDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("PackagedProductDefinition", params=query_params)


# =============================================================================
# PARAMETER OPERATIONS
# =============================================================================


async def read_parameter(id: str) -> dict:
    """
    Read Parameter resource by ID.
    
    Args:
        id: Parameter resource ID
        
    Returns:
        Parameter resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Parameter/{id}")


async def delete_parameter(id: str) -> dict:
    """
    Delete Parameter resource by ID.
    
    Args:
        id: Parameter resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Parameter/{id}")


# =============================================================================
# PATIENT OPERATIONS
# =============================================================================


async def create_patient(input: CreatePatientInput) -> dict:
    """
    Create a new Patient resource.
    
    Args:
        input: Patient creation parameters
        
    Returns:
        Created Patient resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Patient", data)


async def read_patient(id: str) -> dict:
    """
    Read Patient resource by ID.
    
    Args:
        id: Patient resource ID
        
    Returns:
        Patient resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Patient/{id}")


async def update_patient(id: str, input: CreatePatientInput) -> dict:
    """
    Update existing Patient resource.
    
    Args:
        id: Patient resource ID
        input: Updated Patient parameters
        
    Returns:
        Updated Patient resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Patient/{id}", data)


async def delete_patient(id: str) -> dict:
    """
    Delete Patient resource by ID.
    
    Args:
        id: Patient resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Patient/{id}")


async def search_patient(params: SearchPatientInput) -> dict:
    """
    Search for Patient resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Patient resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Patient", params=query_params)


# =============================================================================
# PAYMENTNOTICE OPERATIONS
# =============================================================================


async def create_paymentnotice(input: CreatePaymentNoticeInput) -> dict:
    """
    Create a new PaymentNotice resource.
    
    Args:
        input: PaymentNotice creation parameters
        
    Returns:
        Created PaymentNotice resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("PaymentNotice", data)


async def read_paymentnotice(id: str) -> dict:
    """
    Read PaymentNotice resource by ID.
    
    Args:
        id: PaymentNotice resource ID
        
    Returns:
        PaymentNotice resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"PaymentNotice/{id}")


async def update_paymentnotice(id: str, input: CreatePaymentNoticeInput) -> dict:
    """
    Update existing PaymentNotice resource.
    
    Args:
        id: PaymentNotice resource ID
        input: Updated PaymentNotice parameters
        
    Returns:
        Updated PaymentNotice resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"PaymentNotice/{id}", data)


async def delete_paymentnotice(id: str) -> dict:
    """
    Delete PaymentNotice resource by ID.
    
    Args:
        id: PaymentNotice resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"PaymentNotice/{id}")


async def search_paymentnotice(params: SearchPaymentNoticeInput) -> dict:
    """
    Search for PaymentNotice resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of PaymentNotice resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("PaymentNotice", params=query_params)


# =============================================================================
# PAYMENTRECONCILIATION OPERATIONS
# =============================================================================


async def create_paymentreconciliation(input: CreatePaymentReconciliationInput) -> dict:
    """
    Create a new PaymentReconciliation resource.
    
    Args:
        input: PaymentReconciliation creation parameters
        
    Returns:
        Created PaymentReconciliation resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("PaymentReconciliation", data)


async def read_paymentreconciliation(id: str) -> dict:
    """
    Read PaymentReconciliation resource by ID.
    
    Args:
        id: PaymentReconciliation resource ID
        
    Returns:
        PaymentReconciliation resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"PaymentReconciliation/{id}")


async def update_paymentreconciliation(id: str, input: CreatePaymentReconciliationInput) -> dict:
    """
    Update existing PaymentReconciliation resource.
    
    Args:
        id: PaymentReconciliation resource ID
        input: Updated PaymentReconciliation parameters
        
    Returns:
        Updated PaymentReconciliation resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"PaymentReconciliation/{id}", data)


async def delete_paymentreconciliation(id: str) -> dict:
    """
    Delete PaymentReconciliation resource by ID.
    
    Args:
        id: PaymentReconciliation resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"PaymentReconciliation/{id}")


async def search_paymentreconciliation(params: SearchPaymentReconciliationInput) -> dict:
    """
    Search for PaymentReconciliation resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of PaymentReconciliation resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("PaymentReconciliation", params=query_params)


# =============================================================================
# PERSON OPERATIONS
# =============================================================================


async def create_person(input: CreatePersonInput) -> dict:
    """
    Create a new Person resource.
    
    Args:
        input: Person creation parameters
        
    Returns:
        Created Person resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Person", data)


async def read_person(id: str) -> dict:
    """
    Read Person resource by ID.
    
    Args:
        id: Person resource ID
        
    Returns:
        Person resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Person/{id}")


async def update_person(id: str, input: CreatePersonInput) -> dict:
    """
    Update existing Person resource.
    
    Args:
        id: Person resource ID
        input: Updated Person parameters
        
    Returns:
        Updated Person resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Person/{id}", data)


async def delete_person(id: str) -> dict:
    """
    Delete Person resource by ID.
    
    Args:
        id: Person resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Person/{id}")


async def search_person(params: SearchPersonInput) -> dict:
    """
    Search for Person resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Person resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Person", params=query_params)


# =============================================================================
# PLANDEFINITION OPERATIONS
# =============================================================================


async def create_plandefinition(input: CreatePlanDefinitionInput) -> dict:
    """
    Create a new PlanDefinition resource.
    
    Args:
        input: PlanDefinition creation parameters
        
    Returns:
        Created PlanDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("PlanDefinition", data)


async def read_plandefinition(id: str) -> dict:
    """
    Read PlanDefinition resource by ID.
    
    Args:
        id: PlanDefinition resource ID
        
    Returns:
        PlanDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"PlanDefinition/{id}")


async def update_plandefinition(id: str, input: CreatePlanDefinitionInput) -> dict:
    """
    Update existing PlanDefinition resource.
    
    Args:
        id: PlanDefinition resource ID
        input: Updated PlanDefinition parameters
        
    Returns:
        Updated PlanDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"PlanDefinition/{id}", data)


async def delete_plandefinition(id: str) -> dict:
    """
    Delete PlanDefinition resource by ID.
    
    Args:
        id: PlanDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"PlanDefinition/{id}")


async def search_plandefinition(params: SearchPlanDefinitionInput) -> dict:
    """
    Search for PlanDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of PlanDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("PlanDefinition", params=query_params)


# =============================================================================
# PRACTITIONER OPERATIONS
# =============================================================================


async def create_practitioner(input: CreatePractitionerInput) -> dict:
    """
    Create a new Practitioner resource.
    
    Args:
        input: Practitioner creation parameters
        
    Returns:
        Created Practitioner resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Practitioner", data)


async def read_practitioner(id: str) -> dict:
    """
    Read Practitioner resource by ID.
    
    Args:
        id: Practitioner resource ID
        
    Returns:
        Practitioner resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Practitioner/{id}")


async def update_practitioner(id: str, input: CreatePractitionerInput) -> dict:
    """
    Update existing Practitioner resource.
    
    Args:
        id: Practitioner resource ID
        input: Updated Practitioner parameters
        
    Returns:
        Updated Practitioner resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Practitioner/{id}", data)


async def delete_practitioner(id: str) -> dict:
    """
    Delete Practitioner resource by ID.
    
    Args:
        id: Practitioner resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Practitioner/{id}")


async def search_practitioner(params: SearchPractitionerInput) -> dict:
    """
    Search for Practitioner resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Practitioner resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Practitioner", params=query_params)


# =============================================================================
# PRACTITIONERROLE OPERATIONS
# =============================================================================


async def create_practitionerrole(input: CreatePractitionerRoleInput) -> dict:
    """
    Create a new PractitionerRole resource.
    
    Args:
        input: PractitionerRole creation parameters
        
    Returns:
        Created PractitionerRole resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("PractitionerRole", data)


async def read_practitionerrole(id: str) -> dict:
    """
    Read PractitionerRole resource by ID.
    
    Args:
        id: PractitionerRole resource ID
        
    Returns:
        PractitionerRole resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"PractitionerRole/{id}")


async def update_practitionerrole(id: str, input: CreatePractitionerRoleInput) -> dict:
    """
    Update existing PractitionerRole resource.
    
    Args:
        id: PractitionerRole resource ID
        input: Updated PractitionerRole parameters
        
    Returns:
        Updated PractitionerRole resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"PractitionerRole/{id}", data)


async def delete_practitionerrole(id: str) -> dict:
    """
    Delete PractitionerRole resource by ID.
    
    Args:
        id: PractitionerRole resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"PractitionerRole/{id}")


async def search_practitionerrole(params: SearchPractitionerRoleInput) -> dict:
    """
    Search for PractitionerRole resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of PractitionerRole resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("PractitionerRole", params=query_params)


# =============================================================================
# PROCEDURE OPERATIONS
# =============================================================================


async def create_procedure(input: CreateProcedureInput) -> dict:
    """
    Create a new Procedure resource.
    
    Args:
        input: Procedure creation parameters
        
    Returns:
        Created Procedure resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Procedure", data)


async def read_procedure(id: str) -> dict:
    """
    Read Procedure resource by ID.
    
    Args:
        id: Procedure resource ID
        
    Returns:
        Procedure resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Procedure/{id}")


async def update_procedure(id: str, input: CreateProcedureInput) -> dict:
    """
    Update existing Procedure resource.
    
    Args:
        id: Procedure resource ID
        input: Updated Procedure parameters
        
    Returns:
        Updated Procedure resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Procedure/{id}", data)


async def delete_procedure(id: str) -> dict:
    """
    Delete Procedure resource by ID.
    
    Args:
        id: Procedure resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Procedure/{id}")


async def search_procedure(params: SearchProcedureInput) -> dict:
    """
    Search for Procedure resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Procedure resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Procedure", params=query_params)


# =============================================================================
# PROVENANCE OPERATIONS
# =============================================================================


async def create_provenance(input: CreateProvenanceInput) -> dict:
    """
    Create a new Provenance resource.
    
    Args:
        input: Provenance creation parameters
        
    Returns:
        Created Provenance resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Provenance", data)


async def read_provenance(id: str) -> dict:
    """
    Read Provenance resource by ID.
    
    Args:
        id: Provenance resource ID
        
    Returns:
        Provenance resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Provenance/{id}")


async def update_provenance(id: str, input: CreateProvenanceInput) -> dict:
    """
    Update existing Provenance resource.
    
    Args:
        id: Provenance resource ID
        input: Updated Provenance parameters
        
    Returns:
        Updated Provenance resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Provenance/{id}", data)


async def delete_provenance(id: str) -> dict:
    """
    Delete Provenance resource by ID.
    
    Args:
        id: Provenance resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Provenance/{id}")


async def search_provenance(params: SearchProvenanceInput) -> dict:
    """
    Search for Provenance resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Provenance resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Provenance", params=query_params)


# =============================================================================
# QUESTIONNAIRE OPERATIONS
# =============================================================================


async def create_questionnaire(input: CreateQuestionnaireInput) -> dict:
    """
    Create a new Questionnaire resource.
    
    Args:
        input: Questionnaire creation parameters
        
    Returns:
        Created Questionnaire resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Questionnaire", data)


async def read_questionnaire(id: str) -> dict:
    """
    Read Questionnaire resource by ID.
    
    Args:
        id: Questionnaire resource ID
        
    Returns:
        Questionnaire resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Questionnaire/{id}")


async def update_questionnaire(id: str, input: CreateQuestionnaireInput) -> dict:
    """
    Update existing Questionnaire resource.
    
    Args:
        id: Questionnaire resource ID
        input: Updated Questionnaire parameters
        
    Returns:
        Updated Questionnaire resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Questionnaire/{id}", data)


async def delete_questionnaire(id: str) -> dict:
    """
    Delete Questionnaire resource by ID.
    
    Args:
        id: Questionnaire resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Questionnaire/{id}")


async def search_questionnaire(params: SearchQuestionnaireInput) -> dict:
    """
    Search for Questionnaire resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Questionnaire resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Questionnaire", params=query_params)


# =============================================================================
# QUESTIONNAIRERESPONSE OPERATIONS
# =============================================================================


async def create_questionnaireresponse(input: CreateQuestionnaireResponseInput) -> dict:
    """
    Create a new QuestionnaireResponse resource.
    
    Args:
        input: QuestionnaireResponse creation parameters
        
    Returns:
        Created QuestionnaireResponse resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("QuestionnaireResponse", data)


async def read_questionnaireresponse(id: str) -> dict:
    """
    Read QuestionnaireResponse resource by ID.
    
    Args:
        id: QuestionnaireResponse resource ID
        
    Returns:
        QuestionnaireResponse resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"QuestionnaireResponse/{id}")


async def update_questionnaireresponse(id: str, input: CreateQuestionnaireResponseInput) -> dict:
    """
    Update existing QuestionnaireResponse resource.
    
    Args:
        id: QuestionnaireResponse resource ID
        input: Updated QuestionnaireResponse parameters
        
    Returns:
        Updated QuestionnaireResponse resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"QuestionnaireResponse/{id}", data)


async def delete_questionnaireresponse(id: str) -> dict:
    """
    Delete QuestionnaireResponse resource by ID.
    
    Args:
        id: QuestionnaireResponse resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"QuestionnaireResponse/{id}")


async def search_questionnaireresponse(params: SearchQuestionnaireResponseInput) -> dict:
    """
    Search for QuestionnaireResponse resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of QuestionnaireResponse resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("QuestionnaireResponse", params=query_params)


# =============================================================================
# REGULATEDAUTHORIZATION OPERATIONS
# =============================================================================


async def create_regulatedauthorization(input: CreateRegulatedAuthorizationInput) -> dict:
    """
    Create a new RegulatedAuthorization resource.
    
    Args:
        input: RegulatedAuthorization creation parameters
        
    Returns:
        Created RegulatedAuthorization resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("RegulatedAuthorization", data)


async def read_regulatedauthorization(id: str) -> dict:
    """
    Read RegulatedAuthorization resource by ID.
    
    Args:
        id: RegulatedAuthorization resource ID
        
    Returns:
        RegulatedAuthorization resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"RegulatedAuthorization/{id}")


async def update_regulatedauthorization(id: str, input: CreateRegulatedAuthorizationInput) -> dict:
    """
    Update existing RegulatedAuthorization resource.
    
    Args:
        id: RegulatedAuthorization resource ID
        input: Updated RegulatedAuthorization parameters
        
    Returns:
        Updated RegulatedAuthorization resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"RegulatedAuthorization/{id}", data)


async def delete_regulatedauthorization(id: str) -> dict:
    """
    Delete RegulatedAuthorization resource by ID.
    
    Args:
        id: RegulatedAuthorization resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"RegulatedAuthorization/{id}")


async def search_regulatedauthorization(params: SearchRegulatedAuthorizationInput) -> dict:
    """
    Search for RegulatedAuthorization resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of RegulatedAuthorization resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("RegulatedAuthorization", params=query_params)


# =============================================================================
# RELATEDPERSON OPERATIONS
# =============================================================================


async def create_relatedperson(input: CreateRelatedPersonInput) -> dict:
    """
    Create a new RelatedPerson resource.
    
    Args:
        input: RelatedPerson creation parameters
        
    Returns:
        Created RelatedPerson resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("RelatedPerson", data)


async def read_relatedperson(id: str) -> dict:
    """
    Read RelatedPerson resource by ID.
    
    Args:
        id: RelatedPerson resource ID
        
    Returns:
        RelatedPerson resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"RelatedPerson/{id}")


async def update_relatedperson(id: str, input: CreateRelatedPersonInput) -> dict:
    """
    Update existing RelatedPerson resource.
    
    Args:
        id: RelatedPerson resource ID
        input: Updated RelatedPerson parameters
        
    Returns:
        Updated RelatedPerson resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"RelatedPerson/{id}", data)


async def delete_relatedperson(id: str) -> dict:
    """
    Delete RelatedPerson resource by ID.
    
    Args:
        id: RelatedPerson resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"RelatedPerson/{id}")


async def search_relatedperson(params: SearchRelatedPersonInput) -> dict:
    """
    Search for RelatedPerson resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of RelatedPerson resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("RelatedPerson", params=query_params)


# =============================================================================
# RESEARCHDEFINITION OPERATIONS
# =============================================================================


async def create_researchdefinition(input: CreateResearchDefinitionInput) -> dict:
    """
    Create a new ResearchDefinition resource.
    
    Args:
        input: ResearchDefinition creation parameters
        
    Returns:
        Created ResearchDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ResearchDefinition", data)


async def read_researchdefinition(id: str) -> dict:
    """
    Read ResearchDefinition resource by ID.
    
    Args:
        id: ResearchDefinition resource ID
        
    Returns:
        ResearchDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ResearchDefinition/{id}")


async def update_researchdefinition(id: str, input: CreateResearchDefinitionInput) -> dict:
    """
    Update existing ResearchDefinition resource.
    
    Args:
        id: ResearchDefinition resource ID
        input: Updated ResearchDefinition parameters
        
    Returns:
        Updated ResearchDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ResearchDefinition/{id}", data)


async def delete_researchdefinition(id: str) -> dict:
    """
    Delete ResearchDefinition resource by ID.
    
    Args:
        id: ResearchDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ResearchDefinition/{id}")


async def search_researchdefinition(params: SearchResearchDefinitionInput) -> dict:
    """
    Search for ResearchDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ResearchDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ResearchDefinition", params=query_params)


# =============================================================================
# RESEARCHELEMENTDEFINITION OPERATIONS
# =============================================================================


async def create_researchelementdefinition(input: CreateResearchElementDefinitionInput) -> dict:
    """
    Create a new ResearchElementDefinition resource.
    
    Args:
        input: ResearchElementDefinition creation parameters
        
    Returns:
        Created ResearchElementDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ResearchElementDefinition", data)


async def read_researchelementdefinition(id: str) -> dict:
    """
    Read ResearchElementDefinition resource by ID.
    
    Args:
        id: ResearchElementDefinition resource ID
        
    Returns:
        ResearchElementDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ResearchElementDefinition/{id}")


async def update_researchelementdefinition(id: str, input: CreateResearchElementDefinitionInput) -> dict:
    """
    Update existing ResearchElementDefinition resource.
    
    Args:
        id: ResearchElementDefinition resource ID
        input: Updated ResearchElementDefinition parameters
        
    Returns:
        Updated ResearchElementDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ResearchElementDefinition/{id}", data)


async def delete_researchelementdefinition(id: str) -> dict:
    """
    Delete ResearchElementDefinition resource by ID.
    
    Args:
        id: ResearchElementDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ResearchElementDefinition/{id}")


async def search_researchelementdefinition(params: SearchResearchElementDefinitionInput) -> dict:
    """
    Search for ResearchElementDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ResearchElementDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ResearchElementDefinition", params=query_params)


# =============================================================================
# RESEARCHSTUDY OPERATIONS
# =============================================================================


async def create_researchstudy(input: CreateResearchStudyInput) -> dict:
    """
    Create a new ResearchStudy resource.
    
    Args:
        input: ResearchStudy creation parameters
        
    Returns:
        Created ResearchStudy resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ResearchStudy", data)


async def read_researchstudy(id: str) -> dict:
    """
    Read ResearchStudy resource by ID.
    
    Args:
        id: ResearchStudy resource ID
        
    Returns:
        ResearchStudy resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ResearchStudy/{id}")


async def update_researchstudy(id: str, input: CreateResearchStudyInput) -> dict:
    """
    Update existing ResearchStudy resource.
    
    Args:
        id: ResearchStudy resource ID
        input: Updated ResearchStudy parameters
        
    Returns:
        Updated ResearchStudy resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ResearchStudy/{id}", data)


async def delete_researchstudy(id: str) -> dict:
    """
    Delete ResearchStudy resource by ID.
    
    Args:
        id: ResearchStudy resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ResearchStudy/{id}")


async def search_researchstudy(params: SearchResearchStudyInput) -> dict:
    """
    Search for ResearchStudy resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ResearchStudy resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ResearchStudy", params=query_params)


# =============================================================================
# RESEARCHSUBJECT OPERATIONS
# =============================================================================


async def create_researchsubject(input: CreateResearchSubjectInput) -> dict:
    """
    Create a new ResearchSubject resource.
    
    Args:
        input: ResearchSubject creation parameters
        
    Returns:
        Created ResearchSubject resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ResearchSubject", data)


async def read_researchsubject(id: str) -> dict:
    """
    Read ResearchSubject resource by ID.
    
    Args:
        id: ResearchSubject resource ID
        
    Returns:
        ResearchSubject resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ResearchSubject/{id}")


async def update_researchsubject(id: str, input: CreateResearchSubjectInput) -> dict:
    """
    Update existing ResearchSubject resource.
    
    Args:
        id: ResearchSubject resource ID
        input: Updated ResearchSubject parameters
        
    Returns:
        Updated ResearchSubject resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ResearchSubject/{id}", data)


async def delete_researchsubject(id: str) -> dict:
    """
    Delete ResearchSubject resource by ID.
    
    Args:
        id: ResearchSubject resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ResearchSubject/{id}")


async def search_researchsubject(params: SearchResearchSubjectInput) -> dict:
    """
    Search for ResearchSubject resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ResearchSubject resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ResearchSubject", params=query_params)


# =============================================================================
# RISKASSESSMENT OPERATIONS
# =============================================================================


async def create_riskassessment(input: CreateRiskAssessmentInput) -> dict:
    """
    Create a new RiskAssessment resource.
    
    Args:
        input: RiskAssessment creation parameters
        
    Returns:
        Created RiskAssessment resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("RiskAssessment", data)


async def read_riskassessment(id: str) -> dict:
    """
    Read RiskAssessment resource by ID.
    
    Args:
        id: RiskAssessment resource ID
        
    Returns:
        RiskAssessment resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"RiskAssessment/{id}")


async def update_riskassessment(id: str, input: CreateRiskAssessmentInput) -> dict:
    """
    Update existing RiskAssessment resource.
    
    Args:
        id: RiskAssessment resource ID
        input: Updated RiskAssessment parameters
        
    Returns:
        Updated RiskAssessment resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"RiskAssessment/{id}", data)


async def delete_riskassessment(id: str) -> dict:
    """
    Delete RiskAssessment resource by ID.
    
    Args:
        id: RiskAssessment resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"RiskAssessment/{id}")


async def search_riskassessment(params: SearchRiskAssessmentInput) -> dict:
    """
    Search for RiskAssessment resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of RiskAssessment resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("RiskAssessment", params=query_params)


# =============================================================================
# SCHEDULE OPERATIONS
# =============================================================================


async def create_schedule(input: CreateScheduleInput) -> dict:
    """
    Create a new Schedule resource.
    
    Args:
        input: Schedule creation parameters
        
    Returns:
        Created Schedule resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Schedule", data)


async def read_schedule(id: str) -> dict:
    """
    Read Schedule resource by ID.
    
    Args:
        id: Schedule resource ID
        
    Returns:
        Schedule resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Schedule/{id}")


async def update_schedule(id: str, input: CreateScheduleInput) -> dict:
    """
    Update existing Schedule resource.
    
    Args:
        id: Schedule resource ID
        input: Updated Schedule parameters
        
    Returns:
        Updated Schedule resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Schedule/{id}", data)


async def delete_schedule(id: str) -> dict:
    """
    Delete Schedule resource by ID.
    
    Args:
        id: Schedule resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Schedule/{id}")


async def search_schedule(params: SearchScheduleInput) -> dict:
    """
    Search for Schedule resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Schedule resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Schedule", params=query_params)


# =============================================================================
# SEARCHPARAMETER OPERATIONS
# =============================================================================


async def create_searchparameter(input: CreateSearchParameterInput) -> dict:
    """
    Create a new SearchParameter resource.
    
    Args:
        input: SearchParameter creation parameters
        
    Returns:
        Created SearchParameter resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SearchParameter", data)


async def read_searchparameter(id: str) -> dict:
    """
    Read SearchParameter resource by ID.
    
    Args:
        id: SearchParameter resource ID
        
    Returns:
        SearchParameter resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SearchParameter/{id}")


async def update_searchparameter(id: str, input: CreateSearchParameterInput) -> dict:
    """
    Update existing SearchParameter resource.
    
    Args:
        id: SearchParameter resource ID
        input: Updated SearchParameter parameters
        
    Returns:
        Updated SearchParameter resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SearchParameter/{id}", data)


async def delete_searchparameter(id: str) -> dict:
    """
    Delete SearchParameter resource by ID.
    
    Args:
        id: SearchParameter resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SearchParameter/{id}")


async def search_searchparameter(params: SearchSearchParameterInput) -> dict:
    """
    Search for SearchParameter resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SearchParameter resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SearchParameter", params=query_params)


# =============================================================================
# SERVICEREQUEST OPERATIONS
# =============================================================================


async def create_servicerequest(input: CreateServiceRequestInput) -> dict:
    """
    Create a new ServiceRequest resource.
    
    Args:
        input: ServiceRequest creation parameters
        
    Returns:
        Created ServiceRequest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ServiceRequest", data)


async def read_servicerequest(id: str) -> dict:
    """
    Read ServiceRequest resource by ID.
    
    Args:
        id: ServiceRequest resource ID
        
    Returns:
        ServiceRequest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ServiceRequest/{id}")


async def update_servicerequest(id: str, input: CreateServiceRequestInput) -> dict:
    """
    Update existing ServiceRequest resource.
    
    Args:
        id: ServiceRequest resource ID
        input: Updated ServiceRequest parameters
        
    Returns:
        Updated ServiceRequest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ServiceRequest/{id}", data)


async def delete_servicerequest(id: str) -> dict:
    """
    Delete ServiceRequest resource by ID.
    
    Args:
        id: ServiceRequest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ServiceRequest/{id}")


async def search_servicerequest(params: SearchServiceRequestInput) -> dict:
    """
    Search for ServiceRequest resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ServiceRequest resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ServiceRequest", params=query_params)


# =============================================================================
# SLOT OPERATIONS
# =============================================================================


async def create_slot(input: CreateSlotInput) -> dict:
    """
    Create a new Slot resource.
    
    Args:
        input: Slot creation parameters
        
    Returns:
        Created Slot resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Slot", data)


async def read_slot(id: str) -> dict:
    """
    Read Slot resource by ID.
    
    Args:
        id: Slot resource ID
        
    Returns:
        Slot resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Slot/{id}")


async def update_slot(id: str, input: CreateSlotInput) -> dict:
    """
    Update existing Slot resource.
    
    Args:
        id: Slot resource ID
        input: Updated Slot parameters
        
    Returns:
        Updated Slot resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Slot/{id}", data)


async def delete_slot(id: str) -> dict:
    """
    Delete Slot resource by ID.
    
    Args:
        id: Slot resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Slot/{id}")


async def search_slot(params: SearchSlotInput) -> dict:
    """
    Search for Slot resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Slot resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Slot", params=query_params)


# =============================================================================
# SPECIMEN OPERATIONS
# =============================================================================


async def create_specimen(input: CreateSpecimenInput) -> dict:
    """
    Create a new Specimen resource.
    
    Args:
        input: Specimen creation parameters
        
    Returns:
        Created Specimen resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Specimen", data)


async def read_specimen(id: str) -> dict:
    """
    Read Specimen resource by ID.
    
    Args:
        id: Specimen resource ID
        
    Returns:
        Specimen resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Specimen/{id}")


async def update_specimen(id: str, input: CreateSpecimenInput) -> dict:
    """
    Update existing Specimen resource.
    
    Args:
        id: Specimen resource ID
        input: Updated Specimen parameters
        
    Returns:
        Updated Specimen resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Specimen/{id}", data)


async def delete_specimen(id: str) -> dict:
    """
    Delete Specimen resource by ID.
    
    Args:
        id: Specimen resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Specimen/{id}")


async def search_specimen(params: SearchSpecimenInput) -> dict:
    """
    Search for Specimen resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Specimen resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Specimen", params=query_params)


# =============================================================================
# SPECIMENDEFINITION OPERATIONS
# =============================================================================


async def create_specimendefinition(input: CreateSpecimenDefinitionInput) -> dict:
    """
    Create a new SpecimenDefinition resource.
    
    Args:
        input: SpecimenDefinition creation parameters
        
    Returns:
        Created SpecimenDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SpecimenDefinition", data)


async def read_specimendefinition(id: str) -> dict:
    """
    Read SpecimenDefinition resource by ID.
    
    Args:
        id: SpecimenDefinition resource ID
        
    Returns:
        SpecimenDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SpecimenDefinition/{id}")


async def update_specimendefinition(id: str, input: CreateSpecimenDefinitionInput) -> dict:
    """
    Update existing SpecimenDefinition resource.
    
    Args:
        id: SpecimenDefinition resource ID
        input: Updated SpecimenDefinition parameters
        
    Returns:
        Updated SpecimenDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SpecimenDefinition/{id}", data)


async def delete_specimendefinition(id: str) -> dict:
    """
    Delete SpecimenDefinition resource by ID.
    
    Args:
        id: SpecimenDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SpecimenDefinition/{id}")


async def search_specimendefinition(params: SearchSpecimenDefinitionInput) -> dict:
    """
    Search for SpecimenDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SpecimenDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SpecimenDefinition", params=query_params)


# =============================================================================
# STRUCTUREDEFINITION OPERATIONS
# =============================================================================


async def create_structuredefinition(input: CreateStructureDefinitionInput) -> dict:
    """
    Create a new StructureDefinition resource.
    
    Args:
        input: StructureDefinition creation parameters
        
    Returns:
        Created StructureDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("StructureDefinition", data)


async def read_structuredefinition(id: str) -> dict:
    """
    Read StructureDefinition resource by ID.
    
    Args:
        id: StructureDefinition resource ID
        
    Returns:
        StructureDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"StructureDefinition/{id}")


async def update_structuredefinition(id: str, input: CreateStructureDefinitionInput) -> dict:
    """
    Update existing StructureDefinition resource.
    
    Args:
        id: StructureDefinition resource ID
        input: Updated StructureDefinition parameters
        
    Returns:
        Updated StructureDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"StructureDefinition/{id}", data)


async def delete_structuredefinition(id: str) -> dict:
    """
    Delete StructureDefinition resource by ID.
    
    Args:
        id: StructureDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"StructureDefinition/{id}")


async def search_structuredefinition(params: SearchStructureDefinitionInput) -> dict:
    """
    Search for StructureDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of StructureDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("StructureDefinition", params=query_params)


# =============================================================================
# STRUCTUREMAP OPERATIONS
# =============================================================================


async def create_structuremap(input: CreateStructureMapInput) -> dict:
    """
    Create a new StructureMap resource.
    
    Args:
        input: StructureMap creation parameters
        
    Returns:
        Created StructureMap resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("StructureMap", data)


async def read_structuremap(id: str) -> dict:
    """
    Read StructureMap resource by ID.
    
    Args:
        id: StructureMap resource ID
        
    Returns:
        StructureMap resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"StructureMap/{id}")


async def update_structuremap(id: str, input: CreateStructureMapInput) -> dict:
    """
    Update existing StructureMap resource.
    
    Args:
        id: StructureMap resource ID
        input: Updated StructureMap parameters
        
    Returns:
        Updated StructureMap resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"StructureMap/{id}", data)


async def delete_structuremap(id: str) -> dict:
    """
    Delete StructureMap resource by ID.
    
    Args:
        id: StructureMap resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"StructureMap/{id}")


async def search_structuremap(params: SearchStructureMapInput) -> dict:
    """
    Search for StructureMap resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of StructureMap resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("StructureMap", params=query_params)


# =============================================================================
# SUBSCRIPTION OPERATIONS
# =============================================================================


async def create_subscription(input: CreateSubscriptionInput) -> dict:
    """
    Create a new Subscription resource.
    
    Args:
        input: Subscription creation parameters
        
    Returns:
        Created Subscription resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Subscription", data)


async def read_subscription(id: str) -> dict:
    """
    Read Subscription resource by ID.
    
    Args:
        id: Subscription resource ID
        
    Returns:
        Subscription resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Subscription/{id}")


async def update_subscription(id: str, input: CreateSubscriptionInput) -> dict:
    """
    Update existing Subscription resource.
    
    Args:
        id: Subscription resource ID
        input: Updated Subscription parameters
        
    Returns:
        Updated Subscription resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Subscription/{id}", data)


async def delete_subscription(id: str) -> dict:
    """
    Delete Subscription resource by ID.
    
    Args:
        id: Subscription resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Subscription/{id}")


async def search_subscription(params: SearchSubscriptionInput) -> dict:
    """
    Search for Subscription resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Subscription resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Subscription", params=query_params)


# =============================================================================
# SUBSCRIPTIONSTATUS OPERATIONS
# =============================================================================


async def create_subscriptionstatus(input: CreateSubscriptionStatusInput) -> dict:
    """
    Create a new SubscriptionStatus resource.
    
    Args:
        input: SubscriptionStatus creation parameters
        
    Returns:
        Created SubscriptionStatus resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SubscriptionStatus", data)


async def read_subscriptionstatus(id: str) -> dict:
    """
    Read SubscriptionStatus resource by ID.
    
    Args:
        id: SubscriptionStatus resource ID
        
    Returns:
        SubscriptionStatus resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SubscriptionStatus/{id}")


async def update_subscriptionstatus(id: str, input: CreateSubscriptionStatusInput) -> dict:
    """
    Update existing SubscriptionStatus resource.
    
    Args:
        id: SubscriptionStatus resource ID
        input: Updated SubscriptionStatus parameters
        
    Returns:
        Updated SubscriptionStatus resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SubscriptionStatus/{id}", data)


async def delete_subscriptionstatus(id: str) -> dict:
    """
    Delete SubscriptionStatus resource by ID.
    
    Args:
        id: SubscriptionStatus resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SubscriptionStatus/{id}")


async def search_subscriptionstatus(params: SearchSubscriptionStatusInput) -> dict:
    """
    Search for SubscriptionStatus resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SubscriptionStatus resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SubscriptionStatus", params=query_params)


# =============================================================================
# SUBSCRIPTIONTOPIC OPERATIONS
# =============================================================================


async def create_subscriptiontopic(input: CreateSubscriptionTopicInput) -> dict:
    """
    Create a new SubscriptionTopic resource.
    
    Args:
        input: SubscriptionTopic creation parameters
        
    Returns:
        Created SubscriptionTopic resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SubscriptionTopic", data)


async def read_subscriptiontopic(id: str) -> dict:
    """
    Read SubscriptionTopic resource by ID.
    
    Args:
        id: SubscriptionTopic resource ID
        
    Returns:
        SubscriptionTopic resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SubscriptionTopic/{id}")


async def update_subscriptiontopic(id: str, input: CreateSubscriptionTopicInput) -> dict:
    """
    Update existing SubscriptionTopic resource.
    
    Args:
        id: SubscriptionTopic resource ID
        input: Updated SubscriptionTopic parameters
        
    Returns:
        Updated SubscriptionTopic resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SubscriptionTopic/{id}", data)


async def delete_subscriptiontopic(id: str) -> dict:
    """
    Delete SubscriptionTopic resource by ID.
    
    Args:
        id: SubscriptionTopic resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SubscriptionTopic/{id}")


async def search_subscriptiontopic(params: SearchSubscriptionTopicInput) -> dict:
    """
    Search for SubscriptionTopic resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SubscriptionTopic resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SubscriptionTopic", params=query_params)


# =============================================================================
# SUBSTANCE OPERATIONS
# =============================================================================


async def create_substance(input: CreateSubstanceInput) -> dict:
    """
    Create a new Substance resource.
    
    Args:
        input: Substance creation parameters
        
    Returns:
        Created Substance resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Substance", data)


async def read_substance(id: str) -> dict:
    """
    Read Substance resource by ID.
    
    Args:
        id: Substance resource ID
        
    Returns:
        Substance resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Substance/{id}")


async def update_substance(id: str, input: CreateSubstanceInput) -> dict:
    """
    Update existing Substance resource.
    
    Args:
        id: Substance resource ID
        input: Updated Substance parameters
        
    Returns:
        Updated Substance resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Substance/{id}", data)


async def delete_substance(id: str) -> dict:
    """
    Delete Substance resource by ID.
    
    Args:
        id: Substance resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Substance/{id}")


async def search_substance(params: SearchSubstanceInput) -> dict:
    """
    Search for Substance resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Substance resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Substance", params=query_params)


# =============================================================================
# SUBSTANCEDEFINITION OPERATIONS
# =============================================================================


async def create_substancedefinition(input: CreateSubstanceDefinitionInput) -> dict:
    """
    Create a new SubstanceDefinition resource.
    
    Args:
        input: SubstanceDefinition creation parameters
        
    Returns:
        Created SubstanceDefinition resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SubstanceDefinition", data)


async def read_substancedefinition(id: str) -> dict:
    """
    Read SubstanceDefinition resource by ID.
    
    Args:
        id: SubstanceDefinition resource ID
        
    Returns:
        SubstanceDefinition resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SubstanceDefinition/{id}")


async def update_substancedefinition(id: str, input: CreateSubstanceDefinitionInput) -> dict:
    """
    Update existing SubstanceDefinition resource.
    
    Args:
        id: SubstanceDefinition resource ID
        input: Updated SubstanceDefinition parameters
        
    Returns:
        Updated SubstanceDefinition resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SubstanceDefinition/{id}", data)


async def delete_substancedefinition(id: str) -> dict:
    """
    Delete SubstanceDefinition resource by ID.
    
    Args:
        id: SubstanceDefinition resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SubstanceDefinition/{id}")


async def search_substancedefinition(params: SearchSubstanceDefinitionInput) -> dict:
    """
    Search for SubstanceDefinition resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SubstanceDefinition resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SubstanceDefinition", params=query_params)


# =============================================================================
# SUBSTANCENUCLEICACID OPERATIONS
# =============================================================================


async def create_substancenucleicacid(input: CreateSubstanceNucleicAcidInput) -> dict:
    """
    Create a new SubstanceNucleicAcid resource.
    
    Args:
        input: SubstanceNucleicAcid creation parameters
        
    Returns:
        Created SubstanceNucleicAcid resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SubstanceNucleicAcid", data)


async def read_substancenucleicacid(id: str) -> dict:
    """
    Read SubstanceNucleicAcid resource by ID.
    
    Args:
        id: SubstanceNucleicAcid resource ID
        
    Returns:
        SubstanceNucleicAcid resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SubstanceNucleicAcid/{id}")


async def update_substancenucleicacid(id: str, input: CreateSubstanceNucleicAcidInput) -> dict:
    """
    Update existing SubstanceNucleicAcid resource.
    
    Args:
        id: SubstanceNucleicAcid resource ID
        input: Updated SubstanceNucleicAcid parameters
        
    Returns:
        Updated SubstanceNucleicAcid resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SubstanceNucleicAcid/{id}", data)


async def delete_substancenucleicacid(id: str) -> dict:
    """
    Delete SubstanceNucleicAcid resource by ID.
    
    Args:
        id: SubstanceNucleicAcid resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SubstanceNucleicAcid/{id}")


async def search_substancenucleicacid(params: SearchSubstanceNucleicAcidInput) -> dict:
    """
    Search for SubstanceNucleicAcid resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SubstanceNucleicAcid resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SubstanceNucleicAcid", params=query_params)


# =============================================================================
# SUBSTANCEPOLYMER OPERATIONS
# =============================================================================


async def create_substancepolymer(input: CreateSubstancePolymerInput) -> dict:
    """
    Create a new SubstancePolymer resource.
    
    Args:
        input: SubstancePolymer creation parameters
        
    Returns:
        Created SubstancePolymer resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SubstancePolymer", data)


async def read_substancepolymer(id: str) -> dict:
    """
    Read SubstancePolymer resource by ID.
    
    Args:
        id: SubstancePolymer resource ID
        
    Returns:
        SubstancePolymer resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SubstancePolymer/{id}")


async def update_substancepolymer(id: str, input: CreateSubstancePolymerInput) -> dict:
    """
    Update existing SubstancePolymer resource.
    
    Args:
        id: SubstancePolymer resource ID
        input: Updated SubstancePolymer parameters
        
    Returns:
        Updated SubstancePolymer resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SubstancePolymer/{id}", data)


async def delete_substancepolymer(id: str) -> dict:
    """
    Delete SubstancePolymer resource by ID.
    
    Args:
        id: SubstancePolymer resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SubstancePolymer/{id}")


async def search_substancepolymer(params: SearchSubstancePolymerInput) -> dict:
    """
    Search for SubstancePolymer resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SubstancePolymer resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SubstancePolymer", params=query_params)


# =============================================================================
# SUBSTANCEPROTEIN OPERATIONS
# =============================================================================


async def create_substanceprotein(input: CreateSubstanceProteinInput) -> dict:
    """
    Create a new SubstanceProtein resource.
    
    Args:
        input: SubstanceProtein creation parameters
        
    Returns:
        Created SubstanceProtein resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SubstanceProtein", data)


async def read_substanceprotein(id: str) -> dict:
    """
    Read SubstanceProtein resource by ID.
    
    Args:
        id: SubstanceProtein resource ID
        
    Returns:
        SubstanceProtein resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SubstanceProtein/{id}")


async def update_substanceprotein(id: str, input: CreateSubstanceProteinInput) -> dict:
    """
    Update existing SubstanceProtein resource.
    
    Args:
        id: SubstanceProtein resource ID
        input: Updated SubstanceProtein parameters
        
    Returns:
        Updated SubstanceProtein resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SubstanceProtein/{id}", data)


async def delete_substanceprotein(id: str) -> dict:
    """
    Delete SubstanceProtein resource by ID.
    
    Args:
        id: SubstanceProtein resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SubstanceProtein/{id}")


async def search_substanceprotein(params: SearchSubstanceProteinInput) -> dict:
    """
    Search for SubstanceProtein resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SubstanceProtein resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SubstanceProtein", params=query_params)


# =============================================================================
# SUBSTANCEREFERENCEINFORMATION OPERATIONS
# =============================================================================


async def create_substancereferenceinformation(input: CreateSubstanceReferenceInformationInput) -> dict:
    """
    Create a new SubstanceReferenceInformation resource.
    
    Args:
        input: SubstanceReferenceInformation creation parameters
        
    Returns:
        Created SubstanceReferenceInformation resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SubstanceReferenceInformation", data)


async def read_substancereferenceinformation(id: str) -> dict:
    """
    Read SubstanceReferenceInformation resource by ID.
    
    Args:
        id: SubstanceReferenceInformation resource ID
        
    Returns:
        SubstanceReferenceInformation resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SubstanceReferenceInformation/{id}")


async def update_substancereferenceinformation(id: str, input: CreateSubstanceReferenceInformationInput) -> dict:
    """
    Update existing SubstanceReferenceInformation resource.
    
    Args:
        id: SubstanceReferenceInformation resource ID
        input: Updated SubstanceReferenceInformation parameters
        
    Returns:
        Updated SubstanceReferenceInformation resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SubstanceReferenceInformation/{id}", data)


async def delete_substancereferenceinformation(id: str) -> dict:
    """
    Delete SubstanceReferenceInformation resource by ID.
    
    Args:
        id: SubstanceReferenceInformation resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SubstanceReferenceInformation/{id}")


async def search_substancereferenceinformation(params: SearchSubstanceReferenceInformationInput) -> dict:
    """
    Search for SubstanceReferenceInformation resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SubstanceReferenceInformation resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SubstanceReferenceInformation", params=query_params)


# =============================================================================
# SUBSTANCESOURCEMATERIAL OPERATIONS
# =============================================================================


async def create_substancesourcematerial(input: CreateSubstanceSourceMaterialInput) -> dict:
    """
    Create a new SubstanceSourceMaterial resource.
    
    Args:
        input: SubstanceSourceMaterial creation parameters
        
    Returns:
        Created SubstanceSourceMaterial resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SubstanceSourceMaterial", data)


async def read_substancesourcematerial(id: str) -> dict:
    """
    Read SubstanceSourceMaterial resource by ID.
    
    Args:
        id: SubstanceSourceMaterial resource ID
        
    Returns:
        SubstanceSourceMaterial resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SubstanceSourceMaterial/{id}")


async def update_substancesourcematerial(id: str, input: CreateSubstanceSourceMaterialInput) -> dict:
    """
    Update existing SubstanceSourceMaterial resource.
    
    Args:
        id: SubstanceSourceMaterial resource ID
        input: Updated SubstanceSourceMaterial parameters
        
    Returns:
        Updated SubstanceSourceMaterial resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SubstanceSourceMaterial/{id}", data)


async def delete_substancesourcematerial(id: str) -> dict:
    """
    Delete SubstanceSourceMaterial resource by ID.
    
    Args:
        id: SubstanceSourceMaterial resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SubstanceSourceMaterial/{id}")


async def search_substancesourcematerial(params: SearchSubstanceSourceMaterialInput) -> dict:
    """
    Search for SubstanceSourceMaterial resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of SubstanceSourceMaterial resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("SubstanceSourceMaterial", params=query_params)


# =============================================================================
# SUPPLYREQUEST OPERATIONS
# =============================================================================


async def create_supplyrequest(input: CreateSupplyRequestInput) -> dict:
    """
    Create a new SupplyRequest resource.
    
    Args:
        input: SupplyRequest creation parameters
        
    Returns:
        Created SupplyRequest resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("SupplyRequest", data)


async def read_supplyrequest(id: str) -> dict:
    """
    Read SupplyRequest resource by ID.
    
    Args:
        id: SupplyRequest resource ID
        
    Returns:
        SupplyRequest resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"SupplyRequest/{id}")


async def update_supplyrequest(id: str, input: CreateSupplyRequestInput) -> dict:
    """
    Update existing SupplyRequest resource.
    
    Args:
        id: SupplyRequest resource ID
        input: Updated SupplyRequest parameters
        
    Returns:
        Updated SupplyRequest resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"SupplyRequest/{id}", data)


async def delete_supplyrequest(id: str) -> dict:
    """
    Delete SupplyRequest resource by ID.
    
    Args:
        id: SupplyRequest resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"SupplyRequest/{id}")


# =============================================================================
# TASK OPERATIONS
# =============================================================================


async def create_task(input: CreateTaskInput) -> dict:
    """
    Create a new Task resource.
    
    Args:
        input: Task creation parameters
        
    Returns:
        Created Task resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("Task", data)


async def read_task(id: str) -> dict:
    """
    Read Task resource by ID.
    
    Args:
        id: Task resource ID
        
    Returns:
        Task resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"Task/{id}")


async def update_task(id: str, input: CreateTaskInput) -> dict:
    """
    Update existing Task resource.
    
    Args:
        id: Task resource ID
        input: Updated Task parameters
        
    Returns:
        Updated Task resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"Task/{id}", data)


async def delete_task(id: str) -> dict:
    """
    Delete Task resource by ID.
    
    Args:
        id: Task resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"Task/{id}")


async def search_task(params: SearchTaskInput) -> dict:
    """
    Search for Task resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of Task resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("Task", params=query_params)


# =============================================================================
# TERMINOLOGYCAPABILITIES OPERATIONS
# =============================================================================


async def create_terminologycapabilities(input: CreateTerminologyCapabilitiesInput) -> dict:
    """
    Create a new TerminologyCapabilities resource.
    
    Args:
        input: TerminologyCapabilities creation parameters
        
    Returns:
        Created TerminologyCapabilities resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("TerminologyCapabilities", data)


async def read_terminologycapabilities(id: str) -> dict:
    """
    Read TerminologyCapabilities resource by ID.
    
    Args:
        id: TerminologyCapabilities resource ID
        
    Returns:
        TerminologyCapabilities resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"TerminologyCapabilities/{id}")


async def update_terminologycapabilities(id: str, input: CreateTerminologyCapabilitiesInput) -> dict:
    """
    Update existing TerminologyCapabilities resource.
    
    Args:
        id: TerminologyCapabilities resource ID
        input: Updated TerminologyCapabilities parameters
        
    Returns:
        Updated TerminologyCapabilities resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"TerminologyCapabilities/{id}", data)


async def delete_terminologycapabilities(id: str) -> dict:
    """
    Delete TerminologyCapabilities resource by ID.
    
    Args:
        id: TerminologyCapabilities resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"TerminologyCapabilities/{id}")


async def search_terminologycapabilities(params: SearchTerminologyCapabilitiesInput) -> dict:
    """
    Search for TerminologyCapabilities resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of TerminologyCapabilities resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("TerminologyCapabilities", params=query_params)


# =============================================================================
# TESTREPORT OPERATIONS
# =============================================================================


async def create_testreport(input: CreateTestReportInput) -> dict:
    """
    Create a new TestReport resource.
    
    Args:
        input: TestReport creation parameters
        
    Returns:
        Created TestReport resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("TestReport", data)


async def read_testreport(id: str) -> dict:
    """
    Read TestReport resource by ID.
    
    Args:
        id: TestReport resource ID
        
    Returns:
        TestReport resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"TestReport/{id}")


async def update_testreport(id: str, input: CreateTestReportInput) -> dict:
    """
    Update existing TestReport resource.
    
    Args:
        id: TestReport resource ID
        input: Updated TestReport parameters
        
    Returns:
        Updated TestReport resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"TestReport/{id}", data)


async def delete_testreport(id: str) -> dict:
    """
    Delete TestReport resource by ID.
    
    Args:
        id: TestReport resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"TestReport/{id}")


async def search_testreport(params: SearchTestReportInput) -> dict:
    """
    Search for TestReport resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of TestReport resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("TestReport", params=query_params)


# =============================================================================
# TESTSCRIPT OPERATIONS
# =============================================================================


async def create_testscript(input: CreateTestScriptInput) -> dict:
    """
    Create a new TestScript resource.
    
    Args:
        input: TestScript creation parameters
        
    Returns:
        Created TestScript resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("TestScript", data)


async def read_testscript(id: str) -> dict:
    """
    Read TestScript resource by ID.
    
    Args:
        id: TestScript resource ID
        
    Returns:
        TestScript resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"TestScript/{id}")


async def update_testscript(id: str, input: CreateTestScriptInput) -> dict:
    """
    Update existing TestScript resource.
    
    Args:
        id: TestScript resource ID
        input: Updated TestScript parameters
        
    Returns:
        Updated TestScript resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"TestScript/{id}", data)


async def delete_testscript(id: str) -> dict:
    """
    Delete TestScript resource by ID.
    
    Args:
        id: TestScript resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"TestScript/{id}")


async def search_testscript(params: SearchTestScriptInput) -> dict:
    """
    Search for TestScript resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of TestScript resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("TestScript", params=query_params)


# =============================================================================
# VALUESET OPERATIONS
# =============================================================================


async def create_valueset(input: CreateValueSetInput) -> dict:
    """
    Create a new ValueSet resource.
    
    Args:
        input: ValueSet creation parameters
        
    Returns:
        Created ValueSet resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("ValueSet", data)


async def read_valueset(id: str) -> dict:
    """
    Read ValueSet resource by ID.
    
    Args:
        id: ValueSet resource ID
        
    Returns:
        ValueSet resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"ValueSet/{id}")


async def update_valueset(id: str, input: CreateValueSetInput) -> dict:
    """
    Update existing ValueSet resource.
    
    Args:
        id: ValueSet resource ID
        input: Updated ValueSet parameters
        
    Returns:
        Updated ValueSet resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"ValueSet/{id}", data)


async def delete_valueset(id: str) -> dict:
    """
    Delete ValueSet resource by ID.
    
    Args:
        id: ValueSet resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"ValueSet/{id}")


async def search_valueset(params: SearchValueSetInput) -> dict:
    """
    Search for ValueSet resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of ValueSet resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("ValueSet", params=query_params)


# =============================================================================
# VERIFICATIONRESULT OPERATIONS
# =============================================================================


async def create_verificationresult(input: CreateVerificationResultInput) -> dict:
    """
    Create a new VerificationResult resource.
    
    Args:
        input: VerificationResult creation parameters
        
    Returns:
        Created VerificationResult resource
        
    Raises:
        FHIRClientError: If creation fails
    """
    from ..fhir_client import fhir_post
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_post("VerificationResult", data)


async def read_verificationresult(id: str) -> dict:
    """
    Read VerificationResult resource by ID.
    
    Args:
        id: VerificationResult resource ID
        
    Returns:
        VerificationResult resource
        
    Raises:
        FHIRClientError: If resource not found or read fails
    """
    from ..fhir_client import fhir_get
    return await fhir_get(f"VerificationResult/{id}")


async def update_verificationresult(id: str, input: CreateVerificationResultInput) -> dict:
    """
    Update existing VerificationResult resource.
    
    Args:
        id: VerificationResult resource ID
        input: Updated VerificationResult parameters
        
    Returns:
        Updated VerificationResult resource
        
    Raises:
        FHIRClientError: If update fails
    """
    from ..fhir_client import fhir_put
    data = input.model_dump(by_alias=True, exclude_none=True)
    return await fhir_put(f"VerificationResult/{id}", data)


async def delete_verificationresult(id: str) -> dict:
    """
    Delete VerificationResult resource by ID.
    
    Args:
        id: VerificationResult resource ID
        
    Returns:
        Operation outcome
        
    Raises:
        FHIRClientError: If deletion fails
    """
    from ..fhir_client import fhir_delete
    return await fhir_delete(f"VerificationResult/{id}")


async def search_verificationresult(params: SearchVerificationResultInput) -> dict:
    """
    Search for VerificationResult resources.
    
    Args:
        params: Search parameters
        
    Returns:
        Bundle of VerificationResult resources
        
    Raises:
        FHIRClientError: If search fails
    """
    from ..fhir_client import fhir_get
    query_params = params.model_dump(by_alias=True, exclude_none=True)
    return await fhir_get("VerificationResult", params=query_params)



## (Removed duplicate __all__ definition at the end of the file)
    "update_account",
    "delete_account",
    "search_account",
    "create_activitydefinition",
    "read_activitydefinition",
    "update_activitydefinition",
    "delete_activitydefinition",
    "search_activitydefinition",
    "create_administrableproductdefinition",
    "read_administrableproductdefinition",
    "update_administrableproductdefinition",
    "delete_administrableproductdefinition",
    "search_administrableproductdefinition",
    "create_adverseevent",
    "read_adverseevent",
    "update_adverseevent",
    "delete_adverseevent",
    "search_adverseevent",
    "create_allergyintolerance",
    "read_allergyintolerance",
    "update_allergyintolerance",
    "delete_allergyintolerance",
    "search_allergyintolerance",
    "create_appointment",
    "read_appointment",
    "update_appointment",
    "delete_appointment",
    "search_appointment",
    "create_appointmentresponse",
    "read_appointmentresponse",
    "update_appointmentresponse",
    "delete_appointmentresponse",
    "search_appointmentresponse",
    "create_auditevent",
    "read_auditevent",
    "update_auditevent",
    "delete_auditevent",
    "search_auditevent",
    "create_basic",
    "read_basic",
    "update_basic",
    "delete_basic",
    "search_basic",
    "create_binary",
    "read_binary",
    "update_binary",
    "delete_binary",
    "search_binary",
    "create_biologicallyderivedproduct",
    "read_biologicallyderivedproduct",
    "update_biologicallyderivedproduct",
    "delete_biologicallyderivedproduct",
    "create_bodystructure",
    "read_bodystructure",
    "update_bodystructure",
    "delete_bodystructure",
    "search_bodystructure",
    "create_bundle",
    "read_bundle",
    "update_bundle",
    "delete_bundle",
    "search_bundle",
    "create_capabilitystatement",
    "read_capabilitystatement",
    "update_capabilitystatement",
    "delete_capabilitystatement",
    "search_capabilitystatement",
    "create_careplan",
    "read_careplan",
    "update_careplan",
    "delete_careplan",
    "search_careplan",
    "create_careteam",
    "read_careteam",
    "update_careteam",
    "delete_careteam",
    "search_careteam",
    "create_chargeitem",
    "read_chargeitem",
    "update_chargeitem",
    "delete_chargeitem",
    "search_chargeitem",
    "create_chargeitemdefinition",
    "read_chargeitemdefinition",
    "update_chargeitemdefinition",
    "delete_chargeitemdefinition",
    "search_chargeitemdefinition",
    "create_citation",
    "read_citation",
    "update_citation",
    "delete_citation",
    "search_citation",
    "create_claim",
    "read_claim",
    "update_claim",
    "delete_claim",
    "search_claim",
    "create_claimresponse",
    "read_claimresponse",
    "update_claimresponse",
    "delete_claimresponse",
    "search_claimresponse",
    "create_clinicalimpression",
    "read_clinicalimpression",
    "update_clinicalimpression",
    "delete_clinicalimpression",
    "search_clinicalimpression",
    "create_clinicalusedefinition",
    "read_clinicalusedefinition",
    "update_clinicalusedefinition",
    "delete_clinicalusedefinition",
    "search_clinicalusedefinition",
    "create_codesystem",
    "read_codesystem",
    "update_codesystem",
    "delete_codesystem",
    "search_codesystem",
    "create_communication",
    "read_communication",
    "update_communication",
    "delete_communication",
    "search_communication",
    "create_communicationrequest",
    "read_communicationrequest",
    "update_communicationrequest",
    "delete_communicationrequest",
    "search_communicationrequest",
    "create_compartmentdefinition",
    "read_compartmentdefinition",
    "update_compartmentdefinition",
    "delete_compartmentdefinition",
    "search_compartmentdefinition",
    "create_composition",
    "read_composition",
    "update_composition",
    "delete_composition",
    "search_composition",
    "create_conceptmap",
    "read_conceptmap",
    "update_conceptmap",
    "delete_conceptmap",
    "search_conceptmap",
    "create_condition",
    "read_condition",
    "update_condition",
    "delete_condition",
    "search_condition",
    "create_consent",
    "read_consent",
    "update_consent",
    "delete_consent",
    "search_consent",
    "create_contract",
    "read_contract",
    "update_contract",
    "delete_contract",
    "search_contract",
    "create_coverage",
    "read_coverage",
    "update_coverage",
    "delete_coverage",
    "search_coverage",
    "create_coverageeligibilityrequest",
    "read_coverageeligibilityrequest",
    "update_coverageeligibilityrequest",
    "delete_coverageeligibilityrequest",
    "search_coverageeligibilityrequest",
    "create_coverageeligibilityresponse",
    "read_coverageeligibilityresponse",
    "update_coverageeligibilityresponse",
    "delete_coverageeligibilityresponse",
    "search_coverageeligibilityresponse",
    "create_device",
    "read_device",
    "update_device",
    "delete_device",
    "search_device",
    "create_devicedefinition",
    "read_devicedefinition",
    "update_devicedefinition",
    "delete_devicedefinition",
    "search_devicedefinition",
    "create_devicemetric",
    "read_devicemetric",
    "update_devicemetric",
    "delete_devicemetric",
    "search_devicemetric",
    "create_devicerequest",
    "read_devicerequest",
    "update_devicerequest",
    "delete_devicerequest",
    "create_deviceusestatement",
    "read_deviceusestatement",
    "update_deviceusestatement",
    "delete_deviceusestatement",
    "search_deviceusestatement",
    "create_diagnosticreport",
    "read_diagnosticreport",
    "update_diagnosticreport",
    "delete_diagnosticreport",
    "search_diagnosticreport",
    "create_documentmanifest",
    "read_documentmanifest",
    "update_documentmanifest",
    "delete_documentmanifest",
    "search_documentmanifest",
    "create_documentreference",
    "read_documentreference",
    "update_documentreference",
    "delete_documentreference",
    "search_documentreference",
    "create_eligibilityrequest",
    "read_eligibilityrequest",
    "update_eligibilityrequest",
    "delete_eligibilityrequest",
    "search_eligibilityrequest",
    "create_eligibilityresponse",
    "read_eligibilityresponse",
    "update_eligibilityresponse",
    "delete_eligibilityresponse",
    "search_eligibilityresponse",
    "create_encounter",
    "read_encounter",
    "update_encounter",
    "delete_encounter",
    "search_encounter",
    "create_endpoint",
    "read_endpoint",
    "update_endpoint",
    "delete_endpoint",
    "search_endpoint",
    "create_enrollmentrequest",
    "read_enrollmentrequest",
    "update_enrollmentrequest",
    "delete_enrollmentrequest",
    "search_enrollmentrequest",
    "create_enrollmentresponse",
    "read_enrollmentresponse",
    "update_enrollmentresponse",
    "delete_enrollmentresponse",
    "search_enrollmentresponse",
    "create_eventdefinition",
    "read_eventdefinition",
    "update_eventdefinition",
    "delete_eventdefinition",
    "search_eventdefinition",
    "create_evidence",
    "read_evidence",
    "update_evidence",
    "delete_evidence",
    "search_evidence",
    "create_evidencereport",
    "read_evidencereport",
    "update_evidencereport",
    "delete_evidencereport",
    "search_evidencereport",
    "create_evidencevariable",
    "read_evidencevariable",
    "update_evidencevariable",
    "delete_evidencevariable",
    "search_evidencevariable",
    "create_examplescenario",
    "read_examplescenario",
    "update_examplescenario",
    "delete_examplescenario",
    "search_examplescenario",
    "create_explanationofbenefit",
    "read_explanationofbenefit",
    "update_explanationofbenefit",
    "delete_explanationofbenefit",
    "search_explanationofbenefit",
    "create_familymemberhistory",
    "read_familymemberhistory",
    "update_familymemberhistory",
    "delete_familymemberhistory",
    "search_familymemberhistory",
    "create_goal",
    "read_goal",
    "update_goal",
    "delete_goal",
    "search_goal",
    "create_graphdefinition",
    "read_graphdefinition",
    "update_graphdefinition",
    "delete_graphdefinition",
    "search_graphdefinition",
    "create_group",
    "read_group",
    "update_group",
    "delete_group",
    "search_group",
    "create_guidanceresponse",
    "read_guidanceresponse",
    "update_guidanceresponse",
    "delete_guidanceresponse",
    "search_guidanceresponse",
    "create_healthcareservice",
    "read_healthcareservice",
    "update_healthcareservice",
    "delete_healthcareservice",
    "search_healthcareservice",
    "create_imagingstudy",
    "read_imagingstudy",
    "update_imagingstudy",
    "delete_imagingstudy",
    "search_imagingstudy",
    "create_immunization",
    "read_immunization",
    "update_immunization",
    "delete_immunization",
    "search_immunization",
    "create_immunizationevaluation",
    "read_immunizationevaluation",
    "update_immunizationevaluation",
    "delete_immunizationevaluation",
    "search_immunizationevaluation",
    "create_immunizationrecommendation",
    "read_immunizationrecommendation",
    "update_immunizationrecommendation",
    "delete_immunizationrecommendation",
    "search_immunizationrecommendation",
    "create_implementationguide",
    "read_implementationguide",
    "update_implementationguide",
    "delete_implementationguide",
    "search_implementationguide",
    "create_ingredient",
    "read_ingredient",
    "update_ingredient",
    "delete_ingredient",
    "search_ingredient",
    "create_insuranceplan",
    "read_insuranceplan",
    "update_insuranceplan",
    "delete_insuranceplan",
    "search_insuranceplan",
    "create_invoice",
    "read_invoice",
    "update_invoice",
    "delete_invoice",
    "search_invoice",
    "create_library",
    "read_library",
    "update_library",
    "delete_library",
    "search_library",
    "create_linkage",
    "read_linkage",
    "update_linkage",
    "delete_linkage",
    "search_linkage",
    "create_location",
    "read_location",
    "update_location",
    "delete_location",
    "search_location",
    "create_manufactureditemdefinition",
    "read_manufactureditemdefinition",
    "update_manufactureditemdefinition",
    "delete_manufactureditemdefinition",
    "search_manufactureditemdefinition",
    "create_measure",
    "read_measure",
    "update_measure",
    "delete_measure",
    "search_measure",
    "create_measurereport",
    "read_measurereport",
    "update_measurereport",
    "delete_measurereport",
    "search_measurereport",
    "create_media",
    "read_media",
    "update_media",
    "delete_media",
    "search_media",
    "create_medication",
    "read_medication",
    "update_medication",
    "delete_medication",
    "create_medicationadministration",
    "read_medicationadministration",
    "update_medicationadministration",
    "delete_medicationadministration",
    "search_medicationadministration",
    "create_medicationdispense",
    "read_medicationdispense",
    "update_medicationdispense",
    "delete_medicationdispense",
    "search_medicationdispense",
    "create_medicationknowledge",
    "read_medicationknowledge",
    "update_medicationknowledge",
    "delete_medicationknowledge",
    "search_medicationknowledge",
    "create_medicationrequest",
    "read_medicationrequest",
    "update_medicationrequest",
    "delete_medicationrequest",
    "search_medicationrequest",
    "create_medicationstatement",
    "read_medicationstatement",
    "update_medicationstatement",
    "delete_medicationstatement",
    "search_medicationstatement",
    "create_medicinalproductdefinition",
    "read_medicinalproductdefinition",
    "update_medicinalproductdefinition",
    "delete_medicinalproductdefinition",
    "search_medicinalproductdefinition",
    "create_messagedefinition",
    "read_messagedefinition",
    "update_messagedefinition",
    "delete_messagedefinition",
    "search_messagedefinition",
    "create_messageheader",
    "read_messageheader",
    "update_messageheader",
    "delete_messageheader",
    "search_messageheader",
    "create_molecularsequence",
    "read_molecularsequence",
    "update_molecularsequence",
    "delete_molecularsequence",
    "search_molecularsequence",
    "create_namingsystem",
    "read_namingsystem",
    "update_namingsystem",
    "delete_namingsystem",
    "search_namingsystem",
    "create_nutritionorder",
    "read_nutritionorder",
    "update_nutritionorder",
    "delete_nutritionorder",
    "search_nutritionorder",
    "create_nutritionproduct",
    "read_nutritionproduct",
    "update_nutritionproduct",
    "delete_nutritionproduct",
    "search_nutritionproduct",
    "create_observation",
    "read_observation",
    "update_observation",
    "delete_observation",
    "search_observation",
    "create_observationdefinition",
    "read_observationdefinition",
    "update_observationdefinition",
    "delete_observationdefinition",
    "search_observationdefinition",
    "create_operationdefinition",
    "read_operationdefinition",
    "update_operationdefinition",
    "delete_operationdefinition",
    "search_operationdefinition",
    "create_operationoutcome",
    "read_operationoutcome",
    "update_operationoutcome",
    "delete_operationoutcome",
    "search_operationoutcome",
    "create_organization",
    "read_organization",
    "update_organization",
    "delete_organization",
    "search_organization",
    "create_packagedproductdefinition",
    "read_packagedproductdefinition",
    "update_packagedproductdefinition",
    "delete_packagedproductdefinition",
    "search_packagedproductdefinition",
    "create_parameter",
    "read_parameter",
    "update_parameter",
    "delete_parameter",
    "create_patient",
    "read_patient",
    "update_patient",
    "delete_patient",
    "search_patient",
    "create_paymentnotice",
    "read_paymentnotice",
    "update_paymentnotice",
    "delete_paymentnotice",
    "search_paymentnotice",
    "create_paymentreconciliation",
    "read_paymentreconciliation",
    "update_paymentreconciliation",
    "delete_paymentreconciliation",
    "search_paymentreconciliation",
    "create_person",
    "read_person",
    "update_person",
    "delete_person",
    "search_person",
    "create_plandefinition",
    "read_plandefinition",
    "update_plandefinition",
    "delete_plandefinition",
    "search_plandefinition",
    "create_practitioner",
    "read_practitioner",
    "update_practitioner",
    "delete_practitioner",
    "search_practitioner",
    "create_practitionerrole",
    "read_practitionerrole",
    "update_practitionerrole",
    "delete_practitionerrole",
    "search_practitionerrole",
    "create_procedure",
    "read_procedure",
    "update_procedure",
    "delete_procedure",
    "search_procedure",
    "create_provenance",
    "read_provenance",
    "update_provenance",
    "delete_provenance",
    "search_provenance",
    "create_questionnaire",
    "read_questionnaire",
    "update_questionnaire",
    "delete_questionnaire",
    "search_questionnaire",
    "create_questionnaireresponse",
    "read_questionnaireresponse",
    "update_questionnaireresponse",
    "delete_questionnaireresponse",
    "search_questionnaireresponse",
    "create_regulatedauthorization",
    "read_regulatedauthorization",
    "update_regulatedauthorization",
    "delete_regulatedauthorization",
    "search_regulatedauthorization",
    "create_relatedperson",
    "read_relatedperson",
    "update_relatedperson",
    "delete_relatedperson",
    "search_relatedperson",
    "create_researchdefinition",
    "read_researchdefinition",
    "update_researchdefinition",
    "delete_researchdefinition",
    "search_researchdefinition",
    "create_researchelementdefinition",
    "read_researchelementdefinition",
    "update_researchelementdefinition",
    "delete_researchelementdefinition",
    "search_researchelementdefinition",
    "create_researchstudy",
    "read_researchstudy",
    "update_researchstudy",
    "delete_researchstudy",
    "search_researchstudy",
    "create_researchsubject",
    "read_researchsubject",
    "update_researchsubject",
    "delete_researchsubject",
    "search_researchsubject",
    "create_riskassessment",
    "read_riskassessment",
    "update_riskassessment",
    "delete_riskassessment",
    "search_riskassessment",
    "create_schedule",
    "read_schedule",
    "update_schedule",
    "delete_schedule",
    "search_schedule",
    "create_searchparameter",
    "read_searchparameter",
    "update_searchparameter",
    "delete_searchparameter",
    "search_searchparameter",
    "create_servicerequest",
    "read_servicerequest",
    "update_servicerequest",
    "delete_servicerequest",
    "search_servicerequest",
    "create_slot",
    "read_slot",
    "update_slot",
    "delete_slot",
    "search_slot",
    "create_specimen",
    "read_specimen",
    "update_specimen",
    "delete_specimen",
    "search_specimen",
    "create_specimendefinition",
    "read_specimendefinition",
    "update_specimendefinition",
    "delete_specimendefinition",
    "search_specimendefinition",
    "create_structuredefinition",
    "read_structuredefinition",
    "update_structuredefinition",
    "delete_structuredefinition",
    "search_structuredefinition",
    "create_structuremap",
    "read_structuremap",
    "update_structuremap",
    "delete_structuremap",
    "search_structuremap",
    "create_subscription",
    "read_subscription",
    "update_subscription",
    "delete_subscription",
    "search_subscription",
    "create_subscriptionstatus",
    "read_subscriptionstatus",
    "update_subscriptionstatus",
    "delete_subscriptionstatus",
    "search_subscriptionstatus",
    "create_subscriptiontopic",
    "read_subscriptiontopic",
    "update_subscriptiontopic",
    "delete_subscriptiontopic",
    "search_subscriptiontopic",
    "create_substance",
    "read_substance",
    "update_substance",
    "delete_substance",
    "search_substance",
    "create_substancedefinition",
    "read_substancedefinition",
    "update_substancedefinition",
    "delete_substancedefinition",
    "search_substancedefinition",
    "create_substancenucleicacid",
    "read_substancenucleicacid",
    "update_substancenucleicacid",
    "delete_substancenucleicacid",
    "search_substancenucleicacid",
    "create_substancepolymer",
    "read_substancepolymer",
    "update_substancepolymer",
    "delete_substancepolymer",
    "search_substancepolymer",
    "create_substanceprotein",
    "read_substanceprotein",
    "update_substanceprotein",
    "delete_substanceprotein",
    "search_substanceprotein",
    "create_substancereferenceinformation",
    "read_substancereferenceinformation",
    "update_substancereferenceinformation",
    "delete_substancereferenceinformation",
    "search_substancereferenceinformation",
    "create_substancesourcematerial",
    "read_substancesourcematerial",
    "update_substancesourcematerial",
    "delete_substancesourcematerial",
    "search_substancesourcematerial",
    "create_supplyrequest",
    "read_supplyrequest",
    "update_supplyrequest",
    "delete_supplyrequest",
    "create_task",
    "read_task",
    "update_task",
    "delete_task",
    "search_task",
    "create_terminologycapabilities",
    "read_terminologycapabilities",
    "update_terminologycapabilities",
    "delete_terminologycapabilities",
    "search_terminologycapabilities",
    "create_testreport",
    "read_testreport",
    "update_testreport",
    "delete_testreport",
    "search_testreport",
    "create_testscript",
    "read_testscript",
    "update_testscript",
    "delete_testscript",
    "search_testscript",
    "create_valueset",
    "read_valueset",
    "update_valueset",
    "delete_valueset",
    "search_valueset",
    "create_verificationresult",
    "read_verificationresult",
