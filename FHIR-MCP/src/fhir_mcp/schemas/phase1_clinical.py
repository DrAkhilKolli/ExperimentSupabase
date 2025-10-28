"""
FHIR R4B High-Priority Clinical Resources - Phase 1
Implements 25 most commonly used clinical resources with full CRUD+Search operations.
"""

from typing import Optional, List
from pydantic import BaseModel, Field

# =============================================================================
# IMMUNIZATION RESOURCES
# =============================================================================

class CreateImmunizationInput(BaseModel):
    """Create a new Immunization record."""
    status: str = Field(..., description="completed | entered-in-error | not-done")
    vaccine_code: dict = Field(..., alias="vaccineCode", description="Vaccine product administered")
    patient: dict = Field(..., description="Who was immunized")
    occurrence_datetime: Optional[str] = Field(None, alias="occurrenceDateTime", description="Vaccine administration date")
    occurrence_string: Optional[str] = Field(None, alias="occurrenceString")
    recorded: Optional[str] = Field(None, description="When first captured")
    primary_source: Optional[bool] = Field(None, alias="primarySource", description="Indicates context source")
    location: Optional[dict] = Field(None, description="Where immunization occurred")
    manufacturer: Optional[dict] = Field(None, description="Vaccine manufacturer")
    lot_number: Optional[str] = Field(None, alias="lotNumber", description="Vaccine lot number")
    expiration_date: Optional[str] = Field(None, alias="expirationDate")
    site: Optional[dict] = Field(None, description="Body site vaccine was administered")
    route: Optional[dict] = Field(None, description="How vaccine entered body")
    dose_quantity: Optional[dict] = Field(None, alias="doseQuantity", description="Amount of vaccine administered")
    performer: Optional[List[dict]] = Field(None, description="Who performed event")
    note: Optional[List[dict]] = Field(None, description="Additional immunization notes")
    reason_code: Optional[List[dict]] = Field(None, alias="reasonCode", description="Why immunization occurred")
    protocol_applied: Optional[List[dict]] = Field(None, alias="protocolApplied", description="Protocol followed")

class SearchImmunizationInput(BaseModel):
    """Search for Immunization records."""
    patient: Optional[str] = Field(None, description="Patient immunization record is for")
    date: Optional[str] = Field(None, description="Vaccination date")
    status: Optional[str] = Field(None, description="Immunization status")
    vaccine_code: Optional[str] = Field(None, alias="vaccine-code", description="Vaccine product code")
    location: Optional[str] = Field(None, description="Where immunization occurred")
    lot_number: Optional[str] = Field(None, alias="lot-number", description="Vaccine lot number")
    manufacturer: Optional[str] = Field(None, description="Vaccine manufacturer")
    performer: Optional[str] = Field(None, description="Who performed immunization")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")

# =============================================================================
# MEDICATION RESOURCES
# =============================================================================

class CreateMedicationInput(BaseModel):
    """Create a new Medication resource."""
    code: Optional[dict] = Field(None, description="Codes that identify this medication")
    status: Optional[str] = Field(None, description="active | inactive | entered-in-error")
    manufacturer: Optional[dict] = Field(None, description="Manufacturer of medication")
    form: Optional[dict] = Field(None, description="powder | tablets | capsule")
    amount: Optional[dict] = Field(None, description="Amount of drug in package")
    ingredient: Optional[List[dict]] = Field(None, description="Active or inactive ingredient")
    batch: Optional[dict] = Field(None, description="Details about packaged medications")

class SearchMedicationInput(BaseModel):
    """Search for Medication resources."""
    code: Optional[str] = Field(None, description="Medication code")
    status: Optional[str] = Field(None, description="Medication status")
    manufacturer: Optional[str] = Field(None, description="Manufacturer")
    form: Optional[str] = Field(None, description="Medication form")
    ingredient: Optional[str] = Field(None, description="Active ingredient")
    lot_number: Optional[str] = Field(None, alias="lot-number", description="Lot number")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# GOAL RESOURCES
# =============================================================================

