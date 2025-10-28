"""Comprehensive FHIR R4B resource schemas for extended coverage.

This module expands resource coverage to include imaging, genetic, specimen,
device, immunization, and other specialized resource types per FHIR R4B spec.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# ============================================================================
# IMAGING & MEDIA (ImagingStudy, Media)
# ============================================================================

class SearchImagingStudyInput(BaseModel):
    """Search for ImagingStudy resources."""
    patient_id: Optional[str] = Field(None, description="Patient ID to filter by")
    modality: Optional[str] = Field(None, description="Imaging modality (CT, MR, US, etc.)")
    started_after: Optional[str] = Field(None, description="Study date after this ISO datetime")
    started_before: Optional[str] = Field(None, description="Study date before this ISO datetime")
    limit: int = Field(50, description="Max results to return")


class CreateImagingStudyInput(BaseModel):
    """Create an ImagingStudy resource."""
    status: str = Field("available", description="Status of the study")
    modality: List[Dict[str, Any]] = Field(..., description="List of modalities used")
    subject: Dict[str, Any] = Field(..., description="Patient reference")
    started: Optional[str] = Field(None, description="When the study was started")
    endpoint: Optional[List[Dict[str, Any]]] = Field(None, description="Endpoints for accessing images")
    series: Optional[List[Dict[str, Any]]] = Field(None, description="Series in the study")
    note: Optional[str] = Field(None, description="Notes about the study")


class CreateMediaInput(BaseModel):
    """Create a Media resource."""
    type: str = Field(..., description="photo or video")
    content: Dict[str, Any] = Field(..., description="Attachment with media content")
    subject: Optional[Dict[str, Any]] = Field(None, description="Subject of the media")


class SearchMediaInput(BaseModel):
    """Search for Media resources."""
    subject_id: Optional[str] = Field(None, description="Subject ID")
    type: Optional[str] = Field(None, description="photo or video")
    limit: int = Field(50)


# ============================================================================
# SPECIMEN & SPECIMEN COLLECTION
# ============================================================================

class CreateSpecimenInput(BaseModel):
    """Create a Specimen resource."""
    status: str = Field("available", description="Status: available, unavailable, unsatisfactory, entered-in-error")
    type: Dict[str, Any] = Field(..., description="Type of specimen")
    subject: Dict[str, Any] = Field(..., description="Subject (patient) reference")
    received_time: Optional[str] = Field(None, description="When specimen was received (ISO datetime)")
    collection: Optional[Dict[str, Any]] = Field(None, description="Collection details")
    container: Optional[List[Dict[str, Any]]] = Field(None, description="Container information")
    note: Optional[str] = Field(None, description="Notes about specimen")


class SearchSpecimenInput(BaseModel):
    """Search for Specimen resources."""
    subject_id: Optional[str] = Field(None, description="Subject ID")
    specimen_type: Optional[str] = Field(None, description="Specimen type code")
    status: Optional[str] = Field(None, description="Specimen status")
    limit: int = Field(50)


# ============================================================================
# DEVICE & DEVICE METRIC
# ============================================================================

class CreateDeviceInput(BaseModel):
    """Create a Device resource."""
    type: Dict[str, Any] = Field(..., description="Device type coding")
    manufacturer: Optional[str] = Field(None, description="Manufacturer name")
    model_number: Optional[str] = Field(None, description="Model number")
    serial_number: Optional[str] = Field(None, description="Serial number")
    status: str = Field("active", description="Device status")
    patient: Optional[Dict[str, Any]] = Field(None, description="Owner (patient) reference")


class SearchDeviceInput(BaseModel):
    """Search for Device resources."""
    device_type: Optional[str] = Field(None, description="Device type code")
    manufacturer: Optional[str] = Field(None, description="Manufacturer name")
    patient_id: Optional[str] = Field(None, description="Patient/owner ID")
    status: Optional[str] = Field(None, description="Device status")
    limit: int = Field(50)


class CreateDeviceMetricInput(BaseModel):
    """Create a DeviceMetric resource."""
    type: Dict[str, Any] = Field(..., description="Metric type (observations)")
    device: Dict[str, Any] = Field(..., description="Reference to Device")
    operational_status: Optional[str] = Field(None, description="on, off, standby, etc.")
    color: Optional[str] = Field(None, description="Color of the metric indicator")


class SearchDeviceMetricInput(BaseModel):
    """Search for DeviceMetric resources."""
    device_id: Optional[str] = Field(None, description="Device ID")
    metric_type: Optional[str] = Field(None, description="Metric type code")
    limit: int = Field(50)


# ============================================================================
# IMMUNIZATION & IMMUNIZATION EVALUATION
# ============================================================================

class CreateImmunizationInput(BaseModel):
    """Create an Immunization resource."""
    status: str = Field("completed", description="Status: completed, entered-in-error, etc.")
    vaccine_code: Dict[str, Any] = Field(..., description="Vaccine coding")
    patient: Dict[str, Any] = Field(..., description="Patient reference")
    occurrence_date: str = Field(..., description="Vaccination date (ISO datetime or date)")
    recorded_date: Optional[str] = Field(None, description="When recorded")
    performer: Optional[List[Dict[str, Any]]] = Field(None, description="Who performed vaccination")
    location: Optional[Dict[str, Any]] = Field(None, description="Location of vaccination")
    lot_number: Optional[str] = Field(None, description="Lot number of vaccine")
    expiration_date: Optional[str] = Field(None, description="Vaccine expiration date")
    note: Optional[str] = Field(None, description="Vaccination notes")


class SearchImmunizationInput(BaseModel):
    """Search for Immunization resources."""
    patient_id: str = Field(..., description="Patient ID")
    vaccine_code: Optional[str] = Field(None, description="Vaccine code")
    date_after: Optional[str] = Field(None, description="Vaccination after this date")
    date_before: Optional[str] = Field(None, description="Vaccination before this date")
    limit: int = Field(50)


class CreateImmunizationEvaluationInput(BaseModel):
    """Create an ImmunizationEvaluation resource."""
    immunization_event: Dict[str, Any] = Field(..., description="Reference to Immunization")
    target_disease: Dict[str, Any] = Field(..., description="Target disease coding")
    dose_status: Dict[str, Any] = Field(..., description="Dose status (valid, invalid, etc.)")
    date: Optional[str] = Field(None, description="Evaluation date")


# ============================================================================
# GENETIC RESOURCES (GeneticProfile, Sequence, MolecularSequence)
# ============================================================================

class CreateMolecularSequenceInput(BaseModel):
    """Create a MolecularSequence resource."""
    sequence_type: str = Field(..., description="DNA, RNA, or protein")
    patient: Optional[Dict[str, Any]] = Field(None, description="Patient reference")
    specimen: Optional[Dict[str, Any]] = Field(None, description="Specimen reference")
    device: Optional[Dict[str, Any]] = Field(None, description="Sequencing device")
    performer: Optional[Dict[str, Any]] = Field(None, description="Who performed sequencing")
    quantity: Optional[Dict[str, Any]] = Field(None, description="Sequence quantity")
    reference_seq: Optional[Dict[str, Any]] = Field(None, description="Reference sequence info")
    variant: Optional[List[Dict[str, Any]]] = Field(None, description="Variant data")


class SearchMolecularSequenceInput(BaseModel):
    """Search for MolecularSequence resources."""
    patient_id: Optional[str] = Field(None, description="Patient ID")
    specimen_id: Optional[str] = Field(None, description="Specimen ID")
    sequence_type: Optional[str] = Field(None, description="DNA, RNA, or protein")
    limit: int = Field(50)


# ============================================================================
# GOAL & CARE COORDINATION
# ============================================================================

class CreateGoalInput(BaseModel):
    """Create a Goal resource."""
    lifecycle_status: str = Field("proposed", description="proposed, planned, accepted, active, on-hold, completed, cancelled, entered-in-error")
    description: Dict[str, Any] = Field(..., description="Goal description text/coding")
    subject: Dict[str, Any] = Field(..., description="Patient reference")
    start_date: Optional[str] = Field(None, description="When goal should be started (ISO date)")
    target: Optional[List[Dict[str, Any]]] = Field(None, description="Target outcomes")
    priority: Optional[str] = Field(None, description="high, medium, low")
    note: Optional[str] = Field(None, description="Comments on goal")


class SearchGoalInput(BaseModel):
    """Search for Goal resources."""
    patient_id: str = Field(..., description="Patient ID")
    status: Optional[str] = Field(None, description="Goal status")
    limit: int = Field(50)


# ============================================================================
# NUTRITION ORDER
# ============================================================================

class CreateNutritionOrderInput(BaseModel):
    """Create a NutritionOrder resource."""
    status: str = Field("proposed", description="proposed, draft, planned, requested, active, on-hold, completed, cancelled, entered-in-error")
    intent: str = Field("order", description="proposal, plan, or order")
    patient: Dict[str, Any] = Field(..., description="Patient reference")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Encounter reference")
    ordered_date: Optional[str] = Field(None, description="When order was created")
    orderer: Optional[Dict[str, Any]] = Field(None, description="Who ordered")
    allergy_intolerance: Optional[List[Dict[str, Any]]] = Field(None, description="Known allergies")
    food_preference_modifier: Optional[List[Dict[str, Any]]] = Field(None, description="Food preferences")
    exclude_food_modifier: Optional[List[Dict[str, Any]]] = Field(None, description="Foods to avoid")
    oral_diet: Optional[Dict[str, Any]] = Field(None, description="Oral diet specification")
    supplement: Optional[List[Dict[str, Any]]] = Field(None, description="Supplements")
    enteral_formula: Optional[Dict[str, Any]] = Field(None, description="Enteral formula specification")
    note: Optional[str] = Field(None, description="Notes")


class SearchNutritionOrderInput(BaseModel):
    """Search for NutritionOrder resources."""
    patient_id: str = Field(..., description="Patient ID")
    status: Optional[str] = Field(None, description="Order status")
    encounter_id: Optional[str] = Field(None, description="Encounter ID")
    limit: int = Field(50)


# ============================================================================
# SUPPLY REQUEST & DEVICE REQUEST
# ============================================================================

class CreateSupplyRequestInput(BaseModel):
    """Create a SupplyRequest resource."""
    status: str = Field("draft", description="draft, active, suspended, cancelled, completed, entered-in-error, unknown")
    item: Dict[str, Any] = Field(..., description="Item being requested")
    quantity: int = Field(..., description="Quantity requested")
    priority: Optional[str] = Field(None, description="routine, urgent, asap, stat")
    reason_code: Optional[List[Dict[str, Any]]] = Field(None, description="Why requested")
    requester: Optional[Dict[str, Any]] = Field(None, description="Who requested")


class CreateDeviceRequestInput(BaseModel):
    """Create a DeviceRequest resource."""
    status: str = Field("draft", description="draft, active, on-hold, revoked, completed, entered-in-error, unknown")
    intent: str = Field("order", description="proposal, plan, directive, or order")
    code_reference: Dict[str, Any] = Field(..., description="Device reference")
    subject: Dict[str, Any] = Field(..., description="Patient reference")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Encounter reference")
    authored_on: Optional[str] = Field(None, description="When authorized")
    requester: Optional[Dict[str, Any]] = Field(None, description="Who requested")


# ============================================================================
# BLOOD PRODUCT DONATION / TRANSFUSION
# ============================================================================

class CreateBiologicallyDerivedProductInput(BaseModel):
    """Create a BiologicallyDerivedProduct resource."""
    product_category: str = Field(..., description="organ, tissue, fluid, or cells")
    product_code: Optional[Dict[str, Any]] = Field(None, description="Product coding")
    status: Optional[str] = Field(None, description="available, unavailable, etc.")
    expirationDate: Optional[str] = Field(None, description="Expiration date")
    collection: Optional[Dict[str, Any]] = Field(None, description="Collection details")
    storageTempRequirements: Optional[Dict[str, Any]] = Field(None, description="Storage requirements")


# ============================================================================
# RESEARCH & CLINICAL TRIAL
# ============================================================================

class CreateResearchSubjectInput(BaseModel):
    """Create a ResearchSubject resource."""
    status: str = Field("candidate", description="candidate, enrolled, active, suspended, withdrawn, completed")
    study: Dict[str, Any] = Field(..., description="Reference to ResearchStudy")
    individual: Dict[str, Any] = Field(..., description="Subject (patient) reference")
    assigned_arm: Optional[str] = Field(None, description="Arm assignment")
    consent: Optional[Dict[str, Any]] = Field(None, description="Consent reference")


class CreateEvidenceInput(BaseModel):
    """Create an Evidence resource."""
    status: str = Field("draft", description="draft, active, retired, unknown")
    title: Optional[str] = Field(None, description="Evidence title")
    description: Optional[str] = Field(None, description="Evidence description")
    variable_type: Optional[str] = Field(None, description="Type of variable")


# ============================================================================
# COMMUNICATION & MESSAGING
# ============================================================================

class CreateCommunicationInput(BaseModel):
    """Create a Communication resource."""
    status: str = Field("preparation", description="preparation, in-progress, not-done, on-hold, stopped, completed, entered-in-error, unknown")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="Message category")
    subject: Optional[Dict[str, Any]] = Field(None, description="Subject (patient) reference")
    recipient: Optional[List[Dict[str, Any]]] = Field(None, description="Message recipients")
    sender: Optional[Dict[str, Any]] = Field(None, description="Message sender")
    sent: Optional[str] = Field(None, description="When sent (ISO datetime)")
    received: Optional[str] = Field(None, description="When received (ISO datetime)")
    payload: Optional[List[Dict[str, Any]]] = Field(None, description="Message content")
    note: Optional[str] = Field(None, description="Additional notes")


class SearchCommunicationInput(BaseModel):
    """Search for Communication resources."""
    subject_id: Optional[str] = Field(None, description="Subject ID")
    status: Optional[str] = Field(None, description="Communication status")
    sender_id: Optional[str] = Field(None, description="Sender ID")
    limit: int = Field(50)


class CreateCommunicationRequestInput(BaseModel):
    """Create a CommunicationRequest resource."""
    status: str = Field("draft", description="draft, active, on-hold, revoked, completed, entered-in-error, unknown")
    intent: str = Field("proposal", description="proposal, plan, or order")
    subject: Optional[Dict[str, Any]] = Field(None, description="Subject reference")
    recipient: Optional[List[Dict[str, Any]]] = Field(None, description="Recipients")
    requester: Optional[Dict[str, Any]] = Field(None, description="Who requested")
    note: Optional[str] = Field(None, description="Notes")


# ============================================================================
# COVERAGE & INSURANCE
# ============================================================================

class CreateCoverageInput(BaseModel):
    """Create a Coverage resource."""
    status: str = Field("active", description="active, trial, draft, entered-in-error")
    type: Optional[Dict[str, Any]] = Field(None, description="Coverage type")
    subscriber: Dict[str, Any] = Field(..., description="Subscriber (patient) reference")
    dependent: Optional[str] = Field(None, description="Dependent number")
    relationship: Optional[Dict[str, Any]] = Field(None, description="Relationship to subscriber")
    period: Optional[Dict[str, Any]] = Field(None, description="Coverage period")
    payor: List[Dict[str, Any]] = Field(..., description="Payer references")
    class_field: Optional[List[Dict[str, Any]]] = Field(None, description="Class/plan details")
    order: Optional[int] = Field(None, description="Order of coverage")
    network: Optional[str] = Field(None, description="Network identifier")
    costs: Optional[List[Dict[str, Any]]] = Field(None, description="Cost details")


class SearchCoverageInput(BaseModel):
    """Search for Coverage resources."""
    subscriber_id: Optional[str] = Field(None, description="Subscriber ID")
    payor_id: Optional[str] = Field(None, description="Payor ID")
    status: Optional[str] = Field(None, description="Coverage status")
    limit: int = Field(50)


# ============================================================================
# INSURANCE PLAN & NETWORK
# ============================================================================

class CreateInsurancePlanInput(BaseModel):
    """Create an InsurancePlan resource."""
    status: Optional[str] = Field("draft", description="draft, active, retired, unknown")
    type: List[Dict[str, Any]] = Field(..., description="Plan types")
    name: Optional[str] = Field(None, description="Plan name")
    owned_by: Optional[Dict[str, Any]] = Field(None, description="Plan owner organization")
    administered_by: Optional[Dict[str, Any]] = Field(None, description="Administering organization")
    coverage_area: Optional[List[Dict[str, Any]]] = Field(None, description="Coverage area locations")
    contact: Optional[List[Dict[str, Any]]] = Field(None, description="Plan contacts")
    endpoint: Optional[List[Dict[str, Any]]] = Field(None, description="Endpoints")
    network: Optional[List[Dict[str, Any]]] = Field(None, description="Networks included")
    coverage: Optional[List[Dict[str, Any]]] = Field(None, description="Coverage details")
    plan: Optional[List[Dict[str, Any]]] = Field(None, description="Plan details")


# ============================================================================
# VERIFICATION & VALIDATION
# ============================================================================

class CreateVerificationResultInput(BaseModel):
    """Create a VerificationResult resource."""
    target: List[Dict[str, Any]] = Field(..., description="Resources being verified")
    target_location: Optional[List[str]] = Field(None, description="Target locations")
    need: Optional[str] = Field(None, description="none, initial, periodic, or as-needed")
    status: str = Field("attested", description="attested, validated, in-process, req-revalid, val-fail, reval-fail")
    status_date: Optional[str] = Field(None, description="Status date")
    validation_type: Optional[Dict[str, Any]] = Field(None, description="Type of validation")
    validator: Optional[List[Dict[str, Any]]] = Field(None, description="Validators")
    attestation: Optional[Dict[str, Any]] = Field(None, description="Attestation details")
    nextScheduled: Optional[str] = Field(None, description="Next scheduled verification")
    failureAction: Optional[str] = Field(None, description="fatal, warn, rec-only, none")


# ============================================================================
# SUBSCRIPTION & EVENT
# ============================================================================

class CreateSubscriptionInput(BaseModel):
    """Create a Subscription resource."""
    status: str = Field("requested", description="requested, active, error, off, entered-in-error")
    end: Optional[str] = Field(None, description="Subscription end time")
    reason: str = Field(..., description="Why subscription is needed")
    criteria: str = Field(..., description="FHIR criteria for trigger")
    error: Optional[str] = Field(None, description="Latest error message")
    channel: Dict[str, Any] = Field(..., description="Channel configuration")
    header: Optional[List[str]] = Field(None, description="Additional headers for channel")


class SearchSubscriptionInput(BaseModel):
    """Search for Subscription resources."""
    status: Optional[str] = Field(None, description="Subscription status")
    url: Optional[str] = Field(None, description="Channel URL")
    limit: int = Field(50)


# ============================================================================
# SCHEDULE & APPOINTMENT SLOTS
# ============================================================================

class CreateHealthcareServiceInput(BaseModel):
    """Create a HealthcareService resource."""
    active: bool = Field(True, description="Active or inactive")
    provided_by: Optional[Dict[str, Any]] = Field(None, description="Organization providing service")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="Service categories")
    type: Optional[List[Dict[str, Any]]] = Field(None, description="Service types")
    specialty: Optional[List[Dict[str, Any]]] = Field(None, description="Medical specialties")
    location: Optional[List[Dict[str, Any]]] = Field(None, description="Service locations")
    name: Optional[str] = Field(None, description="Service name")
    comment: Optional[str] = Field(None, description="Service description")


# ============================================================================
# DOMAIN RESOURCES CONTINUED
# ============================================================================

class CreateProvenanceInput(BaseModel):
    """Create a Provenance resource."""
    target: List[Dict[str, Any]] = Field(..., description="Resources this provenance applies to")
    occurred: Optional[str] = Field(None, description="When activity occurred")
    recorded: str = Field(..., description="When provenance was recorded")
    reason: Optional[List[Dict[str, Any]]] = Field(None, description="Reason for activity")
    activity: Optional[Dict[str, Any]] = Field(None, description="Activity type")
    agent: List[Dict[str, Any]] = Field(..., description="Agents involved")
    entity: Optional[List[Dict[str, Any]]] = Field(None, description="Entities involved")
    signature: Optional[List[Dict[str, Any]]] = Field(None, description="Signatures")


class CreateAuditEventInput(BaseModel):
    """Create an AuditEvent resource."""
    type: Dict[str, Any] = Field(..., description="Event type")
    subtype: Optional[List[Dict[str, Any]]] = Field(None, description="Event subtypes")
    action: Optional[str] = Field(None, description="C, R, U, D, E (CRUD+Execute)")
    recorded: str = Field(..., description="When recorded (ISO datetime)")
    outcome: str = Field(..., description="success, minor-failure, serious-failure, major-failure")
    outcome_desc: Optional[str] = Field(None, description="Outcome description")
    purpose_of_use: Optional[List[Dict[str, Any]]] = Field(None, description="Purpose of access")
    agent: List[Dict[str, Any]] = Field(..., description="Agent(s) involved")
    source: Dict[str, Any] = Field(..., description="Audit source details")
    entity: Optional[List[Dict[str, Any]]] = Field(None, description="Entities affected")


class SearchProvenanceInput(BaseModel):
    """Search for Provenance resources."""
    target_id: Optional[str] = Field(None, description="Target resource ID")
    agent_id: Optional[str] = Field(None, description="Agent ID")
    activity_code: Optional[str] = Field(None, description="Activity code")
    limit: int = Field(50)


class SearchAuditEventInput(BaseModel):
    """Search for AuditEvent resources."""
    entity_id: Optional[str] = Field(None, description="Entity ID")
    agent_id: Optional[str] = Field(None, description="Agent ID")
    action: Optional[str] = Field(None, description="Action type")
    outcome: Optional[str] = Field(None, description="Outcome")
    limit: int = Field(50)
