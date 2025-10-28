"""
Consolidated FHIR Resource Schemas for MCP Server.
This module contains all Pydantic models for FHIR resources organized by category.
"""

from pydantic import BaseModel, Field
from typing import Optional, Any, Dict, List, Union
from datetime import datetime


# === Core Resource Schemas ===

class ResourceIdInput(BaseModel):
    """Input model for FHIR resource ID operations."""
    id: str

class ResourceUpdateInput(BaseModel):
    """Input model for FHIR resource updates."""
    id: str
    resource: Dict[str, Any]

class ResourceHistoryInput(BaseModel):
    """Input model for FHIR resource version history."""
    id: str
    version: Optional[str] = None

class BulkExportInput(BaseModel):
    """Input model for FHIR bulk data export."""
    resourceTypes: Optional[List[str]] = None
    since: Optional[str] = None
    types: Optional[str] = None
    patient: Optional[str] = None

class TransactionInput(BaseModel):
    """Input model for FHIR transaction bundles."""
    bundle: Dict[str, Any]

class SearchPatientInput(BaseModel):
    """Input model for Patient search operations."""
    name: Optional[str] = None
    identifier: Optional[str] = None
    birthdate: Optional[str] = None
    gender: Optional[str] = None

class SearchPractitionerInput(BaseModel):
    """Input model for Practitioner search operations."""
    name: Optional[str] = None
    identifier: Optional[str] = None
    specialty: Optional[str] = None

class SearchOrganizationInput(BaseModel):
    """Input model for Organization search operations."""
    name: Optional[str] = None
    identifier: Optional[str] = None
    type: Optional[str] = None

class SearchMedicationInput(BaseModel):
    """Input model for Medication search operations."""
    code: Optional[str] = None
    status: Optional[str] = None
    identifier: Optional[str] = None

# === Create/Update Schemas for Core Resources ===

class CreatePatientInput(BaseModel):
    """Input model for creating/updating Patient resource."""
    identifier: Optional[List[Dict[str, Any]]] = None
    active: Optional[bool] = True
    name: List[Dict[str, Any]]
    telecom: Optional[List[Dict[str, Any]]] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    address: Optional[List[Dict[str, Any]]] = None
    maritalStatus: Optional[Dict[str, Any]] = None
    contact: Optional[List[Dict[str, Any]]] = None
    communication: Optional[List[Dict[str, Any]]] = None

class CreatePractitionerInput(BaseModel):
    """Input model for creating/updating Practitioner resource."""
    identifier: Optional[List[Dict[str, Any]]] = None
    active: Optional[bool] = True
    name: List[Dict[str, Any]]
    telecom: Optional[List[Dict[str, Any]]] = None
    address: Optional[List[Dict[str, Any]]] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    qualification: Optional[List[Dict[str, Any]]] = None

class CreateOrganizationInput(BaseModel):
    """Input model for creating/updating Organization resource."""
    identifier: Optional[List[Dict[str, Any]]] = None
    active: Optional[bool] = True
    type: Optional[List[Dict[str, Any]]] = None
    name: str
    alias: Optional[List[str]] = None
    telecom: Optional[List[Dict[str, Any]]] = None
    address: Optional[List[Dict[str, Any]]] = None
    contact: Optional[List[Dict[str, Any]]] = None

class CreateObservationInput(BaseModel):
    """Input model for creating/updating Observation resource."""
    status: str
    category: Optional[List[Dict[str, Any]]] = None
    code: Dict[str, Any]
    subject: Dict[str, str]
    encounter: Optional[Dict[str, str]] = None
    effectiveDateTime: Optional[str] = None
    effectivePeriod: Optional[Dict[str, str]] = None
    issued: Optional[str] = None
    performer: Optional[List[Dict[str, str]]] = None
    valueQuantity: Optional[Dict[str, Any]] = None
    valueCodeableConcept: Optional[Dict[str, Any]] = None
    valueString: Optional[str] = None
    component: Optional[List[Dict[str, Any]]] = None

class SearchObservationInput(BaseModel):
    """Search parameters for Observation resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    code: Optional[str] = None
    category: Optional[str] = None
    date: Optional[str] = None
    status: Optional[str] = None

class CreateDiagnosticReportInput(BaseModel):
    """Input model for creating/updating DiagnosticReport resource."""
    status: str
    category: Optional[List[Dict[str, Any]]] = None
    code: Dict[str, Any]
    subject: Dict[str, str]
    encounter: Optional[Dict[str, str]] = None
    effectiveDateTime: Optional[str] = None
    effectivePeriod: Optional[Dict[str, str]] = None
    issued: Optional[str] = None
    performer: Optional[List[Dict[str, str]]] = None
    result: Optional[List[Dict[str, str]]] = None
    conclusion: Optional[str] = None

class SearchDiagnosticReportInput(BaseModel):
    """Search parameters for DiagnosticReport resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    code: Optional[str] = None
    category: Optional[str] = None
    date: Optional[str] = None
    status: Optional[str] = None

class CreateMedicationRequestInput(BaseModel):
    """Input model for creating/updating MedicationRequest resource."""
    status: str
    intent: str
    medicationCodeableConcept: Optional[Dict[str, Any]] = None
    medicationReference: Optional[Dict[str, str]] = None
    subject: Dict[str, str]
    encounter: Optional[Dict[str, str]] = None
    authoredOn: Optional[str] = None
    requester: Optional[Dict[str, str]] = None
    dosageInstruction: Optional[List[Dict[str, Any]]] = None
    dispenseRequest: Optional[Dict[str, Any]] = None

class SearchMedicationRequestInput(BaseModel):
    """Search parameters for MedicationRequest resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    medication: Optional[str] = None
    status: Optional[str] = None
    intent: Optional[str] = None
    date: Optional[str] = None

class CreateMedicationAdministrationInput(BaseModel):
    """Input model for creating/updating MedicationAdministration resource."""
    status: str
    medicationCodeableConcept: Optional[Dict[str, Any]] = None
    medicationReference: Optional[Dict[str, str]] = None
    subject: Dict[str, str]
    context: Optional[Dict[str, str]] = None
    effectiveDateTime: Optional[str] = None
    effectivePeriod: Optional[Dict[str, str]] = None
    performer: Optional[List[Dict[str, Any]]] = None
    dosage: Optional[Dict[str, Any]] = None

class SearchMedicationAdministrationInput(BaseModel):
    """Search parameters for MedicationAdministration resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    medication: Optional[str] = None
    status: Optional[str] = None
    effectiveTime: Optional[str] = None

class CreateBinaryInput(BaseModel):
    """Input model for creating/updating Binary resource."""
    contentType: str
    data: str  # base64 encoded
    securityContext: Optional[Dict[str, str]] = None

class SearchBinaryInput(BaseModel):
    """Search parameters for Binary resource."""
    contentType: Optional[str] = None