class CreateGoalInput(BaseModel):
    """Create a new Goal for patient care planning."""
    lifecycle_status: str = Field(..., alias="lifecycleStatus", description="proposed | planned | accepted | active | on-hold | completed | cancelled | entered-in-error | rejected")
    description: dict = Field(..., description="Code or text describing goal")
    subject: dict = Field(..., description="Who goal is for")
    start_date: Optional[str] = Field(None, alias="startDate", description="When goal pursuit begins")
    start_codeable_concept: Optional[dict] = Field(None, alias="startCodeableConcept")
    target: Optional[List[dict]] = Field(None, description="Target outcome for goal")
    status_date: Optional[str] = Field(None, alias="statusDate", description="When status took effect")
    status_reason: Optional[str] = Field(None, alias="statusReason", description="Reason for status")
    expressed_by: Optional[dict] = Field(None, alias="expressedBy", description="Who's responsible for goal")
    addresses: Optional[List[dict]] = Field(None, description="Issues addressed by goal")
    note: Optional[List[dict]] = Field(None, description="Comments about goal")
    outcome_code: Optional[List[dict]] = Field(None, alias="outcomeCode", description="What result was achieved")
    category: Optional[List[dict]] = Field(None, description="Goal category")
    priority: Optional[dict] = Field(None, description="high-priority | medium-priority | low-priority")

class SearchGoalInput(BaseModel):
    """Search for Goal resources."""
    patient: Optional[str] = Field(None, description="Patient whose goal this is")
    lifecycle_status: Optional[str] = Field(None, alias="lifecycle-status", description="Goal status")
    category: Optional[str] = Field(None, description="Goal category")
    start_date: Optional[str] = Field(None, alias="start-date", description="Goal start date")
    target_date: Optional[str] = Field(None, alias="target-date", description="Target date")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# COMMUNICATION RESOURCES
# =============================================================================

class CreateCommunicationInput(BaseModel):
    """Create a new Communication between patient/provider."""
    status: str = Field(..., description="preparation | in-progress | not-done | on-hold | stopped | completed | entered-in-error | unknown")
    subject: Optional[dict] = Field(None, description="Focus of message")
    about: Optional[List[dict]] = Field(None, description="Resources communication is about")
    encounter: Optional[dict] = Field(None, description="Encounter created as part of")
    sent: Optional[str] = Field(None, description="When sent")
    received: Optional[str] = Field(None, description="When received")
    recipient: Optional[List[dict]] = Field(None, description="Message recipient")
    sender: Optional[dict] = Field(None, description="Message sender")
    reason_code: Optional[List[dict]] = Field(None, alias="reasonCode", description="Indication for message")
    payload: Optional[List[dict]] = Field(None, description="Message payload")
    note: Optional[List[dict]] = Field(None, description="Comments made about communication")
    category: Optional[List[dict]] = Field(None, description="Message category")
    priority: Optional[str] = Field(None, description="routine | urgent | asap | stat")
    medium: Optional[List[dict]] = Field(None, description="Communication medium")
    status_reason: Optional[dict] = Field(None, alias="statusReason", description="Reason for status")

class SearchCommunicationInput(BaseModel):
    """Search for Communication resources."""
    subject: Optional[str] = Field(None, description="Communication subject")
    patient: Optional[str] = Field(None, description="Patient communication is about")
    sender: Optional[str] = Field(None, description="Who sent")
    recipient: Optional[str] = Field(None, description="Who received")
    sent: Optional[str] = Field(None, description="When sent")
    received: Optional[str] = Field(None, description="When received")
    status: Optional[str] = Field(None, description="Communication status")
    category: Optional[str] = Field(None, description="Message category")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# FAMILY MEMBER HISTORY RESOURCES
# =============================================================================

class CreateFamilyMemberHistoryInput(BaseModel):
    """Create a new FamilyMemberHistory record."""
    status: str = Field(..., description="partial | completed | entered-in-error | health-unknown")
    patient: dict = Field(..., description="Patient history is about")
    relationship: dict = Field(..., description="Relationship to patient")
    name: Optional[str] = Field(None, description="Family member's name")
    sex: Optional[dict] = Field(None, description="male | female | other | unknown")
    born_period: Optional[dict] = Field(None, alias="bornPeriod", description="Birth period")
    born_date: Optional[str] = Field(None, alias="bornDate", description="Birth date")
    born_string: Optional[str] = Field(None, alias="bornString", description="Birth description")
    age_age: Optional[dict] = Field(None, alias="ageAge", description="Age")
    age_range: Optional[dict] = Field(None, alias="ageRange", description="Age range")
    age_string: Optional[str] = Field(None, alias="ageString", description="Age description")
    estimated_age: Optional[bool] = Field(None, alias="estimatedAge", description="Age is estimated")
    deceased_boolean: Optional[bool] = Field(None, alias="deceasedBoolean", description="Dead")
    deceased_age: Optional[dict] = Field(None, alias="deceasedAge", description="Deceased age")
    deceased_range: Optional[dict] = Field(None, alias="deceasedRange", description="Deceased age range")
    deceased_date: Optional[str] = Field(None, alias="deceasedDate", description="Deceased date")
    deceased_string: Optional[str] = Field(None, alias="deceasedString", description="Deceased description")
    reason_code: Optional[List[dict]] = Field(None, alias="reasonCode", description="Why was history performed")
    note: Optional[List[dict]] = Field(None, description="General note")
    condition: Optional[List[dict]] = Field(None, description="Condition suffered by family member")

