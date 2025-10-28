"""
GraphQL Schema for FHIR Resources.

This module provides a comprehensive GraphQL interface for querying FHIR resources
with support for:
- Complex nested queries
- Field selection
- Filtering and pagination
- Batch queries
- Introspection
"""

import strawberry
from typing import Optional, List, Dict, Any
from datetime import datetime
from strawberry.types import Info

from .fhir_client import FHIRClient
from .error_handling import FHIROperationError
from .graphql_scalars import JSON, DateTime  # Import scalars from separate module


# === Common FHIR Types ===

@strawberry.type
class Identifier:
    """FHIR Identifier type."""
    system: Optional[str] = None
    value: Optional[str] = None
    use: Optional[str] = None
    type: Optional[JSON] = None


@strawberry.type
class CodeableConcept:
    """FHIR CodeableConcept type."""
    coding: Optional[List[JSON]] = None
    text: Optional[str] = None


@strawberry.type
class Reference:
    """FHIR Reference type."""
    reference: Optional[str] = None
    display: Optional[str] = None
    type: Optional[str] = None


@strawberry.type
class HumanName:
    """FHIR HumanName type."""
    use: Optional[str] = None
    text: Optional[str] = None
    family: Optional[str] = None
    given: Optional[List[str]] = None
    prefix: Optional[List[str]] = None
    suffix: Optional[List[str]] = None


@strawberry.type
class ContactPoint:
    """FHIR ContactPoint type."""
    system: Optional[str] = None
    value: Optional[str] = None
    use: Optional[str] = None
    rank: Optional[int] = None


@strawberry.type
class Address:
    """FHIR Address type."""
    use: Optional[str] = None
    type: Optional[str] = None
    text: Optional[str] = None
    line: Optional[List[str]] = None
    city: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: Optional[str] = None


@strawberry.type
class Period:
    """FHIR Period type."""
    start: Optional[str] = None
    end: Optional[str] = None


# === Resource Types ===

@strawberry.type
class Patient:
    """FHIR Patient resource."""
    id: str
    resourceType: str = "Patient"
    meta: Optional[JSON] = None
    identifier: Optional[List[Identifier]] = None
    active: Optional[bool] = None
    name: Optional[List[HumanName]] = None
    telecom: Optional[List[ContactPoint]] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    deceased: Optional[JSON] = None
    address: Optional[List[Address]] = None
    maritalStatus: Optional[CodeableConcept] = None
    contact: Optional[List[JSON]] = None
    communication: Optional[List[JSON]] = None
    generalPractitioner: Optional[List[Reference]] = None
    managingOrganization: Optional[Reference] = None
    
    # Extension field for raw data
    raw: Optional[JSON] = None


@strawberry.type
class Practitioner:
    """FHIR Practitioner resource."""
    id: str
    resourceType: str = "Practitioner"
    meta: Optional[JSON] = None
    identifier: Optional[List[Identifier]] = None
    active: Optional[bool] = None
    name: Optional[List[HumanName]] = None
    telecom: Optional[List[ContactPoint]] = None
    address: Optional[List[Address]] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    qualification: Optional[List[JSON]] = None
    
    raw: Optional[JSON] = None


@strawberry.type
class Organization:
    """FHIR Organization resource."""
    id: str
    resourceType: str = "Organization"
    meta: Optional[JSON] = None
    identifier: Optional[List[Identifier]] = None
    active: Optional[bool] = None
    type: Optional[List[CodeableConcept]] = None
    name: Optional[str] = None
    alias: Optional[List[str]] = None
    telecom: Optional[List[ContactPoint]] = None
    address: Optional[List[Address]] = None
    partOf: Optional[Reference] = None
    contact: Optional[List[JSON]] = None
    
    raw: Optional[JSON] = None


@strawberry.type
class Observation:
    """FHIR Observation resource."""
    id: str
    resourceType: str = "Observation"
    meta: Optional[JSON] = None
    identifier: Optional[List[Identifier]] = None
    status: str
    category: Optional[List[CodeableConcept]] = None
    code: CodeableConcept
    subject: Optional[Reference] = None
    encounter: Optional[Reference] = None
    effectiveDateTime: Optional[str] = None
    effectivePeriod: Optional[Period] = None
    issued: Optional[str] = None
    performer: Optional[List[Reference]] = None
    value: Optional[JSON] = None
    interpretation: Optional[List[CodeableConcept]] = None
    note: Optional[List[JSON]] = None
    
    raw: Optional[JSON] = None