class CreateDocumentReferenceInput(BaseModel):
    """Input model for creating/updating DocumentReference resource."""
    status: str
    type: Dict[str, Any]
    category: Optional[List[Dict[str, Any]]] = None
    subject: Dict[str, str]
    date: Optional[str] = None
    author: Optional[List[Dict[str, str]]] = None
    authenticator: Optional[Dict[str, str]] = None
    custodian: Optional[Dict[str, str]] = None
    content: List[Dict[str, Any]]
    context: Optional[Dict[str, Any]] = None

class SearchDocumentReferenceInput(BaseModel):
    """Search parameters for DocumentReference resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    type: Optional[str] = None
    category: Optional[str] = None
    date: Optional[str] = None
    status: Optional[str] = None

class CreateQuestionnaireInput(BaseModel):
    """Input model for creating/updating Questionnaire resource."""
    url: Optional[str] = None
    identifier: Optional[List[Dict[str, Any]]] = None
    version: Optional[str] = None
    name: Optional[str] = None
    title: str
    status: str
    experimental: Optional[bool] = None
    date: Optional[str] = None
    publisher: Optional[str] = None
    description: Optional[str] = None
    item: List[Dict[str, Any]]

class SearchQuestionnaireInput(BaseModel):
    """Search parameters for Questionnaire resource."""
    url: Optional[str] = None
    name: Optional[str] = None
    title: Optional[str] = None
    status: Optional[str] = None
    publisher: Optional[str] = None

class CreateQuestionnaireResponseInput(BaseModel):
    """Input model for creating/updating QuestionnaireResponse resource."""
    questionnaire: str
    status: str
    subject: Optional[Dict[str, str]] = None
    encounter: Optional[Dict[str, str]] = None
    authored: Optional[str] = None
    author: Optional[Dict[str, str]] = None
    source: Optional[Dict[str, str]] = None
    item: Optional[List[Dict[str, Any]]] = None

class SearchQuestionnaireResponseInput(BaseModel):
    """Search parameters for QuestionnaireResponse resource."""
    questionnaire: Optional[str] = None
    subject: Optional[str] = None
    patient: Optional[str] = None
    status: Optional[str] = None
    authored: Optional[str] = None

class CreateScheduleInput(BaseModel):
    """Input model for creating/updating Schedule resource."""
    active: Optional[bool] = True
    serviceCategory: Optional[List[Dict[str, Any]]] = None
    serviceType: Optional[List[Dict[str, Any]]] = None
    specialty: Optional[List[Dict[str, Any]]] = None
    actor: List[Dict[str, str]]
    planningHorizon: Optional[Dict[str, str]] = None
    comment: Optional[str] = None

class SearchScheduleInput(BaseModel):
    """Search parameters for Schedule resource."""
    actor: Optional[str] = None
    date: Optional[str] = None
    serviceType: Optional[str] = None
    specialty: Optional[str] = None

class CreateSlotInput(BaseModel):
    """Input model for creating/updating Slot resource."""
    schedule: Dict[str, str]
    status: str
    start: str
    end: str
    serviceCategory: Optional[List[Dict[str, Any]]] = None
    serviceType: Optional[List[Dict[str, Any]]] = None
    specialty: Optional[List[Dict[str, Any]]] = None
    appointmentType: Optional[Dict[str, Any]] = None
    comment: Optional[str] = None

class SearchSlotInput(BaseModel):
    """Search parameters for Slot resource."""
    schedule: Optional[str] = None
    status: Optional[str] = None
    start: Optional[str] = None
    serviceType: Optional[str] = None

class CreateAppointmentInput(BaseModel):
    """Input model for creating/updating Appointment resource."""
    status: str
    serviceCategory: Optional[List[Dict[str, Any]]] = None
    serviceType: Optional[List[Dict[str, Any]]] = None
    specialty: Optional[List[Dict[str, Any]]] = None
    appointmentType: Optional[Dict[str, Any]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    reasonReference: Optional[List[Dict[str, str]]] = None
    priority: Optional[int] = None
    description: Optional[str] = None
    start: str
    end: str
    participant: List[Dict[str, Any]]
    comment: Optional[str] = None

class SearchAppointmentInput(BaseModel):
    """Search parameters for Appointment resource."""
    date: Optional[str] = None
    patient: Optional[str] = None
    practitioner: Optional[str] = None
    status: Optional[str] = None
    serviceType: Optional[str] = None

# === Terminology Operations ===

class ValueSetExpandInput(BaseModel):
    """Input for ValueSet $expand operation."""
    url: Optional[str] = None
    valueSet: Optional[Dict[str, Any]] = None
    filter: Optional[str] = None
    count: Optional[int] = None
    offset: Optional[int] = None
    includeDesignations: Optional[bool] = None
    designation: Optional[List[str]] = None
    activeOnly: Optional[bool] = None
    displayLanguage: Optional[str] = None
    excludeNested: Optional[bool] = None
    excludeNotForUI: Optional[bool] = None
    excludePostCoordinated: Optional[bool] = None

class CodeSystemLookupInput(BaseModel):
    """Input for CodeSystem $lookup operation."""
    code: str
    system: str
    version: Optional[str] = None
    displayLanguage: Optional[str] = None
    property: Optional[List[str]] = None

class ValueSetValidateCodeInput(BaseModel):
    """Input for ValueSet $validate-code operation."""
    url: Optional[str] = None
    valueSet: Optional[Dict[str, Any]] = None
    code: str
    system: str
    version: Optional[str] = None
    display: Optional[str] = None
    displayLanguage: Optional[str] = None
    coding: Optional[Dict[str, Any]] = None
    codeableConcept: Optional[Dict[str, Any]] = None

class ConceptMapTranslateInput(BaseModel):
    """Input for ConceptMap $translate operation."""
    url: Optional[str] = None
    conceptMap: Optional[Dict[str, Any]] = None
    code: Optional[str] = None
    system: Optional[str] = None
    version: Optional[str] = None
    source: Optional[str] = None
    coding: Optional[Dict[str, Any]] = None
    codeableConcept: Optional[Dict[str, Any]] = None
    target: Optional[str] = None
    targetsystem: Optional[str] = None
    dependency: Optional[List[Dict[str, Any]]] = None
    reverse: Optional[bool] = None

class CodeSystemSubsumesInput(BaseModel):
    """Input for CodeSystem $subsumes operation."""
    codeA: str
    codeB: str
    system: str
    version: Optional[str] = None

class BatchExpandInput(BaseModel):
    """Input for batch ValueSet expansion."""
    expansions: List[Dict[str, Any]]  # List of expand parameters

class BatchValidateInput(BaseModel):
    """Input for batch code validation."""
    validations: List[Dict[str, Any]]  # List of validate parameters


# === Additional Core Resource Schemas ===

class CreateGroupInput(BaseModel):
    """Input model for Group resource."""
    type: str
    actual: bool
    name: Optional[str] = None
    code: Optional[Dict[str, Any]] = None
    quantity: Optional[int] = None
    characteristic: Optional[List[Dict[str, Any]]] = None
    member: Optional[List[Dict[str, Any]]] = None

class SearchGroupInput(BaseModel):
    """Search parameters for Group resource."""
    type: Optional[str] = None
    code: Optional[str] = None
    characteristic: Optional[str] = None
    member: Optional[str] = None

class CreatePersonInput(BaseModel):
    """Input model for Person resource."""
    identifier: Optional[List[Dict[str, Any]]] = None
    name: Optional[List[Dict[str, Any]]] = None
    telecom: Optional[List[Dict[str, Any]]] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    address: Optional[List[Dict[str, Any]]] = None
    photo: Optional[Dict[str, Any]] = None
    managingOrganization: Optional[Dict[str, str]] = None
    active: Optional[bool] = True
    link: Optional[List[Dict[str, Any]]] = None

class SearchPersonInput(BaseModel):
    """Search parameters for Person resource."""
    identifier: Optional[str] = None
    name: Optional[str] = None
    birthdate: Optional[str] = None
    organization: Optional[str] = None

class CreateHealthcareServiceInput(BaseModel):
    """Input model for HealthcareService resource."""
    active: Optional[bool] = True
    providedBy: Optional[Dict[str, str]] = None
    category: Optional[List[Dict[str, Any]]] = None
    type: Optional[List[Dict[str, Any]]] = None
    specialty: Optional[List[Dict[str, Any]]] = None
    location: List[Dict[str, str]]
    name: Optional[str] = None
    comment: Optional[str] = None
    availableTime: Optional[List[Dict[str, Any]]] = None
    notAvailable: Optional[List[Dict[str, Any]]] = None
    availabilityExceptions: Optional[str] = None

class SearchHealthcareServiceInput(BaseModel):
    """Search parameters for HealthcareService resource."""
    organization: Optional[str] = None
    location: Optional[str] = None
    name: Optional[str] = None
    specialty: Optional[str] = None

class CreateEndpointInput(BaseModel):
    """Input model for Endpoint resource."""
    status: str
    connectionType: Dict[str, Any]
    name: Optional[str] = None
    managingOrganization: Optional[Dict[str, str]] = None
    contact: Optional[List[Dict[str, Any]]] = None
    period: Optional[Dict[str, str]] = None
    payloadType: List[Dict[str, Any]]
    payloadMimeType: Optional[List[str]] = None
    address: str
    header: Optional[List[str]] = None

class SearchEndpointInput(BaseModel):
    """Search parameters for Endpoint resource."""
    name: Optional[str] = None
    organization: Optional[str] = None
    connection_type: Optional[str] = None
    payload_type: Optional[str] = None

# === Communication Resource Schemas ===

class CreateMessageHeaderInput(BaseModel):
    """Input model for MessageHeader resource."""
    event: Dict[str, Any]
    sender: Optional[Dict[str, str]] = None
    source: Dict[str, Any]
    destination: Optional[List[Dict[str, Any]]] = None
    receiver: Optional[Dict[str, str]] = None
    response: Optional[Dict[str, Any]] = None
    focus: Optional[List[Dict[str, str]]] = None
    definition: Optional[str] = None

class SearchMessageHeaderInput(BaseModel):
    """Search parameters for MessageHeader resource."""
    sender: Optional[str] = None
    receiver: Optional[str] = None
    event: Optional[str] = None

class CreateSubscriptionTopicInput(BaseModel):
    """Input model for SubscriptionTopic resource."""
    url: str
    title: str
    status: str = "active"
    resourceTrigger: List[Dict[str, Any]]
    eventTrigger: Optional[List[Dict[str, Any]]] = None
    canFilterBy: Optional[List[Dict[str, Any]]] = None
    notificationShape: Optional[List[Dict[str, Any]]] = None

class SearchSubscriptionTopicInput(BaseModel):
    """Search parameters for SubscriptionTopic resource."""
    url: Optional[str] = None
    status: Optional[str] = None
    resource: Optional[str] = None

class CreateSubscriptionInput(BaseModel):
    """Input model for Subscription resource."""
    status: str = "requested"
    end: Optional[str] = None
    reason: str
    topic: str
    channelType: str
    endpoint: Optional[str] = None
    header: Optional[List[str]] = None
    heartbeat: Optional[int] = None
    content: Optional[str] = None
    contentType: Optional[str] = None

class SearchSubscriptionInput(BaseModel):
    """Search parameters for Subscription resource."""
    status: Optional[str] = None
    topic: Optional[str] = None
    type: Optional[str] = None

# === Critical Workflow Resources ===

class CreateServiceRequestInput(BaseModel):
    """Input model for ServiceRequest resource."""
    status: str
    intent: str
    category: Optional[List[Dict[str, Any]]] = None
    priority: Optional[str] = None
    code: Dict[str, Any]
    orderDetail: Optional[List[Dict[str, Any]]] = None
    quantityQuantity: Optional[Dict[str, Any]] = None
    quantityRatio: Optional[Dict[str, Any]] = None
    quantityRange: Optional[Dict[str, Any]] = None
    subject: Dict[str, str]
    encounter: Optional[Dict[str, str]] = None
    occurrenceDateTime: Optional[str] = None
    occurrencePeriod: Optional[Dict[str, str]] = None
    occurrenceTiming: Optional[Dict[str, Any]] = None
    asNeededBoolean: Optional[bool] = None
    asNeededCodeableConcept: Optional[Dict[str, Any]] = None
    authoredOn: Optional[str] = None
    requester: Optional[Dict[str, str]] = None
    performerType: Optional[Dict[str, Any]] = None
    performer: Optional[Dict[str, str]] = None
    locationCode: Optional[List[Dict[str, Any]]] = None
    locationReference: Optional[List[Dict[str, str]]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    reasonReference: Optional[List[Dict[str, str]]] = None
    supportingInfo: Optional[List[Dict[str, str]]] = None
    specimen: Optional[List[Dict[str, str]]] = None
    bodySite: Optional[List[Dict[str, Any]]] = None
    note: Optional[List[Dict[str, Any]]] = None
    patientInstruction: Optional[str] = None

class SearchServiceRequestInput(BaseModel):
    """Search parameters for ServiceRequest resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    code: Optional[str] = None
    status: Optional[str] = None
    intent: Optional[str] = None
    category: Optional[str] = None
    authored: Optional[str] = None
    requester: Optional[str] = None
    performer: Optional[str] = None

