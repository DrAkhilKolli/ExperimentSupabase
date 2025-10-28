"""
GraphQL Mutations for FHIR Resources.

This module provides comprehensive mutation operations for all FHIR resources:
- Create: Create new resources
- Update: Update existing resources
- Delete: Delete resources
- Patch: Partial updates using JSON Patch
- Batch: Batch operations for multiple resources

Supports all major FHIR resource types with full validation.
"""

import strawberry
from typing import Optional, List, Dict, Any
from strawberry.types import Info

from .fhir_client import FHIRClient
from .error_handling import FHIROperationError
from .graphql_schema import (
    Patient, Practitioner, Organization, Observation, Condition,
    MedicationRequest, Encounter, AllergyIntolerance, JSON,
    parse_resource_to_type, get_fhir_client
)

# Import subscription event publishers
try:
    from .graphql_subscriptions import (
        publish_resource_created,
        publish_resource_updated,
        publish_resource_deleted,
        publish_notification
    )
    has_subscriptions = True
except ImportError:
    has_subscriptions = False
    # Dummy functions if subscriptions not available
    async def publish_resource_created(*args, **kwargs): pass
    async def publish_resource_updated(*args, **kwargs): pass
    async def publish_resource_deleted(*args, **kwargs): pass
    async def publish_notification(*args, **kwargs): pass


# === Input Types for Mutations ===

@strawberry.input
class ResourceInput:
    """Generic input for any FHIR resource."""
    resourceType: str
    id: Optional[str] = None
    data: JSON


@strawberry.input
class PatientInput:
    """Input type for Patient resource."""
    id: Optional[str] = None
    identifier: Optional[JSON] = None
    active: Optional[bool] = None
    name: Optional[JSON] = None
    telecom: Optional[JSON] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    deceased: Optional[JSON] = None
    address: Optional[JSON] = None
    maritalStatus: Optional[JSON] = None
    contact: Optional[JSON] = None
    communication: Optional[JSON] = None
    generalPractitioner: Optional[JSON] = None
    managingOrganization: Optional[JSON] = None
    meta: Optional[JSON] = None


@strawberry.input
class PractitionerInput:
    """Input type for Practitioner resource."""
    id: Optional[str] = None
    identifier: Optional[JSON] = None
    active: Optional[bool] = None
    name: Optional[JSON] = None
    telecom: Optional[JSON] = None
    address: Optional[JSON] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    qualification: Optional[JSON] = None
    meta: Optional[JSON] = None


@strawberry.input
class OrganizationInput:
    """Input type for Organization resource."""
    id: Optional[str] = None
    identifier: Optional[JSON] = None
    active: Optional[bool] = None
    type: Optional[JSON] = None
    name: Optional[str] = None
    alias: Optional[JSON] = None
    telecom: Optional[JSON] = None
    address: Optional[JSON] = None
    partOf: Optional[JSON] = None
    contact: Optional[JSON] = None
    meta: Optional[JSON] = None


@strawberry.input
class ObservationInput:
    """Input type for Observation resource."""
    id: Optional[str] = None
    identifier: Optional[JSON] = None
    status: str
    category: Optional[JSON] = None
    code: JSON
    subject: Optional[JSON] = None
    encounter: Optional[JSON] = None
    effectiveDateTime: Optional[str] = None
    effectivePeriod: Optional[JSON] = None
    issued: Optional[str] = None
    performer: Optional[JSON] = None
    value: Optional[JSON] = None
    interpretation: Optional[JSON] = None
    note: Optional[JSON] = None
    meta: Optional[JSON] = None


@strawberry.input
class ConditionInput:
    """Input type for Condition resource."""
    id: Optional[str] = None
    identifier: Optional[JSON] = None
    clinicalStatus: Optional[JSON] = None
    verificationStatus: Optional[JSON] = None
    category: Optional[JSON] = None
    severity: Optional[JSON] = None
    code: Optional[JSON] = None
    bodySite: Optional[JSON] = None
    subject: JSON
    encounter: Optional[JSON] = None
    onsetDateTime: Optional[str] = None
    onsetPeriod: Optional[JSON] = None
    recordedDate: Optional[str] = None
    meta: Optional[JSON] = None


