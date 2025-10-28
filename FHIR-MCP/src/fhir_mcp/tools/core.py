"""
Core FHIR operation utilities and resource operations.

This module provides:
1. Dynamic search model generation
2. Common FHIR resource operations (read, update, delete, history)
3. Terminology operations (ValueSet, CodeSystem with $expand, $lookup)
4. Bulk export and transaction support
"""

from typing import Dict, Any, List, Optional, Type
from pydantic import BaseModel, create_model, Field

from ..fhir_client import (
    fhir_get,
    fhir_post,
    fhir_put,
    fhir_delete,
    fhir_bulk_export,
    fhir_transaction
)
from ..schemas.fhir_schemas import (
    # Common Resource Operations
    ResourceIdInput,
    ResourceUpdateInput,
    ResourceHistoryInput,
    BulkExportInput,
    TransactionInput,
    
    # Clinical Resources
    CreateServiceRequestInput,
    SearchServiceRequestInput,
    CreateCarePlanInput,
    SearchCarePlanInput,
    CreateProcedureInput,
    SearchProcedureInput,
    CreateDiagnosticReportInput,
    SearchDiagnosticReportInput,
    CreateObservationInput,
    SearchObservationInput,
    CreateConditionInput,
    SearchConditionInput,
    CreateAllergyIntoleranceInput,
    SearchAllergyIntoleranceInput,
    CreateMedicationRequestInput,
    SearchMedicationRequestInput,
    CreateMedicationAdministrationInput,
    SearchMedicationAdministrationInput,
    CreateCompositionInput,
    SearchCompositionInput,
    CreateRiskAssessmentInput,
    SearchRiskAssessmentInput,
    
    # Medication Resources
    CreateMedicationDispenseInput,
    SearchMedicationDispenseInput,
    CreateMedicationStatementInput,
    SearchMedicationStatementInput,
    
    # Research Resources
    CreateEvidenceReportInput,
    SearchEvidenceReportInput,
    
    # Administrative Resources
    CreatePatientInput,
    SearchPatientInput,
    CreatePractitionerInput,
    SearchPractitionerInput,
    CreateOrganizationInput,
    SearchOrganizationInput,
    CreateLocationInput,
    SearchLocationInput,
    CreateEncounterInput,
    SearchEncounterInput,
    CreateScheduleInput,
    SearchScheduleInput,
    CreateSlotInput,
    SearchSlotInput,
    CreateAppointmentInput,
    SearchAppointmentInput,
    
    # Foundation Resources
    CreateBinaryInput,
    SearchBinaryInput,
    CreateDocumentReferenceInput,
    SearchDocumentReferenceInput,
    CreateQuestionnaireInput,
    SearchQuestionnaireInput,
    CreateQuestionnaireResponseInput,
    SearchQuestionnaireResponseInput,
    
    # Financial Resources
    CreateInvoiceInput,
    SearchInvoiceInput,
    CreateChargeItemInput,
    SearchChargeItemInput,
    
    # Terminology Operations
    CreateValueSetInput,
    SearchValueSetInput,
    CreateCodeSystemInput,
    SearchCodeSystemInput,
    CreateConceptMapInput,
    SearchConceptMapInput,
    ValueSetExpandInput,
    CodeSystemLookupInput,
    ValueSetValidateCodeInput,
    ConceptMapTranslateInput,
    CodeSystemSubsumesInput,
    BatchExpandInput,
    BatchValidateInput
)
from ..dynamic_schemas import DynamicFHIRValidator
from ..error_handling import FHIROperationError


class DynamicSearchModel:
    """Dynamically generate search parameter models for FHIR resources."""
    
    _cache = {}

    @classmethod
    def get_search_model(cls, resource_type: str) -> Type[BaseModel]:
        """Get or create a search model for the given resource type."""
        if resource_type not in cls._cache:
            # Generate the model
            search_params = DynamicFHIRValidator.get_search_parameters(resource_type)
            fields = {}
            for param in search_params:
                field_type = Optional[List[str]] if param.get("multiple") else Optional[str]
                fields[param["name"]] = (field_type, Field(None, description=param.get("description", "")))
            
            model = create_model(f"Search{resource_type}Parameters", **fields)
            cls._cache[resource_type] = model
        return cls._cache[resource_type]


# Common FHIR Resource Operations
async def read_resource(resource_type: str, id: str) -> Dict[str, Any]:
    """Read a specific FHIR resource by type and ID.
    
    Args:
        resource_type: The type of FHIR resource (e.g., Patient, Observation)
        id: The logical ID of the resource
        
    Returns:
        The FHIR resource as a dictionary
        
    Raises:
        FHIROperationError: If the resource cannot be found or other FHIR errors
    """
    try:
        return await fhir_get(f"{resource_type}/{id}")
    except Exception as e:
        raise FHIROperationError(f"Failed to read {resource_type}/{id}: {str(e)}")