@strawberry.type
class Condition:
    """FHIR Condition resource."""
    id: str
    resourceType: str = "Condition"
    meta: Optional[JSON] = None
    identifier: Optional[List[Identifier]] = None
    clinicalStatus: Optional[CodeableConcept] = None
    verificationStatus: Optional[CodeableConcept] = None
    category: Optional[List[CodeableConcept]] = None
    severity: Optional[CodeableConcept] = None
    code: Optional[CodeableConcept] = None
    bodySite: Optional[List[CodeableConcept]] = None
    subject: Reference
    encounter: Optional[Reference] = None
    onsetDateTime: Optional[str] = None
    onsetPeriod: Optional[Period] = None
    recordedDate: Optional[str] = None
    
    raw: Optional[JSON] = None


@strawberry.type
class MedicationRequest:
    """FHIR MedicationRequest resource."""
    id: str
    resourceType: str = "MedicationRequest"
    meta: Optional[JSON] = None
    identifier: Optional[List[Identifier]] = None
    status: str
    intent: str
    category: Optional[List[CodeableConcept]] = None
    priority: Optional[str] = None
    medication: Optional[JSON] = None
    subject: Reference
    encounter: Optional[Reference] = None
    authoredOn: Optional[str] = None
    requester: Optional[Reference] = None
    dosageInstruction: Optional[List[JSON]] = None
    dispenseRequest: Optional[JSON] = None
    
    raw: Optional[JSON] = None


@strawberry.type
class Encounter:
    """FHIR Encounter resource."""
    id: str
    resourceType: str = "Encounter"
    meta: Optional[JSON] = None
    identifier: Optional[List[Identifier]] = None
    status: str
    statusHistory: Optional[List[JSON]] = None
    class_field: Optional[JSON] = strawberry.field(name="class")
    type: Optional[List[CodeableConcept]] = None
    serviceType: Optional[CodeableConcept] = None
    priority: Optional[CodeableConcept] = None
    subject: Optional[Reference] = None
    participant: Optional[List[JSON]] = None
    period: Optional[Period] = None
    reasonCode: Optional[List[CodeableConcept]] = None
    location: Optional[List[JSON]] = None
    
    raw: Optional[JSON] = None


@strawberry.type
class AllergyIntolerance:
    """FHIR AllergyIntolerance resource."""
    id: str
    resourceType: str = "AllergyIntolerance"
    meta: Optional[JSON] = None
    identifier: Optional[List[Identifier]] = None
    clinicalStatus: Optional[CodeableConcept] = None
    verificationStatus: Optional[CodeableConcept] = None
    type: Optional[str] = None
    category: Optional[List[str]] = None
    criticality: Optional[str] = None
    code: Optional[CodeableConcept] = None
    patient: Reference
    encounter: Optional[Reference] = None
    recordedDate: Optional[str] = None
    reaction: Optional[List[JSON]] = None
    
    raw: Optional[JSON] = None


@strawberry.type
class Bundle:
    """FHIR Bundle resource."""
    resourceType: str = "Bundle"
    type: str
    total: Optional[int] = None
    link: Optional[List[JSON]] = None
    entry: Optional[List[JSON]] = None


# === Search Result Types ===

@strawberry.type
class PatientConnection:
    """Paginated Patient results."""
    total: int
    items: List[Patient]
    hasNextPage: bool
    nextPageToken: Optional[str] = None


@strawberry.type
class ObservationConnection:
    """Paginated Observation results."""
    total: int
    items: List[Observation]
    hasNextPage: bool
    nextPageToken: Optional[str] = None


@strawberry.type
class ConditionConnection:
    """Paginated Condition results."""
    total: int
    items: List[Condition]
    hasNextPage: bool
    nextPageToken: Optional[str] = None


# === Helper Functions ===