@strawberry.input
class MedicationRequestInput:
    """Input type for MedicationRequest resource."""
    id: Optional[str] = None
    identifier: Optional[JSON] = None
    status: str
    intent: str
    category: Optional[JSON] = None
    priority: Optional[str] = None
    medication: Optional[JSON] = None
    subject: JSON
    encounter: Optional[JSON] = None
    authoredOn: Optional[str] = None
    requester: Optional[JSON] = None
    dosageInstruction: Optional[JSON] = None
    dispenseRequest: Optional[JSON] = None
    meta: Optional[JSON] = None


@strawberry.input
class EncounterInput:
    """Input type for Encounter resource."""
    id: Optional[str] = None
    identifier: Optional[JSON] = None
    status: str
    statusHistory: Optional[JSON] = None
    class_field: Optional[JSON] = None
    type: Optional[JSON] = None
    serviceType: Optional[JSON] = None
    priority: Optional[JSON] = None
    subject: Optional[JSON] = None
    participant: Optional[JSON] = None
    period: Optional[JSON] = None
    reasonCode: Optional[JSON] = None
    location: Optional[JSON] = None
    meta: Optional[JSON] = None


@strawberry.input
class AllergyIntoleranceInput:
    """Input type for AllergyIntolerance resource."""
    id: Optional[str] = None
    identifier: Optional[JSON] = None
    clinicalStatus: Optional[JSON] = None
    verificationStatus: Optional[JSON] = None
    type: Optional[str] = None
    category: Optional[JSON] = None
    criticality: Optional[str] = None
    code: Optional[JSON] = None
    patient: JSON
    encounter: Optional[JSON] = None
    recordedDate: Optional[str] = None
    reaction: Optional[JSON] = None
    meta: Optional[JSON] = None


@strawberry.input
class JSONPatchInput:
    """JSON Patch operation input."""
    op: str  # "add", "remove", "replace", "move", "copy", "test"
    path: str
    value: Optional[JSON] = None
    from_path: Optional[str] = strawberry.field(name="from", default=None)


@strawberry.input
class BatchOperationInput:
    """Input for batch operations."""
    method: str  # "POST", "PUT", "PATCH", "DELETE"
    url: str
    resource: Optional[JSON] = None


# === Response Types ===

@strawberry.type
class MutationResponse:
    """Generic mutation response."""
    success: bool
    message: str
    resourceType: Optional[str] = None
    resourceId: Optional[str] = None
    resource: Optional[JSON] = None


@strawberry.type
class DeleteResponse:
    """Response for delete operations."""
    success: bool
    message: str
    resourceType: str
    resourceId: str


@strawberry.type
class BatchResponse:
    """Response for batch operations."""
    success: bool
    message: str
    results: List[JSON]
    totalCount: int
    successCount: int
    failureCount: int


# === Helper Functions ===

def input_to_resource_dict(input_obj: Any, resource_type: str) -> Dict[str, Any]:
    """Convert input object to FHIR resource dictionary."""
    resource = {"resourceType": resource_type}
    
    # Convert Strawberry input to dict
    if hasattr(input_obj, "__dict__"):
        input_dict = {
            k: v for k, v in input_obj.__dict__.items() 
            if v is not None and not k.startswith("_")
        }
    else:
        input_dict = input_obj
    
    # Handle special fields
    if "class_field" in input_dict:
        input_dict["class"] = input_dict.pop("class_field")
    
    # Merge with resource
    resource.update(input_dict)
    
    return resource


# === Mutation Root ===