class CreateTaskInput(BaseModel):
    """Input model for Task resource."""
    status: str
    statusReason: Optional[Dict[str, Any]] = None
    businessStatus: Optional[Dict[str, Any]] = None
    intent: str
    priority: Optional[str] = None
    code: Optional[Dict[str, Any]] = None
    description: Optional[str] = None
    focus: Optional[Dict[str, str]] = None
    for_: Optional[Dict[str, str]] = Field(None, alias="for")
    encounter: Optional[Dict[str, str]] = None
    executionPeriod: Optional[Dict[str, str]] = None
    authoredOn: Optional[str] = None
    lastModified: Optional[str] = None
    requester: Optional[Dict[str, str]] = None
    performerType: Optional[List[Dict[str, Any]]] = None
    owner: Optional[Dict[str, str]] = None
    location: Optional[Dict[str, str]] = None
    reasonCode: Optional[Dict[str, Any]] = None
    reasonReference: Optional[Dict[str, str]] = None
    insurance: Optional[List[Dict[str, str]]] = None
    note: Optional[List[Dict[str, Any]]] = None
    relevantHistory: Optional[List[Dict[str, str]]] = None
    restriction: Optional[Dict[str, Any]] = None
    input: Optional[List[Dict[str, Any]]] = None
    output: Optional[List[Dict[str, Any]]] = None