def parse_resource_to_type(resource: Dict[str, Any], resource_type: str):
    """Parse FHIR resource JSON to GraphQL type."""
    if not resource:
        return None
    
    # Add raw data
    resource["raw"] = resource
    
    # Parse nested objects
    if "name" in resource and isinstance(resource["name"], list):
        resource["name"] = [
            HumanName(**name) if isinstance(name, dict) else None
            for name in resource["name"]
        ]
    
    if "identifier" in resource and isinstance(resource["identifier"], list):
        resource["identifier"] = [
            Identifier(**ident) if isinstance(ident, dict) else None
            for ident in resource["identifier"]
        ]
    
    # Handle class field specially (reserved keyword)
    if "class" in resource:
        resource["class_field"] = resource.pop("class")
    
    # Map to appropriate type
    type_map = {
        "Patient": Patient,
        "Practitioner": Practitioner,
        "Organization": Organization,
        "Observation": Observation,
        "Condition": Condition,
        "MedicationRequest": MedicationRequest,
        "Encounter": Encounter,
        "AllergyIntolerance": AllergyIntolerance,
    }
    
    TypeClass = type_map.get(resource_type)
    if TypeClass:
        try:
            return TypeClass(**resource)
        except Exception as e:
            # Fallback to partial initialization
            return TypeClass(id=resource.get("id", "unknown"), **{
                k: v for k, v in resource.items() 
                if k in ["id", "resourceType", "raw"]
            })
    
    return None


async def get_fhir_client(info: Info) -> FHIRClient:
    """Get FHIR client from context."""
    return info.context.get("fhir_client")


# === Query Root ===