class SearchFamilyMemberHistoryInput(BaseModel):
    """Search for FamilyMemberHistory records."""
    patient: Optional[str] = Field(None, description="Patient history is about")
    relationship: Optional[str] = Field(None, description="Family member relationship")
    status: Optional[str] = Field(None, description="History status")
    sex: Optional[str] = Field(None, description="Family member sex")
    code: Optional[str] = Field(None, description="Condition code")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# CLINICAL IMPRESSION RESOURCES
# =============================================================================

class CreateClinicalImpressionInput(BaseModel):
    """Create a new ClinicalImpression (clinical assessment/summary)."""
    status: str = Field(..., description="in-progress | completed | entered-in-error")
    subject: dict = Field(..., description="Patient or group assessed")
    encounter: Optional[dict] = Field(None, description="Encounter created as part of")
    effective_datetime: Optional[str] = Field(None, alias="effectiveDateTime", description="Time of assessment")
    effective_period: Optional[dict] = Field(None, alias="effectivePeriod", description="Time period")
    date: Optional[str] = Field(None, description="When assessment was documented")
    assessor: Optional[dict] = Field(None, description="Who performed assessment")
    previous: Optional[dict] = Field(None, description="Reference to previous assessment")
    problem: Optional[List[dict]] = Field(None, description="Relevant diagnoses/conditions")
    investigation: Optional[List[dict]] = Field(None, description="Investigation performed")
    protocol: Optional[List[str]] = Field(None, description="Clinical protocol followed")
    summary: Optional[str] = Field(None, description="Summary of assessment")
    finding: Optional[List[dict]] = Field(None, description="Findings")
    prognosis_codeable_concept: Optional[List[dict]] = Field(None, alias="prognosisCodeableConcept", description="Prognosis")
    prognosis_reference: Optional[List[dict]] = Field(None, alias="prognosisReference", description="RiskAssessment")
    supporting_info: Optional[List[dict]] = Field(None, alias="supportingInfo", description="Supporting information")
    note: Optional[List[dict]] = Field(None, description="Comments")

class SearchClinicalImpressionInput(BaseModel):
    """Search for ClinicalImpression resources."""
    patient: Optional[str] = Field(None, description="Patient assessed")
    subject: Optional[str] = Field(None, description="Subject assessed")
    encounter: Optional[str] = Field(None, description="Encounter")
    status: Optional[str] = Field(None, description="Status")
    date: Optional[str] = Field(None, description="Assessment date")
    assessor: Optional[str] = Field(None, description="Who assessed")
    finding_code: Optional[str] = Field(None, alias="finding-code", description="Finding code")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# DETECTED ISSUE RESOURCES (Drug interactions, alerts)
# =============================================================================

class CreateDetectedIssueInput(BaseModel):
    """Create a new DetectedIssue (CDS alert, drug interaction, etc)."""
    status: str = Field(..., description="registered | preliminary | final | amended")
    code: Optional[dict] = Field(None, description="Issue category")
    severity: Optional[str] = Field(None, description="high | moderate | low")
    patient: Optional[dict] = Field(None, description="Associated patient")
    identified_datetime: Optional[str] = Field(None, alias="identifiedDateTime", description="When identified")
    identified_period: Optional[dict] = Field(None, alias="identifiedPeriod", description="When identified period")
    author: Optional[dict] = Field(None, description="Who detected issue")
    implicated: Optional[List[dict]] = Field(None, description="Problem resource")
    evidence: Optional[List[dict]] = Field(None, description="Supporting evidence")
    detail: Optional[str] = Field(None, description="Description")
    reference: Optional[str] = Field(None, description="Authority for issue")
    mitigation: Optional[List[dict]] = Field(None, description="Mitigation steps")