class SearchTaskInput(BaseModel):
    """Search parameters for Task resource."""
    status: Optional[str] = None
    businessStatus: Optional[str] = None
    code: Optional[str] = None
    focus: Optional[str] = None
    patient: Optional[str] = None
    subject: Optional[str] = None
    encounter: Optional[str] = None
    owner: Optional[str] = None
    requester: Optional[str] = None
    performer: Optional[str] = None
    priority: Optional[str] = None
    authored: Optional[str] = None
    modified: Optional[str] = None

class CreateCommunicationInput(BaseModel):
    """Input model for Communication resource."""
    status: str
    statusReason: Optional[Dict[str, Any]] = None
    category: Optional[List[Dict[str, Any]]] = None
    priority: Optional[str] = None
    medium: Optional[List[Dict[str, Any]]] = None
    subject: Optional[Dict[str, str]] = None
    topic: Optional[Dict[str, Any]] = None
    about: Optional[List[Dict[str, str]]] = None
    encounter: Optional[Dict[str, str]] = None
    sent: Optional[str] = None
    received: Optional[str] = None
    recipient: Optional[List[Dict[str, str]]] = None
    sender: Optional[Dict[str, str]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    reasonReference: Optional[List[Dict[str, str]]] = None
    payload: Optional[List[Dict[str, Any]]] = None
    note: Optional[List[Dict[str, Any]]] = None

class SearchCommunicationInput(BaseModel):
    """Search parameters for Communication resource."""
    subject: Optional[str] = None
    patient: Optional[str] = None
    sender: Optional[str] = None
    recipient: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    sent: Optional[str] = None
    received: Optional[str] = None
    encounter: Optional[str] = None

class CreateCommunicationRequestInput(BaseModel):
    """Input model for CommunicationRequest resource."""
    status: str
    statusReason: Optional[Dict[str, Any]] = None
    category: Optional[List[Dict[str, Any]]] = None
    priority: Optional[str] = None
    doNotPerform: Optional[bool] = None
    medium: Optional[List[Dict[str, Any]]] = None
    subject: Optional[Dict[str, str]] = None
    about: Optional[List[Dict[str, str]]] = None
    encounter: Optional[Dict[str, str]] = None
    payload: Optional[List[Dict[str, Any]]] = None
    occurrenceDateTime: Optional[str] = None
    occurrencePeriod: Optional[Dict[str, str]] = None
    authoredOn: Optional[str] = None
    requester: Optional[Dict[str, str]] = None
    recipient: Optional[List[Dict[str, str]]] = None
    sender: Optional[Dict[str, str]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    reasonReference: Optional[List[Dict[str, str]]] = None
    note: Optional[List[Dict[str, Any]]] = None

class SearchCommunicationRequestInput(BaseModel):
    """Search parameters for CommunicationRequest resource."""
    subject: Optional[str] = None
    patient: Optional[str] = None
    requester: Optional[str] = None
    recipient: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    authored: Optional[str] = None
    encounter: Optional[str] = None

# === Clinical Resource Schemas ===

class CreateClinicalImpressionInput(BaseModel):
    """Input model for ClinicalImpression resource."""
    status: str
    patient_id: str
    subject: Optional[Dict[str, str]] = None
    assessor: Optional[Dict[str, str]] = None
    problem: Optional[List[Dict[str, str]]] = None
    effective: Optional[Dict[str, Any]] = None
    date: Optional[str] = None
    protocol: Optional[List[str]] = None
    summary: Optional[str] = None
    finding: Optional[List[Dict[str, Any]]] = None
    prognosisCodeableConcept: Optional[List[Dict[str, Any]]] = None
    prognosisReference: Optional[List[Dict[str, str]]] = None
    supportingInfo: Optional[List[Dict[str, str]]] = None
    note: Optional[List[Dict[str, Any]]] = None

class SearchClinicalImpressionInput(BaseModel):
    """Search parameters for ClinicalImpression resource."""
    patient: Optional[str] = None
    assessor: Optional[str] = None
    problem: Optional[str] = None
    status: Optional[str] = None
    date: Optional[str] = None

class CreateFamilyMemberHistoryInput(BaseModel):
    """Input model for FamilyMemberHistory resource."""
    patient_id: str
    status: str = "partial"
    relationship: Dict[str, Any]
    sex: Optional[Dict[str, Any]] = None
    date: Optional[str] = None
    name: Optional[str] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    reasonReference: Optional[List[Dict[str, str]]] = None
    note: Optional[List[Dict[str, Any]]] = None
    condition: Optional[List[Dict[str, Any]]] = None

class SearchFamilyMemberHistoryInput(BaseModel):
    """Search parameters for FamilyMemberHistory resource."""
    patient: Optional[str] = None
    relationship: Optional[str] = None
    sex: Optional[str] = None
    code: Optional[str] = None

class CreateMolecularSequenceInput(BaseModel):
    """Input model for MolecularSequence resource."""
    patient_id: str
    type: Optional[str] = None
    coordinateSystem: int = 0
    patient: Optional[Dict[str, str]] = None
    specimen: Optional[Dict[str, str]] = None
    device: Optional[Dict[str, str]] = None
    performer: Optional[Dict[str, str]] = None
    quantity: Optional[Dict[str, Any]] = None
    referenceSeq: Optional[Dict[str, Any]] = None
    variant: Optional[List[Dict[str, Any]]] = None
    quality: Optional[List[Dict[str, Any]]] = None
    repository: Optional[List[Dict[str, Any]]] = None
    pointer: Optional[List[Dict[str, str]]] = None

class SearchMolecularSequenceInput(BaseModel):
    """Search parameters for MolecularSequence resource."""
    patient: Optional[str] = None
    type: Optional[str] = None
    chromosome: Optional[str] = None
    variant_id: Optional[str] = None

class CreateSpecimenInput(BaseModel):
    """Input model for Specimen resource."""
    patient_id: str
    type: Dict[str, Any]
    subject: Optional[Dict[str, str]] = None
    receivedTime: Optional[str] = None
    parent: Optional[List[Dict[str, str]]] = None
    request: Optional[List[Dict[str, str]]] = None
    collection: Optional[Dict[str, Any]] = None
    processing: Optional[List[Dict[str, Any]]] = None
    container: Optional[List[Dict[str, Any]]] = None
    note: Optional[List[Dict[str, Any]]] = None
    condition: Optional[List[Dict[str, Any]]] = None

class SearchSpecimenInput(BaseModel):
    """Search parameters for Specimen resource."""
    patient: Optional[str] = None
    type: Optional[str] = None
    collector: Optional[str] = None
    container: Optional[str] = None

class CreateBodyStructureInput(BaseModel):
    """Input model for BodyStructure resource."""
    patient_id: str
    location: Optional[Dict[str, Any]] = None
    locationQualifier: Optional[List[Dict[str, Any]]] = None
    description: Optional[str] = None
    image: Optional[List[Dict[str, Any]]] = None
    morphology: Optional[Dict[str, Any]] = None
    includedStructure: List[Dict[str, Any]]

class SearchBodyStructureInput(BaseModel):
    """Search parameters for BodyStructure resource."""
    patient: Optional[str] = None
    location: Optional[str] = None
    morphology: Optional[str] = None

# === Diagnostics Resource Schemas ===

class CreateImagingStudyInput(BaseModel):
    """Input model for ImagingStudy resource."""
    patient_id: str
    status: str = "registered"
    subject: Optional[Dict[str, str]] = None
    encounter: Optional[Dict[str, str]] = None
    started: Optional[str] = None
    basedOn: Optional[List[Dict[str, str]]] = None
    referrer: Optional[Dict[str, str]] = None
    interpreter: Optional[List[Dict[str, str]]] = None
    endpoint: Optional[List[Dict[str, str]]] = None
    numberOfSeries: Optional[int] = None
    numberOfInstances: Optional[int] = None
    procedure: Optional[List[Dict[str, Any]]] = None
    location: Optional[Dict[str, str]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    reasonReference: Optional[List[Dict[str, str]]] = None
    note: Optional[List[Dict[str, Any]]] = None
    series: List[Dict[str, Any]]

class SearchImagingStudyInput(BaseModel):
    """Search parameters for ImagingStudy resource."""
    patient: Optional[str] = None
    started: Optional[str] = None
    modality: Optional[str] = None
    bodysite: Optional[str] = None
    status: Optional[str] = None

class CreateMediaInput(BaseModel):
    """Input model for Media resource."""
    patient_id: str
    status: str = "preparation"
    type: Optional[Dict[str, Any]] = None
    modality: Optional[Dict[str, Any]] = None
    view: Optional[Dict[str, Any]] = None
    subject: Optional[Dict[str, str]] = None
    encounter: Optional[Dict[str, str]] = None
    created: Optional[Union[str, Dict[str, Any]]] = None
    issued: Optional[str] = None
    operator: Optional[Dict[str, str]] = None
    basedOn: Optional[List[Dict[str, str]]] = None
    deviceName: Optional[str] = None
    height: Optional[int] = None
    width: Optional[int] = None
    frames: Optional[int] = None
    duration: Optional[float] = None
    content: Dict[str, Any]

class SearchMediaInput(BaseModel):
    """Search parameters for Media resource."""
    patient: Optional[str] = None
    created: Optional[str] = None
    type: Optional[str] = None
    modality: Optional[str] = None
    view: Optional[str] = None

# === Medication Knowledge Resource Schemas ===

class CreateMedicationKnowledgeInput(BaseModel):
    """Input model for MedicationKnowledge resource."""
    code: Optional[Dict[str, Any]] = None
    status: str = "active"
    manufacturer: Optional[Dict[str, str]] = None
    doseForm: Optional[Dict[str, Any]] = None
    amount: Optional[Dict[str, Any]] = None
    synonym: Optional[List[str]] = None
    relatedMedicationKnowledge: Optional[List[Dict[str, Any]]] = None
    associatedMedication: Optional[List[Dict[str, str]]] = None
    productType: Optional[List[Dict[str, Any]]] = None
    monograph: Optional[List[Dict[str, Any]]] = None
    ingredient: Optional[List[Dict[str, Any]]] = None
    preparationInstruction: Optional[str] = None
    intendedRoute: Optional[List[Dict[str, Any]]] = None
    cost: Optional[List[Dict[str, Any]]] = None
    monitoringProgram: Optional[List[Dict[str, Any]]] = None
    administrationGuidelines: Optional[List[Dict[str, Any]]] = None
    medicineClassification: Optional[List[Dict[str, Any]]] = None
    packaging: Optional[List[Dict[str, Any]]] = None
    drugCharacteristic: Optional[List[Dict[str, Any]]] = None
    contraindication: Optional[List[Dict[str, str]]] = None
    regulatory: Optional[List[Dict[str, Any]]] = None
    kinetics: Optional[List[Dict[str, Any]]] = None

class SearchMedicationKnowledgeInput(BaseModel):
    """Search parameters for MedicationKnowledge resource."""
    code: Optional[str] = None
    status: Optional[str] = None
    manufacturer: Optional[str] = None
    doseForm: Optional[str] = None
    classification: Optional[str] = None
    ingredient: Optional[str] = None

# ...existing code...

# === Clinical Care Resources ===

class CreateEncounterInput(BaseModel):
    """Input model for Encounter resource."""
    status: str
    class_fhir: Dict[str, Any] = Field(..., alias="class")
    subject: Dict[str, str]
    participant: Optional[List[Dict[str, Any]]] = None
    period: Optional[Dict[str, str]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    serviceType: Optional[Dict[str, Any]] = None
    priority: Optional[Dict[str, Any]] = None
    diagnosis: Optional[List[Dict[str, Any]]] = None
    location: Optional[List[Dict[str, Any]]] = None

class SearchEncounterInput(BaseModel):
    """Search parameters for Encounter resource."""
    patient: Optional[str] = None
    date: Optional[str] = None
    status: Optional[str] = None
    type: Optional[str] = None
    practitioner: Optional[str] = None

class CreateConditionInput(BaseModel):
    """Input model for Condition resource."""
    code: Dict[str, Any]
    subject: Dict[str, str]
    clinicalStatus: Optional[Dict[str, Any]] = None
    verificationStatus: Optional[Dict[str, Any]] = None
    category: Optional[List[Dict[str, Any]]] = None
    severity: Optional[Dict[str, Any]] = None
    onsetDateTime: Optional[str] = None
    recordedDate: Optional[str] = None
    asserter: Optional[Dict[str, str]] = None
    evidence: Optional[List[Dict[str, Any]]] = None

class SearchConditionInput(BaseModel):
    """Search parameters for Condition resource."""
    patient: Optional[str] = None
    category: Optional[str] = None
    clinical_status: Optional[str] = None
    code: Optional[str] = None
    onset_date: Optional[str] = None

class CreateProcedureInput(BaseModel):
    """Input model for Procedure resource."""
    status: str
    code: Dict[str, Any]
    subject: Dict[str, str]
    performed: Union[str, Dict[str, str]]
    encounter: Optional[Dict[str, str]] = None
    recorder: Optional[Dict[str, str]] = None
    asserter: Optional[Dict[str, str]] = None
    performer: Optional[List[Dict[str, Any]]] = None
    location: Optional[Dict[str, str]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    outcome: Optional[Dict[str, Any]] = None
    report: Optional[List[Dict[str, str]]] = None
    complication: Optional[List[Dict[str, Any]]] = None
    followUp: Optional[List[Dict[str, Any]]] = None
    note: Optional[List[Dict[str, Any]]] = None

class SearchProcedureInput(BaseModel):
    """Search parameters for Procedure resource."""
    patient: Optional[str] = None
    date: Optional[str] = None
    code: Optional[str] = None
    performer: Optional[str] = None
    status: Optional[str] = None

class CreateCarePlanInput(BaseModel):
    """Input model for CarePlan resource."""
    status: str
    intent: str
    subject: Dict[str, str]
    category: Optional[List[Dict[str, Any]]] = None
    title: Optional[str] = None
    description: Optional[str] = None
    period: Optional[Dict[str, str]] = None
    created: Optional[str] = None
    author: Optional[Dict[str, str]] = None
    contributor: Optional[List[Dict[str, str]]] = None
    careTeam: Optional[List[Dict[str, str]]] = None
    addresses: Optional[List[Dict[str, str]]] = None
    goal: Optional[List[Dict[str, str]]] = None
    activity: Optional[List[Dict[str, Any]]] = None

class SearchCarePlanInput(BaseModel):
    """Search parameters for CarePlan resource."""
    patient: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    date: Optional[str] = None
    condition: Optional[str] = None

class CreateGoalInput(BaseModel):
    """Input model for Goal resource."""
    lifecycleStatus: str
    description: Dict[str, Any]
    subject: Dict[str, str]
    startDate: Optional[str] = None
    target: Optional[List[Dict[str, Any]]] = None
    category: Optional[List[Dict[str, Any]]] = None
    priority: Optional[Dict[str, Any]] = None
    achievementStatus: Optional[Dict[str, Any]] = None
    statusDate: Optional[str] = None
    statusReason: Optional[str] = None
    addresses: Optional[List[Dict[str, str]]] = None
    note: Optional[List[Dict[str, Any]]] = None

class SearchGoalInput(BaseModel):
    """Search parameters for Goal resource."""
    patient: Optional[str] = None
    lifecycle_status: Optional[str] = None
    achievement_status: Optional[str] = None
    start_date: Optional[str] = None
    category: Optional[str] = None

# === Additional Clinical Resources ===

class CreateAllergyIntoleranceInput(BaseModel):
    """Input model for AllergyIntolerance resource."""
    patient: Dict[str, str]
    code: Dict[str, Any]
    clinicalStatus: Optional[Dict[str, Any]] = None
    verificationStatus: Optional[Dict[str, Any]] = None
    type: Optional[str] = None
    category: Optional[List[str]] = None
    criticality: Optional[str] = None
    recordedDate: Optional[str] = None
    recorder: Optional[Dict[str, str]] = None
    asserter: Optional[Dict[str, str]] = None
    lastOccurrence: Optional[str] = None
    note: Optional[List[Dict[str, Any]]] = None
    reaction: Optional[List[Dict[str, Any]]] = None

class SearchAllergyIntoleranceInput(BaseModel):
    """Search parameters for AllergyIntolerance resource."""
    patient: Optional[str] = None
    clinical_status: Optional[str] = None
    category: Optional[str] = None
    code: Optional[str] = None
    type: Optional[str] = None

class CreateImmunizationInput(BaseModel):
    """Input model for Immunization resource."""
    status: str
    vaccineCode: Dict[str, Any]
    patient: Dict[str, str]
    occurrence: Union[str, Dict[str, str]]
    primarySource: bool
    location: Optional[Dict[str, str]] = None
    manufacturer: Optional[Dict[str, str]] = None
    lotNumber: Optional[str] = None
    expirationDate: Optional[str] = None
    site: Optional[Dict[str, Any]] = None
    route: Optional[Dict[str, Any]] = None
    doseQuantity: Optional[Dict[str, Any]] = None
    performer: Optional[List[Dict[str, Any]]] = None
    note: Optional[List[Dict[str, Any]]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    education: Optional[List[Dict[str, Any]]] = None
    programEligibility: Optional[List[Dict[str, Any]]] = None
    fundingSource: Optional[Dict[str, Any]] = None

class SearchImmunizationInput(BaseModel):
    """Search parameters for Immunization resource."""
    patient: Optional[str] = None
    date: Optional[str] = None
    status: Optional[str] = None
    vaccine_code: Optional[str] = None
    lot_number: Optional[str] = None

# === Location and Device Resources ===

class CreateLocationInput(BaseModel):
    """Input model for Location resource."""
    status: Optional[str] = None
    name: str
    description: Optional[str] = None
    mode: Optional[str] = None
    type: Optional[List[Dict[str, Any]]] = None
    telecom: Optional[List[Dict[str, Any]]] = None
    address: Optional[Dict[str, Any]] = None
    physicalType: Optional[Dict[str, Any]] = None
    position: Optional[Dict[str, Any]] = None
    managingOrganization: Optional[Dict[str, str]] = None
    partOf: Optional[Dict[str, str]] = None
    hoursOfOperation: Optional[List[Dict[str, Any]]] = None
    availabilityExceptions: Optional[str] = None

class SearchLocationInput(BaseModel):
    """Search parameters for Location resource."""
    name: Optional[str] = None
    address: Optional[str] = None
    organization: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None

class CreateDeviceInput(BaseModel):
    """Input model for Device resource."""
    status: Optional[str] = None
    manufacturer: Optional[str] = None
    deviceName: Optional[List[Dict[str, Any]]] = None
    type: Optional[Dict[str, Any]] = None
    modelNumber: Optional[str] = None
    partNumber: Optional[str] = None
    serialNumber: Optional[str] = None
    owner: Optional[Dict[str, str]] = None
    location: Optional[Dict[str, str]] = None
    patient: Optional[Dict[str, str]] = None
    note: Optional[List[Dict[str, Any]]] = None
    safety: Optional[List[Dict[str, Any]]] = None

class SearchDeviceInput(BaseModel):
    """Search parameters for Device resource."""
    patient: Optional[str] = None
    type: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    status: Optional[str] = None

# === Financial Resources ===

class CreateCoverageInput(BaseModel):
    """Input model for Coverage resource."""
    status: str
    subscriber: Dict[str, str]
    subscriberId: Optional[str] = None
    beneficiary: Dict[str, str]
    dependent: Optional[str] = None
    relationship: Dict[str, Any]
    period: Optional[Dict[str, str]] = None
    payor: List[Dict[str, str]]
    class_info: Optional[List[Dict[str, Any]]] = Field(None, alias="class")
    order: Optional[int] = None
    network: Optional[str] = None
    costToBeneficiary: Optional[List[Dict[str, Any]]] = None

class SearchCoverageInput(BaseModel):
    """Search parameters for Coverage resource."""
    patient: Optional[str] = None
    payor: Optional[str] = None
    subscriber: Optional[str] = None
    beneficiary: Optional[str] = None
    status: Optional[str] = None

class CreateClaimInput(BaseModel):
    """Input model for Claim resource."""
    status: str
    type: Dict[str, Any]
    use: str
    patient: Dict[str, str]
    billablePeriod: Optional[Dict[str, str]] = None
    created: str
    provider: Dict[str, str]
    priority: Dict[str, Any]
    fundsReserve: Optional[Dict[str, Any]] = None
    insurance: List[Dict[str, Any]]
    item: List[Dict[str, Any]]
    total: Optional[Dict[str, Any]] = None

class SearchClaimInput(BaseModel):
    """Search parameters for Claim resource."""
    patient: Optional[str] = None
    provider: Optional[str] = None
    insurer: Optional[str] = None
    created: Optional[str] = None
    status: Optional[str] = None

# ...existing code...

# ...existing code...

# === Terminology Resource Schemas ===

class CreateValueSetInput(BaseModel):
    """Input model for ValueSet resource."""
    url: str
    name: str
    title: Optional[str] = None
    status: str = "draft"
    experimental: Optional[bool] = None
    date: Optional[str] = None
    publisher: Optional[str] = None
    contact: Optional[List[Dict[str, Any]]] = None
    description: Optional[str] = None
    useContext: Optional[List[Dict[str, Any]]] = None
    jurisdiction: Optional[List[Dict[str, Any]]] = None
    immutable: Optional[bool] = None
    purpose: Optional[str] = None
    copyright: Optional[str] = None
    compose: Optional[Dict[str, Any]] = None
    expansion: Optional[Dict[str, Any]] = None

class SearchValueSetInput(BaseModel):
    """Search parameters for ValueSet resource."""
    url: Optional[str] = None
    name: Optional[str] = None
    title: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None

class CreateCodeSystemInput(BaseModel):
    """Input model for CodeSystem resource."""
    url: str
    name: str
    title: Optional[str] = None
    status: str = "draft"
    experimental: Optional[bool] = None
    date: Optional[str] = None
    publisher: Optional[str] = None
    contact: Optional[List[Dict[str, Any]]] = None
    description: Optional[str] = None
    useContext: Optional[List[Dict[str, Any]]] = None
    jurisdiction: Optional[List[Dict[str, Any]]] = None
    purpose: Optional[str] = None
    copyright: Optional[str] = None
    caseSensitive: Optional[bool] = None
    valueSet: Optional[str] = None
    hierarchyMeaning: Optional[str] = None
    compositional: Optional[bool] = None
    content: str
    supplements: Optional[str] = None
    count: Optional[int] = None
    concept: Optional[List[Dict[str, Any]]] = None

class SearchCodeSystemInput(BaseModel):
    """Search parameters for CodeSystem resource."""
    url: Optional[str] = None
    name: Optional[str] = None
    title: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None


class CreateConceptMapInput(BaseModel):
    """Input model for ConceptMap resource."""
    url: str
    name: str
    title: Optional[str] = None
    status: str = "draft"
    experimental: Optional[bool] = None
    date: Optional[str] = None
    publisher: Optional[str] = None
    contact: Optional[List[Dict[str, Any]]] = None
    description: Optional[str] = None
    useContext: Optional[List[Dict[str, Any]]] = None
    jurisdiction: Optional[List[Dict[str, Any]]] = None
    purpose: Optional[str] = None
    copyright: Optional[str] = None
    sourceUri: Optional[str] = None
    sourceCanonical: Optional[str] = None
    targetUri: Optional[str] = None
    targetCanonical: Optional[str] = None
    group: Optional[List[Dict[str, Any]]] = None


class SearchConceptMapInput(BaseModel):
    """Search parameters for ConceptMap resource."""
    url: Optional[str] = None
    name: Optional[str] = None
    title: Optional[str] = None
    status: Optional[str] = None
    source: Optional[str] = None
    target: Optional[str] = None
    description: Optional[str] = None


# === Additional Administrative Resource Schemas ===

class CreatePractitionerRoleInput(BaseModel):
    """Input model for PractitionerRole resource."""
    practitioner: Optional[Dict[str, str]] = None
    organization: Optional[Dict[str, str]] = None
    code: Optional[List[Dict[str, Any]]] = None
    specialty: Optional[List[Dict[str, Any]]] = None
    location: Optional[List[Dict[str, str]]] = None
    healthcareService: Optional[List[Dict[str, str]]] = None
    telecom: Optional[List[Dict[str, Any]]] = None
    availableTime: Optional[List[Dict[str, Any]]] = None
    notAvailable: Optional[List[Dict[str, Any]]] = None
    availabilityExceptions: Optional[str] = None
    period: Optional[Dict[str, str]] = None

class SearchPractitionerRoleInput(BaseModel):
    """Search parameters for PractitionerRole resource."""
    practitioner: Optional[str] = None
    organization: Optional[str] = None
    specialty: Optional[str] = None
    service: Optional[str] = None
    location: Optional[str] = None

class CreateAppointmentResponseInput(BaseModel):
    """Input model for AppointmentResponse resource."""
    appointment: Dict[str, str]
    actor: Dict[str, str]
    participantType: Optional[List[Dict[str, Any]]] = None
    participantStatus: str
    comment: Optional[str] = None
    start: Optional[str] = None
    end: Optional[str] = None

class SearchAppointmentResponseInput(BaseModel):
    """Search parameters for AppointmentResponse resource."""
    appointment: Optional[str] = None
    actor: Optional[str] = None
    status: Optional[str] = None

class CreateSubstanceInput(BaseModel):
    """Input model for Substance resource."""
    status: Optional[str] = None
    category: Optional[List[Dict[str, Any]]] = None
    code: Dict[str, Any]
    description: Optional[str] = None
    instance: Optional[List[Dict[str, Any]]] = None
    ingredient: Optional[List[Dict[str, Any]]] = None

class SearchSubstanceInput(BaseModel):
    """Search parameters for Substance resource."""
    code: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None

# === Additional Clinical Resource Schemas ===

class CreateServiceRequestInput(BaseModel):
    """Input model for ServiceRequest resource."""
    status: str
    intent: str
    code: Dict[str, Any]
    subject: Dict[str, str]
    priority: Optional[str] = None
    doNotPerform: Optional[bool] = None
    occurrence: Optional[Union[str, Dict[str, Any]]] = None
    asNeeded: Optional[Union[bool, Dict[str, Any]]] = None
    requester: Optional[Dict[str, str]] = None
    performerType: Optional[Dict[str, Any]] = None
    performer: Optional[List[Dict[str, str]]] = None
    locationCode: Optional[List[Dict[str, Any]]] = None
    locationReference: Optional[List[Dict[str, str]]] = None
    reasonCode: Optional[List[Dict[str, Any]]] = None
    reasonReference: Optional[List[Dict[str, str]]] = None
    insurance: Optional[List[Dict[str, str]]] = None
    supportingInfo: Optional[List[Dict[str, str]]] = None
    specimen: Optional[List[Dict[str, str]]] = None
    bodySite: Optional[List[Dict[str, Any]]] = None
    note: Optional[List[Dict[str, Any]]] = None
    patientInstruction: Optional[str] = None
    relevantHistory: Optional[List[Dict[str, str]]] = None

class SearchServiceRequestInput(BaseModel):
    """Search parameters for ServiceRequest resource."""
    patient: Optional[str] = None
    status: Optional[str] = None
    code: Optional[str] = None
    requester: Optional[str] = None
    performer: Optional[str] = None

# === Additional Financial Resource Schemas ===

class CreateEligibilityRequestInput(BaseModel):
    """Input model for EligibilityRequest (CoverageEligibilityRequest) resource."""
    status: str
    purpose: List[str]
    patient: Dict[str, str]
    servicedPeriod: Optional[Dict[str, str]] = None
    created: str
    enterer: Optional[Dict[str, str]] = None
    provider: Optional[Dict[str, str]] = None
    insurer: Dict[str, str]
    facility: Optional[Dict[str, str]] = None
    insurance: List[Dict[str, Any]]
    item: Optional[List[Dict[str, Any]]] = None

class SearchEligibilityRequestInput(BaseModel):
    """Search parameters for EligibilityRequest resource."""
    patient: Optional[str] = None
    provider: Optional[str] = None
    insurer: Optional[str] = None
    status: Optional[str] = None

class CreateEligibilityResponseInput(BaseModel):
    """Input model for EligibilityResponse (CoverageEligibilityResponse) resource."""
    status: str
    purpose: List[str]
    patient: Dict[str, str]
    created: str
    request: Dict[str, str]
    outcome: str
    disposition: Optional[str] = None
    insurer: Dict[str, str]
    insurance: Optional[List[Dict[str, Any]]] = None
    preAuthRef: Optional[str] = None
    form: Optional[Dict[str, Any]] = None
    error: Optional[List[Dict[str, Any]]] = None

class SearchEligibilityResponseInput(BaseModel):
    """Search parameters for EligibilityResponse resource."""
    request: Optional[str] = None
    patient: Optional[str] = None
    insurer: Optional[str] = None
    status: Optional[str] = None

class CreateExplanationOfBenefitInput(BaseModel):
    """Input model for ExplanationOfBenefit resource."""
    status: str
    type: Dict[str, Any]
    use: str
    patient: Dict[str, str]
    billablePeriod: Optional[Dict[str, str]] = None
    created: str
    insurer: Dict[str, str]
    provider: Dict[str, str]
    priority: Dict[str, Any]
    outcome: str
    insurance: List[Dict[str, Any]]
    item: List[Dict[str, Any]]
    total: List[Dict[str, Any]]
    payment: Optional[Dict[str, Any]] = None
    processNote: Optional[List[Dict[str, Any]]] = None

class SearchExplanationOfBenefitInput(BaseModel):
    """Search parameters for ExplanationOfBenefit resource."""
    patient: Optional[str] = None
    provider: Optional[str] = None
    insurer: Optional[str] = None
    claim: Optional[str] = None
    created: Optional[str] = None

# === Additional Workflow Resource Schemas ===

class CreatePlanDefinitionInput(BaseModel):
    """Input model for PlanDefinition resource."""
    url: str
    name: str
    title: Optional[str] = None
    type: Optional[Dict[str, Any]] = None
    status: str
    experimental: Optional[bool] = None
    date: Optional[str] = None
    publisher: Optional[str] = None
    description: Optional[str] = None
    useContext: Optional[List[Dict[str, Any]]] = None
    jurisdiction: Optional[List[Dict[str, Any]]] = None
    goal: Optional[List[Dict[str, Any]]] = None
    action: Optional[List[Dict[str, Any]]] = None

class SearchPlanDefinitionInput(BaseModel):
    """Search parameters for PlanDefinition resource."""
    url: Optional[str] = None
    name: Optional[str] = None
    status: Optional[str] = None
    context: Optional[str] = None

class CreateMeasureInput(BaseModel):
    """Input model for Measure resource."""
    url: str
    name: str
    title: Optional[str] = None
    status: str
    experimental: Optional[bool] = None
    date: Optional[str] = None
    publisher: Optional[str] = None
    description: Optional[str] = None
    useContext: Optional[List[Dict[str, Any]]] = None
    jurisdiction: Optional[List[Dict[str, Any]]] = None
    scoring: Optional[Dict[str, Any]] = None
    group: Optional[List[Dict[str, Any]]] = None

class SearchMeasureInput(BaseModel):
    """Search parameters for Measure resource."""
    url: Optional[str] = None
    name: Optional[str] = None
    status: Optional[str] = None
    version: Optional[str] = None

class CreateMeasureReportInput(BaseModel):
    """Input model for MeasureReport resource."""
    status: str
    type: str
    measure: str
    subject: Optional[Dict[str, str]] = None
    date: Optional[str] = None
    reporter: Optional[Dict[str, str]] = None
    period: Dict[str, str]
    improvementNotation: Optional[Dict[str, Any]] = None
    group: Optional[List[Dict[str, Any]]] = None
    evaluatedResource: Optional[List[Dict[str, str]]] = None

class SearchMeasureReportInput(BaseModel):
    """Search parameters for MeasureReport resource."""
    measure: Optional[str] = None
    patient: Optional[str] = None
    status: Optional[str] = None
    type: Optional[str] = None


# === Import additional schemas from domain modules ===
# Domain modules may contain schemas not defined above
try:
    from .clinical import *  # noqa: F401, F403
except ImportError:
    pass

try:
    from .administrative import *  # noqa: F401, F403
except ImportError:
    pass

try:
    from .medication import *  # noqa: F401, F403
except ImportError:
    pass

try:
    from .documentation import *  # noqa: F401, F403
except ImportError:
    pass

try:
    from .workflow import *  # noqa: F401, F403
except ImportError:
    pass

try:
    from .financial import *  # noqa: F401, F403
except ImportError:
    pass

try:
    from .research import *  # noqa: F401, F403
except ImportError:
    pass

try:
    from .foundation import *  # noqa: F401, F403
except ImportError:
    pass