@strawberry.type
class Query:
    """Root GraphQL query type."""
    
    @strawberry.field
    async def patient(
        self,
        info: Info,
        id: str
    ) -> Optional[Patient]:
        """Get a single patient by ID."""
        client = await get_fhir_client(info)
        try:
            resource = await client.read("Patient", id)
            return parse_resource_to_type(resource, "Patient")
        except Exception as e:
            raise FHIROperationError(f"Failed to fetch patient: {str(e)}")
    
    @strawberry.field
    async def patients(
        self,
        info: Info,
        name: Optional[str] = None,
        identifier: Optional[str] = None,
        birthDate: Optional[str] = None,
        gender: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> PatientConnection:
        """Search for patients with pagination."""
        client = await get_fhir_client(info)
        
        params = {
            "_count": limit,
            "_offset": offset
        }
        if name:
            params["name"] = name
        if identifier:
            params["identifier"] = identifier
        if birthDate:
            params["birthdate"] = birthDate
        if gender:
            params["gender"] = gender
        
        try:
            bundle = await client.search("Patient", params)
            entries = bundle.get("entry", [])
            total = bundle.get("total", len(entries))
            
            items = [
                parse_resource_to_type(entry.get("resource"), "Patient")
                for entry in entries
            ]
            items = [item for item in items if item]  # Filter None
            
            has_next = (offset + limit) < total
            next_token = str(offset + limit) if has_next else None
            
            return PatientConnection(
                total=total,
                items=items,
                hasNextPage=has_next,
                nextPageToken=next_token
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to search patients: {str(e)}")
    
    @strawberry.field
    async def observation(
        self,
        info: Info,
        id: str
    ) -> Optional[Observation]:
        """Get a single observation by ID."""
        client = await get_fhir_client(info)
        try:
            resource = await client.read("Observation", id)
            return parse_resource_to_type(resource, "Observation")
        except Exception as e:
            raise FHIROperationError(f"Failed to fetch observation: {str(e)}")
    
    @strawberry.field
    async def observations(
        self,
        info: Info,
        patient: Optional[str] = None,
        code: Optional[str] = None,
        category: Optional[str] = None,
        date: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> ObservationConnection:
        """Search for observations with pagination."""
        client = await get_fhir_client(info)
        
        params = {
            "_count": limit,
            "_offset": offset
        }
        if patient:
            params["patient"] = patient
        if code:
            params["code"] = code
        if category:
            params["category"] = category
        if date:
            params["date"] = date
        if status:
            params["status"] = status
        
        try:
            bundle = await client.search("Observation", params)
            entries = bundle.get("entry", [])
            total = bundle.get("total", len(entries))
            
            items = [
                parse_resource_to_type(entry.get("resource"), "Observation")
                for entry in entries
            ]
            items = [item for item in items if item]
            
            has_next = (offset + limit) < total
            next_token = str(offset + limit) if has_next else None
            
            return ObservationConnection(
                total=total,
                items=items,
                hasNextPage=has_next,
                nextPageToken=next_token
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to search observations: {str(e)}")
    
    @strawberry.field
    async def condition(
        self,
        info: Info,
        id: str
    ) -> Optional[Condition]:
        """Get a single condition by ID."""
        client = await get_fhir_client(info)
        try:
            resource = await client.read("Condition", id)
            return parse_resource_to_type(resource, "Condition")
        except Exception as e:
            raise FHIROperationError(f"Failed to fetch condition: {str(e)}")
    
    @strawberry.field
    async def conditions(
        self,
        info: Info,
        patient: Optional[str] = None,
        code: Optional[str] = None,
        clinicalStatus: Optional[str] = None,
        category: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> ConditionConnection:
        """Search for conditions with pagination."""
        client = await get_fhir_client(info)
        
        params = {
            "_count": limit,
            "_offset": offset
        }
        if patient:
            params["patient"] = patient
        if code:
            params["code"] = code
        if clinicalStatus:
            params["clinical-status"] = clinicalStatus
        if category:
            params["category"] = category
        
        try:
            bundle = await client.search("Condition", params)
            entries = bundle.get("entry", [])
            total = bundle.get("total", len(entries))
            
            items = [
                parse_resource_to_type(entry.get("resource"), "Condition")
                for entry in entries
            ]
            items = [item for item in items if item]
            
            has_next = (offset + limit) < total
            next_token = str(offset + limit) if has_next else None
            
            return ConditionConnection(
                total=total,
                items=items,
                hasNextPage=has_next,
                nextPageToken=next_token
            )
        except Exception as e:
            raise FHIROperationError(f"Failed to search conditions: {str(e)}")
    
    @strawberry.field
    async def practitioner(
        self,
        info: Info,
        id: str
    ) -> Optional[Practitioner]:
        """Get a single practitioner by ID."""
        client = await get_fhir_client(info)
        try:
            resource = await client.read("Practitioner", id)
            return parse_resource_to_type(resource, "Practitioner")
        except Exception as e:
            raise FHIROperationError(f"Failed to fetch practitioner: {str(e)}")
    
    @strawberry.field
    async def organization(
        self,
        info: Info,
        id: str
    ) -> Optional[Organization]:
        """Get a single organization by ID."""
        client = await get_fhir_client(info)
        try:
            resource = await client.read("Organization", id)
            return parse_resource_to_type(resource, "Organization")
        except Exception as e:
            raise FHIROperationError(f"Failed to fetch organization: {str(e)}")
    
    @strawberry.field
    async def encounter(
        self,
        info: Info,
        id: str
    ) -> Optional[Encounter]:
        """Get a single encounter by ID."""
        client = await get_fhir_client(info)
        try:
            resource = await client.read("Encounter", id)
            return parse_resource_to_type(resource, "Encounter")
        except Exception as e:
            raise FHIROperationError(f"Failed to fetch encounter: {str(e)}")
    
    @strawberry.field
    async def medicationRequest(
        self,
        info: Info,
        id: str
    ) -> Optional[MedicationRequest]:
        """Get a single medication request by ID."""
        client = await get_fhir_client(info)
        try:
            resource = await client.read("MedicationRequest", id)
            return parse_resource_to_type(resource, "MedicationRequest")
        except Exception as e:
            raise FHIROperationError(f"Failed to fetch medication request: {str(e)}")
    
    @strawberry.field
    async def allergyIntolerance(
        self,
        info: Info,
        id: str
    ) -> Optional[AllergyIntolerance]:
        """Get a single allergy intolerance by ID."""
        client = await get_fhir_client(info)
        try:
            resource = await client.read("AllergyIntolerance", id)
            return parse_resource_to_type(resource, "AllergyIntolerance")
        except Exception as e:
            raise FHIROperationError(f"Failed to fetch allergy intolerance: {str(e)}")


# === Schema ===

# Import mutations and subscriptions
try:
    from .graphql_mutations import Mutation
    has_mutations = True
except ImportError:
    has_mutations = False
    Mutation = None

try:
    from .graphql_subscriptions import Subscription
    has_subscriptions = True
except ImportError:
    has_subscriptions = False
    Subscription = None

schema = strawberry.Schema(
    query=Query,
    mutation=Mutation if has_mutations else None,
    subscription=Subscription if has_subscriptions else None,
    types=[
        Patient, Practitioner, Organization, Observation, Condition,
        MedicationRequest, Encounter, AllergyIntolerance,
        PatientConnection, ObservationConnection, ConditionConnection
    ]
)