class SearchDetectedIssueInput(BaseModel):
    """Search for DetectedIssue resources."""
    patient: Optional[str] = Field(None, description="Patient issue is about")
    code: Optional[str] = Field(None, description="Issue category")
    identified: Optional[str] = Field(None, description="When identified")
    author: Optional[str] = Field(None, description="Who detected")
    implicated: Optional[str] = Field(None, description="Problem resource")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# MEDIA RESOURCES (Photos, videos, audio)
# =============================================================================

class CreateMediaInput(BaseModel):
    """Create a new Media resource (photo, video, audio)."""
    status: str = Field(..., description="preparation | in-progress | not-done | on-hold | stopped | completed | entered-in-error | unknown")
    content: dict = Field(..., description="Actual media content")
    type: Optional[dict] = Field(None, description="image | video | audio")
    modality: Optional[dict] = Field(None, description="Imaging modality used")
    view: Optional[dict] = Field(None, description="Imaging view")
    subject: Optional[dict] = Field(None, description="Who/What media is about")
    encounter: Optional[dict] = Field(None, description="Encounter media is part of")
    created_datetime: Optional[str] = Field(None, alias="createdDateTime", description="When created")
    created_period: Optional[dict] = Field(None, alias="createdPeriod", description="Creation period")
    issued: Optional[str] = Field(None, description="Date/Time made available")
    operator: Optional[dict] = Field(None, description="Who captured media")
    reason_code: Optional[List[dict]] = Field(None, alias="reasonCode", description="Why created")
    body_site: Optional[dict] = Field(None, alias="bodySite", description="Body part")
    device_name: Optional[str] = Field(None, alias="deviceName", description="Device name")
    device: Optional[dict] = Field(None, description="Observing device")
    height: Optional[int] = Field(None, description="Height in pixels")
    width: Optional[int] = Field(None, description="Width in pixels")
    frames: Optional[int] = Field(None, description="Number of frames")
    duration: Optional[float] = Field(None, description="Length in seconds")
    note: Optional[List[dict]] = Field(None, description="Comments")

class SearchMediaInput(BaseModel):
    """Search for Media resources."""
    patient: Optional[str] = Field(None, description="Patient media is about")
    subject: Optional[str] = Field(None, description="Subject")
    encounter: Optional[str] = Field(None, description="Encounter")
    created: Optional[str] = Field(None, description="When created")
    operator: Optional[str] = Field(None, description="Who captured")
    type: Optional[str] = Field(None, description="Media type")
    modality: Optional[str] = Field(None, description="Modality")
    status: Optional[str] = Field(None, description="Status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# BODY STRUCTURE RESOURCES
# =============================================================================

class CreateBodyStructureInput(BaseModel):
    """Create a new BodyStructure (anatomical structure)."""
    active: Optional[bool] = Field(None, description="Whether record is in active use")
    morphology: Optional[dict] = Field(None, description="Kind of structure")
    location: Optional[dict] = Field(None, description="Body site")
    location_qualifier: Optional[List[dict]] = Field(None, alias="locationQualifier", description="Location qualifier")
    description: Optional[str] = Field(None, description="Text description")
    image: Optional[List[dict]] = Field(None, description="Attached images")
    patient: dict = Field(..., description="Patient")

class SearchBodyStructureInput(BaseModel):
    """Search for BodyStructure resources."""
    patient: Optional[str] = Field(None, description="Patient")
    location: Optional[str] = Field(None, description="Body site")
    morphology: Optional[str] = Field(None, description="Kind of structure")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# Export all schemas
__all__ = [
    # Immunization
    "CreateImmunizationInput",
    "SearchImmunizationInput",
    # Medication
    "CreateMedicationInput",
    "SearchMedicationInput",
    # Goal
    "CreateGoalInput",
    "SearchGoalInput",
    # Communication
    "CreateCommunicationInput",
    "SearchCommunicationInput",
    # FamilyMemberHistory
    "CreateFamilyMemberHistoryInput",
    "SearchFamilyMemberHistoryInput",
    # ClinicalImpression
    "CreateClinicalImpressionInput",
    "SearchClinicalImpressionInput",
    # DetectedIssue
    "CreateDetectedIssueInput",
    "SearchDetectedIssueInput",
    # Media
    "CreateMediaInput",
    "SearchMediaInput",
    # BodyStructure
    "CreateBodyStructureInput",
    "SearchBodyStructureInput",
]