@strawberry.type
class Mutation:
    """Root GraphQL mutation type."""
    
    # ========== Patient Mutations ==========
    
    @strawberry.mutation
    async def createPatient(
        self,
        info: Info,
        input: PatientInput
    ) -> Patient:
        """Create a new Patient resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Patient")
            created = await client.create("Patient", resource_dict)
            
            # Publish event for subscriptions
            await publish_resource_created("Patient", created["id"], created)
            
            return parse_resource_to_type(created, "Patient")
        except Exception as e:
            raise FHIROperationError(f"Failed to create patient: {str(e)}")
    
    @strawberry.mutation
    async def updatePatient(
        self,
        info: Info,
        id: str,
        input: PatientInput
    ) -> Patient:
        """Update an existing Patient resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Patient")
            resource_dict["id"] = id
            updated = await client.update("Patient", id, resource_dict)
            
            # Publish event for subscriptions
            await publish_resource_updated("Patient", id, updated)
            
            return parse_resource_to_type(updated, "Patient")
        except Exception as e:
            raise FHIROperationError(f"Failed to update patient: {str(e)}")
    
    @strawberry.mutation
    async def deletePatient(
        self,
        info: Info,
        id: str
    ) -> DeleteResponse:
        """Delete a Patient resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete("Patient", id)
            
            # Publish event for subscriptions
            await publish_resource_deleted("Patient", id)
            
            return DeleteResponse(
                success=True,
                message=f"Patient {id} deleted successfully",
                resourceType="Patient",
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete patient: {str(e)}")
    
    # ========== Practitioner Mutations ==========
    
    @strawberry.mutation
    async def createPractitioner(
        self,
        info: Info,
        input: PractitionerInput
    ) -> Practitioner:
        """Create a new Practitioner resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Practitioner")
            created = await client.create("Practitioner", resource_dict)
            return parse_resource_to_type(created, "Practitioner")
        except Exception as e:
            raise FHIROperationError(f"Failed to create practitioner: {str(e)}")
    
    @strawberry.mutation
    async def updatePractitioner(
        self,
        info: Info,
        id: str,
        input: PractitionerInput
    ) -> Practitioner:
        """Update an existing Practitioner resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Practitioner")
            resource_dict["id"] = id
            updated = await client.update("Practitioner", id, resource_dict)
            return parse_resource_to_type(updated, "Practitioner")
        except Exception as e:
            raise FHIROperationError(f"Failed to update practitioner: {str(e)}")
    
    @strawberry.mutation
    async def deletePractitioner(
        self,
        info: Info,
        id: str
    ) -> DeleteResponse:
        """Delete a Practitioner resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete("Practitioner", id)
            return DeleteResponse(
                success=True,
                message=f"Practitioner {id} deleted successfully",
                resourceType="Practitioner",
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete practitioner: {str(e)}")
    
    # ========== Organization Mutations ==========
    
    @strawberry.mutation
    async def createOrganization(
        self,
        info: Info,
        input: OrganizationInput
    ) -> Organization:
        """Create a new Organization resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Organization")
            created = await client.create("Organization", resource_dict)
            return parse_resource_to_type(created, "Organization")
        except Exception as e:
            raise FHIROperationError(f"Failed to create organization: {str(e)}")
    
    @strawberry.mutation
    async def updateOrganization(
        self,
        info: Info,
        id: str,
        input: OrganizationInput
    ) -> Organization:
        """Update an existing Organization resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Organization")
            resource_dict["id"] = id
            updated = await client.update("Organization", id, resource_dict)
            return parse_resource_to_type(updated, "Organization")
        except Exception as e:
            raise FHIROperationError(f"Failed to update organization: {str(e)}")
    
    @strawberry.mutation
    async def deleteOrganization(
        self,
        info: Info,
        id: str
    ) -> DeleteResponse:
        """Delete an Organization resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete("Organization", id)
            return DeleteResponse(
                success=True,
                message=f"Organization {id} deleted successfully",
                resourceType="Organization",
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete organization: {str(e)}")
    
    # ========== Observation Mutations ==========
    
    @strawberry.mutation
    async def createObservation(
        self,
        info: Info,
        input: ObservationInput
    ) -> Observation:
        """Create a new Observation resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Observation")
            created = await client.create("Observation", resource_dict)
            return parse_resource_to_type(created, "Observation")
        except Exception as e:
            raise FHIROperationError(f"Failed to create observation: {str(e)}")
    
    @strawberry.mutation
    async def updateObservation(
        self,
        info: Info,
        id: str,
        input: ObservationInput
    ) -> Observation:
        """Update an existing Observation resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Observation")
            resource_dict["id"] = id
            updated = await client.update("Observation", id, resource_dict)
            return parse_resource_to_type(updated, "Observation")
        except Exception as e:
            raise FHIROperationError(f"Failed to update observation: {str(e)}")
    
    @strawberry.mutation
    async def deleteObservation(
        self,
        info: Info,
        id: str
    ) -> DeleteResponse:
        """Delete an Observation resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete("Observation", id)
            return DeleteResponse(
                success=True,
                message=f"Observation {id} deleted successfully",
                resourceType="Observation",
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete observation: {str(e)}")
    
    # ========== Condition Mutations ==========
    
    @strawberry.mutation
    async def createCondition(
        self,
        info: Info,
        input: ConditionInput
    ) -> Condition:
        """Create a new Condition resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Condition")
            created = await client.create("Condition", resource_dict)
            return parse_resource_to_type(created, "Condition")
        except Exception as e:
            raise FHIROperationError(f"Failed to create condition: {str(e)}")
    
    @strawberry.mutation
    async def updateCondition(
        self,
        info: Info,
        id: str,
        input: ConditionInput
    ) -> Condition:
        """Update an existing Condition resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Condition")
            resource_dict["id"] = id
            updated = await client.update("Condition", id, resource_dict)
            return parse_resource_to_type(updated, "Condition")
        except Exception as e:
            raise FHIROperationError(f"Failed to update condition: {str(e)}")
    
    @strawberry.mutation
    async def deleteCondition(
        self,
        info: Info,
        id: str
    ) -> DeleteResponse:
        """Delete a Condition resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete("Condition", id)
            return DeleteResponse(
                success=True,
                message=f"Condition {id} deleted successfully",
                resourceType="Condition",
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete condition: {str(e)}")
    
    # ========== MedicationRequest Mutations ==========
    
    @strawberry.mutation
    async def createMedicationRequest(
        self,
        info: Info,
        input: MedicationRequestInput
    ) -> MedicationRequest:
        """Create a new MedicationRequest resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "MedicationRequest")
            created = await client.create("MedicationRequest", resource_dict)
            return parse_resource_to_type(created, "MedicationRequest")
        except Exception as e:
            raise FHIROperationError(f"Failed to create medication request: {str(e)}")
    
    @strawberry.mutation
    async def updateMedicationRequest(
        self,
        info: Info,
        id: str,
        input: MedicationRequestInput
    ) -> MedicationRequest:
        """Update an existing MedicationRequest resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "MedicationRequest")
            resource_dict["id"] = id
            updated = await client.update("MedicationRequest", id, resource_dict)
            return parse_resource_to_type(updated, "MedicationRequest")
        except Exception as e:
            raise FHIROperationError(f"Failed to update medication request: {str(e)}")
    
    @strawberry.mutation
    async def deleteMedicationRequest(
        self,
        info: Info,
        id: str
    ) -> DeleteResponse:
        """Delete a MedicationRequest resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete("MedicationRequest", id)
            return DeleteResponse(
                success=True,
                message=f"MedicationRequest {id} deleted successfully",
                resourceType="MedicationRequest",
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete medication request: {str(e)}")
    
    # ========== Encounter Mutations ==========
    
    @strawberry.mutation
    async def createEncounter(
        self,
        info: Info,
        input: EncounterInput
    ) -> Encounter:
        """Create a new Encounter resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Encounter")
            created = await client.create("Encounter", resource_dict)
            return parse_resource_to_type(created, "Encounter")
        except Exception as e:
            raise FHIROperationError(f"Failed to create encounter: {str(e)}")
    
    @strawberry.mutation
    async def updateEncounter(
        self,
        info: Info,
        id: str,
        input: EncounterInput
    ) -> Encounter:
        """Update an existing Encounter resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "Encounter")
            resource_dict["id"] = id
            updated = await client.update("Encounter", id, resource_dict)
            return parse_resource_to_type(updated, "Encounter")
        except Exception as e:
            raise FHIROperationError(f"Failed to update encounter: {str(e)}")
    
    @strawberry.mutation
    async def deleteEncounter(
        self,
        info: Info,
        id: str
    ) -> DeleteResponse:
        """Delete an Encounter resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete("Encounter", id)
            return DeleteResponse(
                success=True,
                message=f"Encounter {id} deleted successfully",
                resourceType="Encounter",
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete encounter: {str(e)}")
    
    # ========== AllergyIntolerance Mutations ==========
    
    @strawberry.mutation
    async def createAllergyIntolerance(
        self,
        info: Info,
        input: AllergyIntoleranceInput
    ) -> AllergyIntolerance:
        """Create a new AllergyIntolerance resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "AllergyIntolerance")
            created = await client.create("AllergyIntolerance", resource_dict)
            return parse_resource_to_type(created, "AllergyIntolerance")
        except Exception as e:
            raise FHIROperationError(f"Failed to create allergy intolerance: {str(e)}")
    
    @strawberry.mutation
    async def updateAllergyIntolerance(
        self,
        info: Info,
        id: str,
        input: AllergyIntoleranceInput
    ) -> AllergyIntolerance:
        """Update an existing AllergyIntolerance resource."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input_to_resource_dict(input, "AllergyIntolerance")
            resource_dict["id"] = id
            updated = await client.update("AllergyIntolerance", id, resource_dict)
            return parse_resource_to_type(updated, "AllergyIntolerance")
        except Exception as e:
            raise FHIROperationError(f"Failed to update allergy intolerance: {str(e)}")
    
    @strawberry.mutation
    async def deleteAllergyIntolerance(
        self,
        info: Info,
        id: str
    ) -> DeleteResponse:
        """Delete an AllergyIntolerance resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete("AllergyIntolerance", id)
            return DeleteResponse(
                success=True,
                message=f"AllergyIntolerance {id} deleted successfully",
                resourceType="AllergyIntolerance",
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete allergy intolerance: {str(e)}")
    
    # ========== Generic Operations ==========
    
    @strawberry.mutation
    async def createResource(
        self,
        info: Info,
        input: ResourceInput
    ) -> MutationResponse:
        """Create any FHIR resource using generic input."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input.data
            resource_dict["resourceType"] = input.resourceType
            created = await client.create(input.resourceType, resource_dict)
            return MutationResponse(
                success=True,
                message=f"{input.resourceType} created successfully",
                resourceType=input.resourceType,
                resourceId=created.get("id"),
                resource=created
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to create {input.resourceType}: {str(e)}")
    
    @strawberry.mutation
    async def updateResource(
        self,
        info: Info,
        resourceType: str,
        id: str,
        input: ResourceInput
    ) -> MutationResponse:
        """Update any FHIR resource using generic input."""
        client = await get_fhir_client(info)
        try:
            resource_dict = input.data
            resource_dict["resourceType"] = resourceType
            resource_dict["id"] = id
            updated = await client.update(resourceType, id, resource_dict)
            return MutationResponse(
                success=True,
                message=f"{resourceType}/{id} updated successfully",
                resourceType=resourceType,
                resourceId=id,
                resource=updated
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to update {resourceType}/{id}: {str(e)}")
    
    @strawberry.mutation
    async def deleteResource(
        self,
        info: Info,
        resourceType: str,
        id: str
    ) -> DeleteResponse:
        """Delete any FHIR resource."""
        client = await get_fhir_client(info)
        try:
            await client.delete(resourceType, id)
            return DeleteResponse(
                success=True,
                message=f"{resourceType}/{id} deleted successfully",
                resourceType=resourceType,
                resourceId=id
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to delete {resourceType}/{id}: {str(e)}")
    
    @strawberry.mutation
    async def patchResource(
        self,
        info: Info,
        resourceType: str,
        id: str,
        operations: List[JSONPatchInput]
    ) -> MutationResponse:
        """Apply JSON Patch operations to a resource."""
        client = await get_fhir_client(info)
        try:
            # Convert operations to JSON Patch format
            patch_ops = []
            for op in operations:
                patch_dict = {
                    "op": op.op,
                    "path": op.path
                }
                if op.value is not None:
                    patch_dict["value"] = op.value
                if op.from_path is not None:
                    patch_dict["from"] = op.from_path
                patch_ops.append(patch_dict)
            
            # Apply patch
            patched = await client.patch(resourceType, id, patch_ops)
            return MutationResponse(
                success=True,
                message=f"{resourceType}/{id} patched successfully",
                resourceType=resourceType,
                resourceId=id,
                resource=patched
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to patch {resourceType}/{id}: {str(e)}")
    
    @strawberry.mutation
    async def batchOperation(
        self,
        info: Info,
        operations: List[BatchOperationInput]
    ) -> BatchResponse:
        """Execute batch operations (create, update, delete multiple resources)."""
        client = await get_fhir_client(info)
        try:
            # Build FHIR Bundle
            bundle = {
                "resourceType": "Bundle",
                "type": "batch",
                "entry": []
            }
            
            for op in operations:
                entry = {
                    "request": {
                        "method": op.method,
                        "url": op.url
                    }
                }
                if op.resource:
                    entry["resource"] = op.resource
                bundle["entry"].append(entry)
            
            # Execute batch
            result = await client.post("", bundle)
            
            # Parse results
            success_count = 0
            failure_count = 0
            results = []
            
            if result.get("entry"):
                for entry in result["entry"]:
                    response = entry.get("response", {})
                    status = response.get("status", "")
                    if status.startswith("2"):  # 2xx status codes
                        success_count += 1
                    else:
                        failure_count += 1
                    results.append(entry)
            
            return BatchResponse(
                success=failure_count == 0,
                message=f"Batch operation completed: {success_count} succeeded, {failure_count} failed",
                results=results,
                totalCount=len(operations),
                successCount=success_count,
                failureCount=failure_count
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to execute batch operation: {str(e)}")