async def update_resource(resource_type: str, id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update a specific FHIR resource.
    
    Args:
        resource_type: The type of FHIR resource to update
        id: The logical ID of the resource
        payload: The resource data to update
        
    Returns:
        The updated FHIR resource
        
    Raises:
        FHIROperationError: If validation fails or other FHIR errors
    """
    try:
        data = ResourceUpdateInput(resourceType=resource_type, id=id, **payload)
        resource = data.model_dump(exclude_none=True)
        return await fhir_put(f"{resource_type}/{id}", resource)
    except Exception as e:
        raise FHIROperationError(f"Failed to update {resource_type}/{id}: {str(e)}")


async def delete_resource(resource_type: str, id: str) -> None:
    """Delete a specific FHIR resource.
    
    Args:
        resource_type: The type of FHIR resource to delete
        id: The logical ID of the resource
        
    Raises:
        FHIROperationError: If the resource cannot be deleted or other FHIR errors
    """
    try:
        # Validate input
        ResourceIdInput(resourceType=resource_type, id=id)
        await fhir_delete(f"{resource_type}/{id}")
    except Exception as e:
        raise FHIROperationError(f"Failed to delete {resource_type}/{id}: {str(e)}")


async def read_resource_history(resource_type: str, id: str) -> Dict[str, Any]:
    """Get the version history of a FHIR resource.
    
    Args:
        resource_type: The type of FHIR resource
        id: The logical ID of the resource
        
    Returns:
        A Bundle containing the version history of the resource
        
    Raises:
        FHIROperationError: If the history cannot be retrieved or other FHIR errors
    """
    try:
        # Validate input
        ResourceHistoryInput(resourceType=resource_type, id=id)
        return await fhir_get(f"{resource_type}/{id}/_history")
    except Exception as e:
        raise FHIROperationError(f"Failed to get history for {resource_type}/{id}: {str(e)}")


async def bulk_export_resources(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Initiate a bulk export operation.
    
    Args:
        payload: The bulk export parameters including:
            - _outputFormat: ndjson
            - _type: Comma-delimited list of resource types
            - _since: Resources modified after this date
            - _elements: Comma-delimited list of elements to include
            
    Returns:
        Export operation status and links to downloadable files
        
    Raises:
        FHIROperationError: If the export fails or other FHIR errors
    """
    try:
        data = BulkExportInput(**payload)
        params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
        return await fhir_bulk_export(params)
    except Exception as e:
        raise FHIROperationError(f"Bulk export operation failed: {str(e)}")


async def execute_transaction(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a FHIR transaction bundle.
    
    Args:
        payload: A FHIR Bundle resource with type=transaction containing
                an array of entry objects with request details
                
    Returns:
        A transaction response Bundle with operation outcomes
        
    Raises:
        FHIROperationError: If transaction validation fails or other FHIR errors
    """
    try:
        data = TransactionInput(**payload)
        return await fhir_transaction(data.model_dump(exclude_none=True))
    except Exception as e:
        raise FHIROperationError(f"Transaction failed: {str(e)}")


# Terminology Operations - ValueSet
async def create_value_set(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new ValueSet resource."""
    data = CreateValueSetInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("ValueSet", resource)


async def search_value_sets(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Search for ValueSet resources.
    
    Parameters:
    - url: Canonical identifier for this value set
    - name: Computationally friendly name
    - title: Human-friendly name
    - version: Business version of the value set
    - status: draft | active | retired | unknown
    - publisher: Name of the publisher/steward
    - description: Text search in description
    - reference: References a code system or value set
    """
    data = SearchValueSetInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("ValueSet", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"valueSets": entries}


async def expand_value_set(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Expand a ValueSet resource to get its complete set of codes.
    
    Parameters:
    - url: ValueSet canonical URL to expand
    - valueSetVersion: Version of the ValueSet to expand
    - context: Context for the expansion
    - filter: Text filter for included concepts
    - date: Date for expansion context
    - offset: Offset for paging
    - count: Number of codes to return
    - includeDesignations: Include concept designations
    - activeOnly: Only include active concepts
    - excludeNested: Exclude nested codes
    - excludeNotForUI: Exclude codes not meant for user interface
    - excludePostCoordinated: Exclude post-coordinated codes
    """
    data = ValueSetExpandInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    
    # Handle both direct URL and ID-based expansions
    if "id" in payload:
        url = f"ValueSet/{payload['id']}/$expand"
    else:
        url = "ValueSet/$expand"
    
    return await fhir_get(url, params)


async def validate_code_in_value_set(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate if a code is in a ValueSet.
    
    Parameters:
    - url: ValueSet canonical URL
    - valueSetVersion: Version of the ValueSet
    - code: Code to validate
    - system: System the code belongs to
    - display: Display for the code (validated)
    - coding: Coding to validate
    - codeableConcept: CodeableConcept to validate
    """
    data = ValueSetValidateCodeInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    
    # Handle both direct URL and ID-based validation
    if "id" in payload:
        url = f"ValueSet/{payload['id']}/$validate-code"
    else:
        url = "ValueSet/$validate-code"
    
    return await fhir_get(url, params)


# Terminology Operations - CodeSystem
async def create_code_system(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new CodeSystem resource."""
    data = CreateCodeSystemInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("CodeSystem", resource)


async def search_code_systems(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Search for CodeSystem resources.
    
    Parameters:
    - url: Canonical identifier for this code system
    - name: Computationally friendly name
    - title: Human-friendly name
    - version: Business version of the code system
    - status: draft | active | retired | unknown
    - publisher: Name of the publisher/steward
    - description: Text search in description
    - content-mode: not-present | example | fragment | complete | supplement
    """
    data = SearchCodeSystemInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("CodeSystem", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"codeSystems": entries}


async def lookup_code(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Look up information about a code in a code system.
    
    Parameters:
    - code: The code to lookup
    - system: The system (URI) the code belongs to
    - version: The version of the system
    - coding: A full coding to lookup
    - date: The date for which the information should be returned
    - property: Properties to return (defaults to all)
    """
    data = CodeSystemLookupInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    
    # Handle both direct URL and ID-based lookups
    if "id" in payload:
        url = f"CodeSystem/{payload['id']}/$lookup"
    else:
        url = "CodeSystem/$lookup"
    
    return await fhir_get(url, params)


async def validate_code_in_code_system(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate a code in a code system.
    
    Parameters:
    - url: CodeSystem canonical URL
    - codeSystemVersion: Version of the CodeSystem
    - code: Code to validate
    - display: Display for the code (validated)
    """
    data = CodeSystemLookupInput(**payload)  # Reuse lookup input model
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    
    # Handle both direct URL and ID-based validation
    if "id" in payload:
        url = f"CodeSystem/{payload['id']}/$validate-code"
    else:
        url = "CodeSystem/$validate-code"
    
    return await fhir_get(url, params)


async def subsumes_code_check(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Check if one code subsumes another in a code system.
    
    Parameters:
    - codeA: Code that might subsume codeB
    - codeB: Code that might be subsumed by codeA
    - system: The system the codes belong to
    - version: The version of the system
    """
    data = CodeSystemSubsumesInput(**payload)
    params = data.model_dump(exclude_none=True)
    
    # Handle both direct URL and ID-based subsumes check
    if "id" in payload:
        url = f"CodeSystem/{payload['id']}/$subsumes"
    else:
        url = "CodeSystem/$subsumes"
    
    return await fhir_get(url, params)


# ConceptMap Operations
async def create_concept_map(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new ConceptMap resource."""
    data = CreateConceptMapInput(**payload)
    resource = data.model_dump(exclude_none=True)
    resource["resourceType"] = "ConceptMap"
    return await fhir_post("ConceptMap", resource)


async def search_concept_maps(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Search for ConceptMap resources.
    
    Parameters:
    - url: Canonical identifier for this concept map
    - name: Computationally friendly name
    - title: Human-friendly name
    - status: draft | active | retired | unknown
    - source: Source ValueSet/CodeSystem identifier
    - target: Target ValueSet/CodeSystem identifier
    """
    data = SearchConceptMapInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("ConceptMap", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"conceptMaps": entries}


async def translate_code(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Translate a code from one value set to another using a ConceptMap.
    
    Parameters:
    - url: ConceptMap canonical URL
    - code: Code to translate
    - system: System the code belongs to
    - version: Version of the system
    - source: Source ValueSet URL
    - target: Target ValueSet URL
    - coding: Coding to translate
    - codeableConcept: CodeableConcept to translate
    - reverse: If true, reverse the translation
    """
    data = ConceptMapTranslateInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    
    # Handle both direct URL and ID-based translation
    if "id" in payload:
        url = f"ConceptMap/{payload['id']}/$translate"
    else:
        url = "ConceptMap/$translate"
    
    return await fhir_get(url, params)


# Enhanced Batch Terminology Operations
async def batch_expand_value_sets(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Batch expand multiple ValueSets concurrently for better performance.
    
    Parameters:
    - expansions: List of expand parameter dictionaries
    
    Returns:
    - Dictionary mapping each expansion request to its result
    """
    try:
        data = BatchExpandInput(**payload)
        
        # Create tasks for concurrent execution
        import asyncio
        
        async def expand_single(expand_params: Dict[str, Any]) -> Dict[str, Any]:
            try:
                return await expand_value_set(expand_params)
            except Exception as e:
                return {"error": str(e), "params": expand_params}
        
        tasks = [expand_single(exp) for exp in data.expansions]
        results = await asyncio.gather(*tasks)
        
        return {
            "resourceType": "Bundle",
            "type": "batch-response",
            "entry": [{"resource": result} for result in results],
            "total": len(results)
        }
    except Exception as e:
        raise FHIROperationError(f"Batch expand failed: {str(e)}")


async def batch_validate_codes(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Batch validate multiple codes concurrently for better performance.
    
    Parameters:
    - validations: List of validate-code parameter dictionaries
    
    Returns:
    - List of validation results in the same order as input
    """
    try:
        data = BatchValidateInput(**payload)
        
        # Create tasks for concurrent execution
        import asyncio
        
        async def validate_single(validate_params: Dict[str, Any]) -> Dict[str, Any]:
            try:
                return await validate_code_in_value_set(validate_params)
            except Exception as e:
                return {
                    "resourceType": "Parameters",
                    "parameter": [
                        {"name": "result", "valueBoolean": False},
                        {"name": "message", "valueString": str(e)}
                    ]
                }
        
        tasks = [validate_single(val) for val in data.validations]
        results = await asyncio.gather(*tasks)
        
        return {
            "resourceType": "Bundle",
            "type": "batch-response",
            "entry": [{"resource": result} for result in results],
            "total": len(results)
        }
    except Exception as e:
        raise FHIROperationError(f"Batch validate failed: {str(e)}")


# Clinical Resource Operations
async def create_service_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new ServiceRequest resource."""
    data = CreateServiceRequestInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("ServiceRequest", resource)


async def search_service_requests(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ServiceRequest resources."""
    data = SearchServiceRequestInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("ServiceRequest", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"serviceRequests": entries}


async def update_service_request(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing ServiceRequest resource."""
    return await update_resource("ServiceRequest", id, payload)


async def delete_service_request(id: str) -> None:
    """Delete a ServiceRequest resource."""
    await delete_resource("ServiceRequest", id)



async def create_care_plan(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new CarePlan resource."""
    data = CreateCarePlanInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("CarePlan", resource)


async def search_care_plans(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for CarePlan resources."""
    data = SearchCarePlanInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("CarePlan", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"carePlans": entries}


async def update_care_plan(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing CarePlan resource."""
    return await update_resource("CarePlan", id, payload)


async def delete_care_plan(id: str) -> None:
    """Delete a CarePlan resource."""
    await delete_resource("CarePlan", id)


async def create_procedure(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Procedure resource."""
    data = CreateProcedureInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Procedure", resource)


async def search_procedures(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Procedure resources."""
    data = SearchProcedureInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Procedure", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"procedures": entries}


async def update_procedure(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Procedure resource."""
    return await update_resource("Procedure", id, payload)


async def delete_procedure(id: str) -> None:
    """Delete a Procedure resource."""
    await delete_resource("Procedure", id)


async def create_diagnostic_report(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new DiagnosticReport resource."""
    data = CreateDiagnosticReportInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("DiagnosticReport", resource)


async def search_diagnostic_reports(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for DiagnosticReport resources."""
    data = SearchDiagnosticReportInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("DiagnosticReport", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"diagnosticReports": entries}


async def update_diagnostic_report(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing DiagnosticReport resource."""
    return await update_resource("DiagnosticReport", id, payload)


async def delete_diagnostic_report(id: str) -> None:
    """Delete a DiagnosticReport resource."""
    await delete_resource("DiagnosticReport", id)


async def create_observation(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Observation resource."""
    data = CreateObservationInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Observation", resource)


async def search_observations(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Observation resources."""
    data = SearchObservationInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Observation", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"observations": entries}


async def update_observation(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Observation resource."""
    return await update_resource("Observation", id, payload)


async def delete_observation(id: str) -> None:
    """Delete an Observation resource."""
    await delete_resource("Observation", id)


async def create_condition(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Condition resource."""
    data = CreateConditionInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Condition", resource)


async def search_conditions(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Condition resources."""
    data = SearchConditionInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Condition", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"conditions": entries}


async def update_condition(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Condition resource."""
    return await update_resource("Condition", id, payload)


async def delete_condition(id: str) -> None:
    """Delete a Condition resource."""
    await delete_resource("Condition", id)


async def create_allergy_intolerance(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new AllergyIntolerance resource."""
    data = CreateAllergyIntoleranceInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("AllergyIntolerance", resource)


async def search_allergy_intolerances(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for AllergyIntolerance resources."""
    data = SearchAllergyIntoleranceInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("AllergyIntolerance", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"allergyIntolerances": entries}


async def update_allergy_intolerance(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing AllergyIntolerance resource."""
    return await update_resource("AllergyIntolerance", id, payload)


async def delete_allergy_intolerance(id: str) -> None:
    """Delete an AllergyIntolerance resource."""
    await delete_resource("AllergyIntolerance", id)


async def create_medication_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new MedicationRequest resource."""
    data = CreateMedicationRequestInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("MedicationRequest", resource)


async def search_medication_requests(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for MedicationRequest resources."""
    data = SearchMedicationRequestInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("MedicationRequest", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"medicationRequests": entries}


async def update_medication_request(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing MedicationRequest resource."""
    return await update_resource("MedicationRequest", id, payload)


async def delete_medication_request(id: str) -> None:
    """Delete a MedicationRequest resource."""
    await delete_resource("MedicationRequest", id)


async def create_medication_administration(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new MedicationAdministration resource."""
    data = CreateMedicationAdministrationInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("MedicationAdministration", resource)


async def search_medication_administrations(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for MedicationAdministration resources."""
    data = SearchMedicationAdministrationInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("MedicationAdministration", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"medicationAdministrations": entries}


async def update_medication_administration(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing MedicationAdministration resource."""
    return await update_resource("MedicationAdministration", id, payload)


async def delete_medication_administration(id: str) -> None:
    """Delete a MedicationAdministration resource."""
    await delete_resource("MedicationAdministration", id)


# Administrative Resource Operations
async def create_patient(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Patient resource."""
    data = CreatePatientInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Patient", resource)


async def search_patients(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Patient resources."""
    data = SearchPatientInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Patient", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"patients": entries}


async def update_patient(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Patient resource."""
    return await update_resource("Patient", id, payload)


async def delete_patient(id: str) -> None:
    """Delete a Patient resource."""
    await delete_resource("Patient", id)


async def create_practitioner(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Practitioner resource."""
    data = CreatePractitionerInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Practitioner", resource)


async def search_practitioners(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Practitioner resources."""
    data = SearchPractitionerInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Practitioner", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"practitioners": entries}


async def update_practitioner(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Practitioner resource."""
    return await update_resource("Practitioner", id, payload)


async def delete_practitioner(id: str) -> None:
    """Delete a Practitioner resource."""
    await delete_resource("Practitioner", id)


async def create_organization(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Organization resource."""
    data = CreateOrganizationInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Organization", resource)


async def search_organizations(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Organization resources."""
    data = SearchOrganizationInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Organization", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"organizations": entries}


async def update_organization(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Organization resource."""
    return await update_resource("Organization", id, payload)


async def delete_organization(id: str) -> None:
    """Delete an Organization resource."""
    await delete_resource("Organization", id)


async def create_location(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Location resource."""
    data = CreateLocationInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Location", resource)


async def search_locations(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Location resources."""
    data = SearchLocationInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Location", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"locations": entries}


async def update_location(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Location resource."""
    return await update_resource("Location", id, payload)


async def delete_location(id: str) -> None:
    """Delete a Location resource."""
    await delete_resource("Location", id)


async def create_encounter(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Encounter resource.
    
    Args:
        payload: Dictionary containing the Encounter resource data including:
            - status: The status of the encounter (required)
            - class: Classification of the encounter (required)
            - patient: Reference to the patient (required)
            - serviceType: Specific type of service
            - priority: Urgency level
            - period: The start and end time of the encounter
            
    Returns:
        The created Encounter resource
        
    Raises:
        FHIROperationError: If validation fails or the encounter cannot be created
        ValueError: If required fields are missing
    """
    try:
        data = CreateEncounterInput(**payload)
        resource = data.model_dump(exclude_none=True)
        return await fhir_post("Encounter", resource)
    except Exception as e:
        raise FHIROperationError(f"Failed to create Encounter: {str(e)}")


async def search_encounters(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Encounter resources.
    
    Args:
        payload: Dictionary containing search parameters including:
            - date: A date within the period of the encounter
            - patient: The patient present at the encounter
            - practitioner: The practitioner participating in the encounter
            - status: The status of the encounter
            - class: The classification of the encounter
            - type: The specific type of encounter
            - location: The location where encounter takes place
            
    Returns:
        Dictionary containing list of matching Encounter resources
        
    Raises:
        FHIROperationError: If the search operation fails
    """
    try:
        data = SearchEncounterInput(**payload)
        params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
        bundle = await fhir_get("Encounter", params)
        entries = [e.get("resource") for e in bundle.get("entry", [])]
        return {"encounters": entries}
    except Exception as e:
        raise FHIROperationError(f"Failed to search Encounters: {str(e)}")


async def update_encounter(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Encounter resource.
    
    Args:
        id: The logical ID of the Encounter to update
        payload: Dictionary containing the updated Encounter data
            Must include fields like status, class, patient as needed
            
    Returns:
        The updated Encounter resource
        
    Raises:
        FHIROperationError: If the encounter cannot be updated or is not found
        ValueError: If payload validation fails
    """
    try:
        return await update_resource("Encounter", id, payload)
    except Exception as e:
        raise FHIROperationError(f"Failed to update Encounter/{id}: {str(e)}")


async def delete_encounter(id: str) -> None:
    """Delete an Encounter resource.
    
    Args:
        id: The logical ID of the Encounter to delete
        
    Raises:
        FHIROperationError: If the encounter cannot be deleted or is not found
    """
    try:
        await delete_resource("Encounter", id)
    except Exception as e:
        raise FHIROperationError(f"Failed to delete Encounter/{id}: {str(e)}")


async def create_schedule(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Schedule resource.
    
    Args:
        payload: Dictionary containing the Schedule resource data including:
            - actor: Reference to the resource providing the schedule (required)
            - serviceType: The specific service being scheduled
            - specialty: The specialty of services being scheduled
            - planningHorizon: The period of time the schedule covers
            
    Returns:
        The created Schedule resource
        
    Raises:
        FHIROperationError: If validation fails or schedule creation fails
        ValueError: If required fields are missing
    """
    try:
        data = CreateScheduleInput(**payload)
        resource = data.model_dump(exclude_none=True)
        return await fhir_post("Schedule", resource)
    except Exception as e:
        raise FHIROperationError(f"Failed to create Schedule: {str(e)}")


async def search_schedules(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Schedule resources.
    
    Args:
        payload: Dictionary containing search parameters including:
            - actor: The resource providing the schedule
            - date: The period of time being scheduled
            - identifier: External identifiers for the schedule
            - serviceType: The specific service being scheduled
            - specialty: The specialty of services 
            - active: Whether the schedule is currently active
            
    Returns:
        Dictionary containing list of matching Schedule resources
        
    Raises:
        FHIROperationError: If the search operation fails
    """
    try:
        data = SearchScheduleInput(**payload)
        params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
        bundle = await fhir_get("Schedule", params)
        entries = [e.get("resource") for e in bundle.get("entry", [])]
        return {"schedules": entries}
    except Exception as e:
        raise FHIROperationError(f"Failed to search Schedules: {str(e)}")


async def update_schedule(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Schedule resource.
    
    Args:
        id: The logical ID of the Schedule to update
        payload: Dictionary containing the updated Schedule data
            Must include fields like actor, serviceType as needed
            
    Returns:
        The updated Schedule resource
        
    Raises:
        FHIROperationError: If the schedule cannot be updated or is not found
        ValueError: If payload validation fails
    """
    try:
        return await update_resource("Schedule", id, payload)
    except Exception as e:
        raise FHIROperationError(f"Failed to update Schedule/{id}: {str(e)}")


async def delete_schedule(id: str) -> None:
    """Delete a Schedule resource.
    
    Args:
        id: The logical ID of the Schedule to delete
        
    Raises:
        FHIROperationError: If the schedule cannot be deleted or is not found
    """
    try:
        await delete_resource("Schedule", id)
    except Exception as e:
        raise FHIROperationError(f"Failed to delete Schedule/{id}: {str(e)}")


async def create_slot(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Slot resource.
    
    Args:
        payload: Dictionary containing the Slot resource data including:
            - schedule: Reference to Schedule resource (required)
            - status: The free/busy status of the slot (required)
            - start: Date/Time that the slot is to begin (required)
            - end: Date/Time that the slot is to conclude (required)
            - specialty: The specialty of services available in this slot
            - serviceType: The specific service offered in this slot
            
    Returns:
        The created Slot resource
        
    Raises:
        FHIROperationError: If validation fails or slot creation fails
        ValueError: If required fields are missing
    """
    try:
        data = CreateSlotInput(**payload)
        resource = data.model_dump(exclude_none=True)
        return await fhir_post("Slot", resource)
    except Exception as e:
        raise FHIROperationError(f"Failed to create Slot: {str(e)}")


async def search_slots(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Slot resources.
    
    Args:
        payload: Dictionary containing search parameters including:
            - schedule: The Schedule resource that this slot defines an interval of
            - start: Slots that start at or after the given time
            - end: Slots that end at or before the given time
            - status: The free/busy status of the slot (free, busy, blocked)
            - specialty: The specialty that this slot is being provided for
            - serviceType: The specific service that is being provided
            
    Returns:
        Dictionary containing list of matching Slot resources
        
    Raises:
        FHIROperationError: If the search operation fails
    """
    try:
        data = SearchSlotInput(**payload)
        params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
        bundle = await fhir_get("Slot", params)
        entries = [e.get("resource") for e in bundle.get("entry", [])]
        return {"slots": entries}
    except Exception as e:
        raise FHIROperationError(f"Failed to search Slots: {str(e)}")


async def update_slot(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Slot resource.
    
    Args:
        id: The logical ID of the Slot to update
        payload: Dictionary containing the updated Slot data
            Must include fields like schedule, status, start, end as needed
            
    Returns:
        The updated Slot resource
        
    Raises:
        FHIROperationError: If the slot cannot be updated or is not found
        ValueError: If payload validation fails
    """
    try:
        return await update_resource("Slot", id, payload)
    except Exception as e:
        raise FHIROperationError(f"Failed to update Slot/{id}: {str(e)}")


async def delete_slot(id: str) -> None:
    """Delete a Slot resource.
    
    Args:
        id: The logical ID of the Slot to delete
        
    Raises:
        FHIROperationError: If the slot cannot be deleted or is not found
    """
    try:
        await delete_resource("Slot", id)
    except Exception as e:
        raise FHIROperationError(f"Failed to delete Slot/{id}: {str(e)}")


async def create_appointment(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Appointment resource.
    
    Args:
        payload: Dictionary containing the Appointment resource data including:
            - status: The overall status of the appointment (required)
            - participant: The people involved in the appointment (required)
            - slot: The slot(s) that this appointment is filling
            - start: When appointment is to take place
            - end: When appointment is to conclude
            - specialty: The specialty of services being scheduled
            - serviceType: The specific service being scheduled
            - reasonCode: Coded reason for the appointment
            - priority: The priority of the appointment
            
    Returns:
        The created Appointment resource
        
    Raises:
        FHIROperationError: If validation fails or appointment creation fails
        ValueError: If required fields are missing
    """
    try:
        data = CreateAppointmentInput(**payload)
        resource = data.model_dump(exclude_none=True)
        return await fhir_post("Appointment", resource)
    except Exception as e:
        raise FHIROperationError(f"Failed to create Appointment: {str(e)}")


async def search_appointments(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Appointment resources.
    
    Args:
        payload: Dictionary containing search parameters including:
            - date: A date within the range of start/end
            - participant: Any one of the individuals participating in the appointment
            - patient: The patient participating in the appointment
            - practitioner: The practitioner participating in the appointment
            - status: The overall status of the appointment
            - slot: The slot that this appointment is filling
            - specialty: The specialty of services being scheduled
            - serviceType: The specific service being scheduled
            
    Returns:
        Dictionary containing list of matching Appointment resources
        
    Raises:
        FHIROperationError: If the search operation fails
    """
    try:
        data = SearchAppointmentInput(**payload)
        params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
        bundle = await fhir_get("Appointment", params)
        entries = [e.get("resource") for e in bundle.get("entry", [])]
        return {"appointments": entries}
    except Exception as e:
        raise FHIROperationError(f"Failed to search Appointments: {str(e)}")


async def update_appointment(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Appointment resource.
    
    Args:
        id: The logical ID of the Appointment to update
        payload: Dictionary containing the updated Appointment data
            Must include fields like status, participant as needed
            
    Returns:
        The updated Appointment resource
        
    Raises:
        FHIROperationError: If the appointment cannot be updated or is not found
        ValueError: If payload validation fails
    """
    try:
        return await update_resource("Appointment", id, payload)
    except Exception as e:
        raise FHIROperationError(f"Failed to update Appointment/{id}: {str(e)}")


async def delete_appointment(id: str) -> None:
    """Delete an Appointment resource.
    
    Args:
        id: The logical ID of the Appointment to delete
        
    Raises:
        FHIROperationError: If the appointment cannot be deleted or is not found
    """
    try:
        await delete_resource("Appointment", id)
    except Exception as e:
        raise FHIROperationError(f"Failed to delete Appointment/{id}: {str(e)}")


# Foundation Resource Operations
async def create_binary(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Binary resource."""
    data = CreateBinaryInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Binary", resource)


async def search_binaries(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Binary resources."""
    data = SearchBinaryInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Binary", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"binaries": entries}


async def update_binary(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Binary resource."""
    return await update_resource("Binary", id, payload)


async def delete_binary(id: str) -> None:
    """Delete a Binary resource."""
    await delete_resource("Binary", id)


async def create_document_reference(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new DocumentReference resource."""
    data = CreateDocumentReferenceInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("DocumentReference", resource)


async def search_document_references(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for DocumentReference resources."""
    data = SearchDocumentReferenceInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("DocumentReference", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"documentReferences": entries}


async def update_document_reference(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing DocumentReference resource."""
    return await update_resource("DocumentReference", id, payload)


async def delete_document_reference(id: str) -> None:
    """Delete a DocumentReference resource."""
    await delete_resource("DocumentReference", id)


async def create_questionnaire(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Questionnaire resource."""
    data = CreateQuestionnaireInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Questionnaire", resource)


async def search_questionnaires(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Questionnaire resources."""
    data = SearchQuestionnaireInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Questionnaire", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"questionnaires": entries}


async def update_questionnaire(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Questionnaire resource."""
    return await update_resource("Questionnaire", id, payload)


async def delete_questionnaire(id: str) -> None:
    """Delete a Questionnaire resource."""
    await delete_resource("Questionnaire", id)


async def create_questionnaire_response(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new QuestionnaireResponse resource."""
    data = CreateQuestionnaireResponseInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("QuestionnaireResponse", resource)


async def search_questionnaire_responses(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for QuestionnaireResponse resources."""
    data = SearchQuestionnaireResponseInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("QuestionnaireResponse", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"questionnaireResponses": entries}


async def update_questionnaire_response(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing QuestionnaireResponse resource."""
    return await update_resource("QuestionnaireResponse", id, payload)


async def delete_questionnaire_response(id: str) -> None:
    """Delete a QuestionnaireResponse resource."""
    await delete_resource("QuestionnaireResponse", id)


# Composition Operations
async def create_composition(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Composition resource for clinical document composition."""
    data = CreateCompositionInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Composition", resource)


async def search_compositions(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Composition resources."""
    data = SearchCompositionInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Composition", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"compositions": entries}


async def read_composition(id: str) -> Dict[str, Any]:
    """Read a Composition resource by ID."""
    return await read_resource("Composition", id)


async def update_composition(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Composition resource."""
    return await update_resource("Composition", id, payload)


async def delete_composition(id: str) -> None:
    """Delete a Composition resource."""
    await delete_resource("Composition", id)


# MedicationDispense Operations
async def create_medication_dispense(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new MedicationDispense resource for dispensing events."""
    data = CreateMedicationDispenseInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("MedicationDispense", resource)


async def search_medication_dispenses(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for MedicationDispense resources."""
    data = SearchMedicationDispenseInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("MedicationDispense", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"medicationDispenses": entries}


async def read_medication_dispense(id: str) -> Dict[str, Any]:
    """Read a MedicationDispense resource by ID."""
    return await read_resource("MedicationDispense", id)


async def update_medication_dispense(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing MedicationDispense resource."""
    return await update_resource("MedicationDispense", id, payload)


async def delete_medication_dispense(id: str) -> None:
    """Delete a MedicationDispense resource."""
    await delete_resource("MedicationDispense", id)


# MedicationStatement Operations
async def create_medication_statement(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new MedicationStatement resource for patient medication usage."""
    data = CreateMedicationStatementInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("MedicationStatement", resource)


async def search_medication_statements(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for MedicationStatement resources."""
    data = SearchMedicationStatementInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("MedicationStatement", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"medicationStatements": entries}


async def read_medication_statement(id: str) -> Dict[str, Any]:
    """Read a MedicationStatement resource by ID."""
    return await read_resource("MedicationStatement", id)


async def update_medication_statement(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing MedicationStatement resource."""
    return await update_resource("MedicationStatement", id, payload)


async def delete_medication_statement(id: str) -> None:
    """Delete a MedicationStatement resource."""
    await delete_resource("MedicationStatement", id)


# EvidenceReport Operations
async def create_evidence_report(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new EvidenceReport resource for clinical evidence and research."""
    data = CreateEvidenceReportInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("EvidenceReport", resource)


async def search_evidence_reports(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for EvidenceReport resources."""
    data = SearchEvidenceReportInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("EvidenceReport", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"evidenceReports": entries}


async def read_evidence_report(id: str) -> Dict[str, Any]:
    """Read an EvidenceReport resource by ID."""
    return await read_resource("EvidenceReport", id)


async def update_evidence_report(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing EvidenceReport resource."""
    return await update_resource("EvidenceReport", id, payload)


async def delete_evidence_report(id: str) -> None:
    """Delete an EvidenceReport resource."""
    await delete_resource("EvidenceReport", id)


# RiskAssessment Operations
async def create_risk_assessment(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new RiskAssessment resource for predicted outcomes and risks."""
    data = CreateRiskAssessmentInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("RiskAssessment", resource)


async def search_risk_assessments(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for RiskAssessment resources."""
    data = SearchRiskAssessmentInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("RiskAssessment", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"riskAssessments": entries}


async def read_risk_assessment(id: str) -> Dict[str, Any]:
    """Read a RiskAssessment resource by ID."""
    return await read_resource("RiskAssessment", id)


async def update_risk_assessment(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing RiskAssessment resource."""
    return await update_resource("RiskAssessment", id, payload)


async def delete_risk_assessment(id: str) -> None:
    """Delete a RiskAssessment resource."""
    await delete_resource("RiskAssessment", id)


# Invoice Operations
async def create_invoice(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Invoice resource for billing."""
    data = CreateInvoiceInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Invoice", resource)


async def search_invoices(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Invoice resources."""
    data = SearchInvoiceInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Invoice", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"invoices": entries}


async def read_invoice(id: str) -> Dict[str, Any]:
    """Read an Invoice resource by ID."""
    return await read_resource("Invoice", id)


async def update_invoice(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Invoice resource."""
    return await update_resource("Invoice", id, payload)


async def delete_invoice(id: str) -> None:
    """Delete an Invoice resource."""
    await delete_resource("Invoice", id)


# ChargeItem Operations
async def create_charge_item(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new ChargeItem resource for individual charges."""
    data = CreateChargeItemInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("ChargeItem", resource)


async def search_charge_items(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ChargeItem resources."""
    data = SearchChargeItemInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("ChargeItem", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"chargeItems": entries}


async def read_charge_item(id: str) -> Dict[str, Any]:
    """Read a ChargeItem resource by ID."""
    return await read_resource("ChargeItem", id)


async def update_charge_item(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing ChargeItem resource."""
    return await update_resource("ChargeItem", id, payload)


async def delete_charge_item(id: str) -> None:
    """Delete a ChargeItem resource."""
    await delete_resource("ChargeItem", id)

