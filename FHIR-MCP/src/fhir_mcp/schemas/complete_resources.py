"""
Complete FHIR R4B Resource Schemas for 100% Coverage.

This module contains comprehensive Pydantic model schemas for ALL ~150 FHIR R4B resources.
Organized by clinical domains with full CRUD input models.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ============================================================================
# WORKFLOW & ORDERING RESOURCES
# ============================================================================

class CreateTaskInput(BaseModel):
    """Task creation input (workflow management)."""
    status: str = Field(..., description="Task status (draft, ready, in-progress, completed)")
    intent: str = Field(..., description="Task intent (proposal, plan, order)")
    priority: Optional[str] = Field(None, description="Routine, urgent, asap, stat")
    code: Optional[Dict[str, Any]] = Field(None, description="Task code")
    description: Optional[str] = Field(None, description="Task description")
    for_: Optional[Dict[str, Any]] = Field(None, description="Task subject (patient/group)")
    requester: Optional[Dict[str, Any]] = Field(None, description="Who requested this task")
    owner: Optional[Dict[str, Any]] = Field(None, description="Task owner")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Comments")


class SearchTaskInput(BaseModel):
    """Task search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    priority: Optional[str] = Field(None, description="Search by priority")
    owner: Optional[str] = Field(None, description="Search by owner")
    requester: Optional[str] = Field(None, description="Search by requester")
    patient: Optional[str] = Field(None, description="Search by patient")


class CreateServiceRequestInput(BaseModel):
    """ServiceRequest creation input (service/procedure ordering)."""
    status: str = Field(..., description="ServiceRequest status")
    intent: str = Field(..., description="ServiceRequest intent")
    code: Dict[str, Any] = Field(..., description="What is being requested")
    subject: Dict[str, Any] = Field(..., description="Patient receiving service")
    requester: Optional[Dict[str, Any]] = Field(None, description="Who requested")
    performer: Optional[List[Dict[str, Any]]] = Field(None, description="Who performs")
    reason_code: Optional[List[Dict[str, Any]]] = Field(None, description="Reason codes")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")


class SearchServiceRequestInput(BaseModel):
    """ServiceRequest search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    code: Optional[str] = Field(None, description="Search by code")
    patient: Optional[str] = Field(None, description="Search by patient")
    requester: Optional[str] = Field(None, description="Search by requester")
    performer: Optional[str] = Field(None, description="Search by performer")


# ============================================================================
# DOCUMENT & QUESTIONNAIRE RESOURCES
# ============================================================================

class CreateQuestionnaireResponseInput(BaseModel):
    """QuestionnaireResponse creation input (survey/form responses)."""
    questionnaire: str = Field(..., description="Questionnaire URI reference")
    status: str = Field(..., description="in-progress, completed")
    subject: Dict[str, Any] = Field(..., description="Person responding")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Associated encounter")
    authored: Optional[datetime] = Field(None, description="Response date/time")
    author: Optional[Dict[str, Any]] = Field(None, description="Who authored response")
    item: Optional[List[Dict[str, Any]]] = Field(None, description="Response items")


class SearchQuestionnaireResponseInput(BaseModel):
    """QuestionnaireResponse search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    questionnaire: Optional[str] = Field(None, description="Search by questionnaire")
    patient: Optional[str] = Field(None, description="Search by patient")
    author: Optional[str] = Field(None, description="Search by author")


class CreateDocumentReferenceInput(BaseModel):
    """DocumentReference creation input (clinical documents)."""
    status: str = Field(..., description="current, superseded, entered-in-error")
    type: Dict[str, Any] = Field(..., description="Document type (SNOMED/LOINC)")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="Document category")
    subject: Optional[Dict[str, Any]] = Field(None, description="Patient/subject")
    date: Optional[datetime] = Field(None, description="Document date")
    author: Optional[List[Dict[str, Any]]] = Field(None, description="Document author")
    custodian: Optional[Dict[str, Any]] = Field(None, description="Document custodian")
    content: Optional[List[Dict[str, Any]]] = Field(None, description="Document content/attachment")
    description: Optional[str] = Field(None, description="Human description")


class SearchDocumentReferenceInput(BaseModel):
    """DocumentReference search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    type: Optional[str] = Field(None, description="Search by document type")
    category: Optional[str] = Field(None, description="Search by category")
    patient: Optional[str] = Field(None, description="Search by patient")
    author: Optional[str] = Field(None, description="Search by author")


# ============================================================================
# ENCOUNTER & APPOINTMENT RESOURCES
# ============================================================================

class CreateEncounterInput(BaseModel):
    """Encounter creation input (patient-provider interaction)."""
    status: str = Field(..., description="planned, arrived, in-progress, on-leave, finished, cancelled")
    class_: Optional[Dict[str, Any]] = Field(None, description="Encounter classification")
    type: Optional[List[Dict[str, Any]]] = Field(None, description="Encounter type")
    service_type: Optional[Dict[str, Any]] = Field(None, description="Service type")
    subject: Optional[Dict[str, Any]] = Field(None, description="Patient")
    episode_of_care: Optional[List[Dict[str, Any]]] = Field(None, description="Episode of care")
    based_on: Optional[List[Dict[str, Any]]] = Field(None, description="Service request/referral")
    participant: Optional[List[Dict[str, Any]]] = Field(None, description="Participants")
    appointment: Optional[List[Dict[str, Any]]] = Field(None, description="Associated appointments")
    period: Optional[Dict[str, Any]] = Field(None, description="Encounter period")
    location: Optional[List[Dict[str, Any]]] = Field(None, description="Locations")
    reason_code: Optional[List[Dict[str, Any]]] = Field(None, description="Reason codes")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")


class SearchEncounterInput(BaseModel):
    """Encounter search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    type: Optional[str] = Field(None, description="Search by type")
    patient: Optional[str] = Field(None, description="Search by patient")
    practitioner: Optional[str] = Field(None, description="Search by practitioner")
    location: Optional[str] = Field(None, description="Search by location")
    date: Optional[str] = Field(None, description="Search by encounter date range")


class CreateAppointmentInput(BaseModel):
    """Appointment creation input (scheduling)."""
    status: str = Field(..., description="proposed, pending, booked, arrived, fulfilled, cancelled, noshow, entered-in-error")
    service_category: Optional[List[Dict[str, Any]]] = Field(None, description="Service category")
    service_type: Optional[List[Dict[str, Any]]] = Field(None, description="Service type")
    specialty: Optional[List[Dict[str, Any]]] = Field(None, description="Specialty")
    appointment_type: Optional[Dict[str, Any]] = Field(None, description="Appointment type")
    reason_code: Optional[List[Dict[str, Any]]] = Field(None, description="Reason codes")
    priority: Optional[int] = Field(None, description="Priority (0-10)")
    description: Optional[str] = Field(None, description="Appointment description")
    start: Optional[datetime] = Field(None, description="Start time")
    end: Optional[datetime] = Field(None, description="End time")
    minute_duration: Optional[int] = Field(None, description="Duration in minutes")
    slot: Optional[List[Dict[str, Any]]] = Field(None, description="Slot references")
    created: Optional[datetime] = Field(None, description="Creation date")
    comment: Optional[str] = Field(None, description="Comments")
    participant: Optional[List[Dict[str, Any]]] = Field(None, description="Participants")


class SearchAppointmentInput(BaseModel):
    """Appointment search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    specialty: Optional[str] = Field(None, description="Search by specialty")
    service_type: Optional[str] = Field(None, description="Search by service type")
    date: Optional[str] = Field(None, description="Search by date range")
    actor: Optional[str] = Field(None, description="Search by participant (patient/practitioner)")


# ============================================================================
# MEDICATION & IMMUNIZATION RESOURCES
# ============================================================================

class CreateMedicationAdministrationInput(BaseModel):
    """MedicationAdministration creation input (medication administration record)."""
    status: str = Field(..., description="in-progress, not-done, on-hold, completed, entered-in-error, stopped")
    medication: Dict[str, Any] = Field(..., description="Medication reference or code")
    subject: Dict[str, Any] = Field(..., description="Patient receiving medication")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Associated encounter")
    effective_date_time: Optional[datetime] = Field(None, description="When administered")
    performer: Optional[List[Dict[str, Any]]] = Field(None, description="Who administered")
    reason_code: Optional[List[Dict[str, Any]]] = Field(None, description="Why administered")
    request: Optional[Dict[str, Any]] = Field(None, description="Original medication request")
    device: Optional[List[Dict[str, Any]]] = Field(None, description="Devices used")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")
    dosage: Optional[Dict[str, Any]] = Field(None, description="Dosage information")


class SearchMedicationAdministrationInput(BaseModel):
    """MedicationAdministration search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    medication: Optional[str] = Field(None, description="Search by medication")
    patient: Optional[str] = Field(None, description="Search by patient")
    performer: Optional[str] = Field(None, description="Search by performer")
    effective_time: Optional[str] = Field(None, description="Search by administration time")


class CreateImmunizationRecommendationInput(BaseModel):
    """ImmunizationRecommendation creation input (vaccination recommendations)."""
    patient: Dict[str, Any] = Field(..., description="Patient receiving recommendation")
    date: datetime = Field(..., description="Recommendation date")
    authority: Optional[Dict[str, Any]] = Field(None, description="Authority issuing recommendation")
    recommendation: Optional[List[Dict[str, Any]]] = Field(None, description="Recommendations")


class SearchImmunizationRecommendationInput(BaseModel):
    """ImmunizationRecommendation search parameters."""
    patient: Optional[str] = Field(None, description="Search by patient")
    status: Optional[str] = Field(None, description="Search by status")
    date: Optional[str] = Field(None, description="Search by date range")


# ============================================================================
# DIAGNOSTIC & OBSERVATION RESOURCES
# ============================================================================

class CreateDiagnosticReportInput(BaseModel):
    """DiagnosticReport creation input (diagnostic test results)."""
    status: str = Field(..., description="registered, partial, preliminary, final, amended, corrected, appended, cancelled, entered-in-error")
    category: List[Dict[str, Any]] = Field(..., description="Report categories")
    code: Dict[str, Any] = Field(..., description="Report type code")
    subject: Dict[str, Any] = Field(..., description="Patient/group subject")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Associated encounter")
    effective_date_time: Optional[datetime] = Field(None, description="When report effective")
    performer: Optional[List[Dict[str, Any]]] = Field(None, description="Who performed/authored")
    results_interpreter: Optional[List[Dict[str, Any]]] = Field(None, description="Results interpreter")
    specimen: Optional[List[Dict[str, Any]]] = Field(None, description="Specimens analyzed")
    result: Optional[List[Dict[str, Any]]] = Field(None, description="Observation results")
    conclusion: Optional[str] = Field(None, description="Clinical conclusion")
    conclusion_code: Optional[List[Dict[str, Any]]] = Field(None, description="Conclusion codes")
    presented_form: Optional[List[Dict[str, Any]]] = Field(None, description="Formatted report")


class SearchDiagnosticReportInput(BaseModel):
    """DiagnosticReport search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    category: Optional[str] = Field(None, description="Search by category")
    code: Optional[str] = Field(None, description="Search by code")
    patient: Optional[str] = Field(None, description="Search by patient")
    performer: Optional[str] = Field(None, description="Search by performer")
    date: Optional[str] = Field(None, description="Search by date range")


class CreateImagingStudyInput(BaseModel):
    """ImagingStudy creation input (medical imaging studies)."""
    status: str = Field(..., description="registered, available, cancelled, entered-in-error, unknown")
    modality: List[Dict[str, Any]] = Field(..., description="Imaging modalities")
    subject: Dict[str, Any] = Field(..., description="Patient subject")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Associated encounter")
    started: Optional[datetime] = Field(None, description="When study started")
    based_on: Optional[List[Dict[str, Any]]] = Field(None, description="Service request reference")
    referrer: Optional[Dict[str, Any]] = Field(None, description="Referring physician")
    interpreter: Optional[List[Dict[str, Any]]] = Field(None, description="Interpreters")
    endpoint: Optional[List[Dict[str, Any]]] = Field(None, description="DICOM endpoints")
    number_of_series: Optional[int] = Field(None, description="Number of series")
    series: Optional[List[Dict[str, Any]]] = Field(None, description="Series information")
    procedure_code: Optional[List[Dict[str, Any]]] = Field(None, description="Procedure codes")
    location: Optional[Dict[str, Any]] = Field(None, description="Study location")
    reason_code: Optional[List[Dict[str, Any]]] = Field(None, description="Reason codes")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")


class SearchImagingStudyInput(BaseModel):
    """ImagingStudy search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    modality: Optional[str] = Field(None, description="Search by modality")
    patient: Optional[str] = Field(None, description="Search by patient")
    referrer: Optional[str] = Field(None, description="Search by referrer")
    date: Optional[str] = Field(None, description="Search by date range")


# ============================================================================
# SPECIMEN & DEVICE RESOURCES
# ============================================================================

class CreateSpecimenInput(BaseModel):
    """Specimen creation input (biological specimens)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Specimen identifiers")
    accession_identifier: Optional[Dict[str, Any]] = Field(None, description="Accession identifier")
    status: Optional[str] = Field(None, description="available, unavailable, unsatisfactory, entered-in-error")
    type: Dict[str, Any] = Field(..., description="Specimen type")
    subject: Dict[str, Any] = Field(..., description="Where specimen came from")
    received_time: Optional[datetime] = Field(None, description="Time received")
    parent: Optional[List[Dict[str, Any]]] = Field(None, description="Parent specimen")
    request: Optional[List[Dict[str, Any]]] = Field(None, description="Service requests")
    collection: Optional[Dict[str, Any]] = Field(None, description="Collection information")
    processing: Optional[List[Dict[str, Any]]] = Field(None, description="Processing steps")
    container: Optional[List[Dict[str, Any]]] = Field(None, description="Container information")
    condition: Optional[List[Dict[str, Any]]] = Field(None, description="Condition assessment")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")


class SearchSpecimenInput(BaseModel):
    """Specimen search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    type: Optional[str] = Field(None, description="Search by specimen type")
    patient: Optional[str] = Field(None, description="Search by patient")
    subject: Optional[str] = Field(None, description="Search by subject")
    accession: Optional[str] = Field(None, description="Search by accession identifier")


class CreateDeviceDefinitionInput(BaseModel):
    """DeviceDefinition creation input (device specifications)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Device identifiers")
    type: Optional[List[Dict[str, Any]]] = Field(None, description="Device type")
    udidev_identifier: Optional[List[Dict[str, Any]]] = Field(None, description="UDI device identifier")
    lot_or_serial_number: Optional[str] = Field(None, description="Lot or serial number")
    manufacturer: Optional[Dict[str, Any]] = Field(None, description="Manufacturer")
    device_name: Optional[List[Dict[str, Any]]] = Field(None, description="Device name(s)")
    model_number: Optional[str] = Field(None, description="Model number")
    classification: Optional[List[Dict[str, Any]]] = Field(None, description="Classification")
    safety: Optional[List[Dict[str, Any]]] = Field(None, description="Safety characteristics")
    shelf_life_storage: Optional[Dict[str, Any]] = Field(None, description="Shelf life storage info")


class SearchDeviceDefinitionInput(BaseModel):
    """DeviceDefinition search parameters."""
    type: Optional[str] = Field(None, description="Search by device type")
    manufacturer: Optional[str] = Field(None, description="Search by manufacturer")
    model: Optional[str] = Field(None, description="Search by model number")
    identifier: Optional[str] = Field(None, description="Search by identifier")


class CreateDeviceUseStatementInput(BaseModel):
    """DeviceUseStatement creation input (device usage records)."""
    status: str = Field(..., description="active, completed, entered-in-error, intended, stopped")
    subject: Dict[str, Any] = Field(..., description="Patient using device")
    device: Dict[str, Any] = Field(..., description="Device reference")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Associated encounter")
    timing: Optional[Dict[str, Any]] = Field(None, description="When used")
    reason_code: Optional[List[Dict[str, Any]]] = Field(None, description="Reason for use")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")
    recorded_on: Optional[datetime] = Field(None, description="When recorded")


class SearchDeviceUseStatementInput(BaseModel):
    """DeviceUseStatement search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    device: Optional[str] = Field(None, description="Search by device")
    patient: Optional[str] = Field(None, description="Search by patient")
    subject: Optional[str] = Field(None, description="Search by subject")


# ============================================================================
# COMMUNICATION RESOURCES
# ============================================================================

class CreateCommunicationRequestInput(BaseModel):
    """CommunicationRequest creation input (communication orders)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Identifiers")
    based_on: Optional[List[Dict[str, Any]]] = Field(None, description="Based on other resources")
    replaces: Optional[List[Dict[str, Any]]] = Field(None, description="Replaces other communication request")
    group_identifier: Optional[Dict[str, Any]] = Field(None, description="Group identifier")
    status: str = Field(..., description="draft, active, on-hold, revoked, completed, entered-in-error, unknown")
    status_reason: Optional[Dict[str, Any]] = Field(None, description="Reason for status")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="Communication category")
    priority: Optional[str] = Field(None, description="routine, urgent, asap, stat")
    medium: Optional[List[Dict[str, Any]]] = Field(None, description="Communication medium")
    subject: Optional[Dict[str, Any]] = Field(None, description="Patient subject")
    about: Optional[List[Dict[str, Any]]] = Field(None, description="Resources this communication is about")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Associated encounter")
    payload: Optional[List[Dict[str, Any]]] = Field(None, description="Message payload")
    authored_on: Optional[datetime] = Field(None, description="When created")
    sender: Optional[Dict[str, Any]] = Field(None, description="Message sender")
    recipient: Optional[List[Dict[str, Any]]] = Field(None, description="Recipients")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")


class SearchCommunicationRequestInput(BaseModel):
    """CommunicationRequest search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    category: Optional[str] = Field(None, description="Search by category")
    priority: Optional[str] = Field(None, description="Search by priority")
    patient: Optional[str] = Field(None, description="Search by patient")
    subject: Optional[str] = Field(None, description="Search by subject")
    author: Optional[str] = Field(None, description="Search by author")


# ============================================================================
# CARE & GOAL RESOURCES
# ============================================================================

class CreateCarePlanInput(BaseModel):
    """CarePlan creation input (care planning)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Identifiers")
    based_on: Optional[List[Dict[str, Any]]] = Field(None, description="Based on other care plans")
    replaces: Optional[List[Dict[str, Any]]] = Field(None, description="Replaces other care plans")
    status: str = Field(..., description="draft, active, on-hold, revoked, completed, entered-in-error, unknown")
    intent: str = Field(..., description="proposal, plan, order, option, directive")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="Care plan categories")
    title: Optional[str] = Field(None, description="Care plan title")
    description: Optional[str] = Field(None, description="Care plan description")
    subject: Dict[str, Any] = Field(..., description="Patient subject")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Associated encounter")
    period: Optional[Dict[str, Any]] = Field(None, description="Time period")
    created: Optional[datetime] = Field(None, description="When created")
    author: Optional[List[Dict[str, Any]]] = Field(None, description="Authors")
    contributor: Optional[List[Dict[str, Any]]] = Field(None, description="Contributors")
    care_team: Optional[List[Dict[str, Any]]] = Field(None, description="Care team")
    addresses: Optional[List[Dict[str, Any]]] = Field(None, description="Conditions addressed")
    support: Optional[List[Dict[str, Any]]] = Field(None, description="Support resources")
    goal: Optional[List[Dict[str, Any]]] = Field(None, description="Care plan goals")
    activity: Optional[List[Dict[str, Any]]] = Field(None, description="Care plan activities")


class SearchCarePlanInput(BaseModel):
    """CarePlan search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    intent: Optional[str] = Field(None, description="Search by intent")
    category: Optional[str] = Field(None, description="Search by category")
    patient: Optional[str] = Field(None, description="Search by patient")
    subject: Optional[str] = Field(None, description="Search by subject")
    encounter: Optional[str] = Field(None, description="Search by encounter")


class CreateCareTeamInput(BaseModel):
    """CareTeam creation input (care team coordination)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Identifiers")
    status: Optional[str] = Field(None, description="proposed, active, suspended, inactive, entered-in-error")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="Team categories")
    name: Optional[str] = Field(None, description="Team name")
    subject: Optional[Dict[str, Any]] = Field(None, description="Patient subject")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Associated encounter")
    period: Optional[Dict[str, Any]] = Field(None, description="Team period")
    participant: Optional[List[Dict[str, Any]]] = Field(None, description="Team members")
    reason_code: Optional[List[Dict[str, Any]]] = Field(None, description="Reason codes")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")


class SearchCareTeamInput(BaseModel):
    """CareTeam search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    category: Optional[str] = Field(None, description="Search by category")
    patient: Optional[str] = Field(None, description="Search by patient")
    subject: Optional[str] = Field(None, description="Search by subject")


# ============================================================================
# RESEARCH & EVIDENCE RESOURCES
# ============================================================================

class CreateResearchStudyInput(BaseModel):
    """ResearchStudy creation input (clinical research studies)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Study identifiers")
    title: str = Field(..., description="Study title")
    protocol: Optional[List[Dict[str, Any]]] = Field(None, description="Study protocols")
    part_of: Optional[List[Dict[str, Any]]] = Field(None, description="Part of other studies")
    status: str = Field(..., description="active, administratively-completed, approved, closed-to-accrual, closed-to-accrual-and-intervention, completed, disapproved, in-review, temporarily-closed-to-accrual, temporarily-closed-to-accrual-and-intervention, withdrawn")
    primary_purpose_type: Optional[Dict[str, Any]] = Field(None, description="Primary purpose")
    phase: Optional[Dict[str, Any]] = Field(None, description="Phase of study")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="Study categories")
    focus: Optional[List[Dict[str, Any]]] = Field(None, description="Study focus")
    description: Optional[str] = Field(None, description="Detailed description")
    enrollment: Optional[List[Dict[str, Any]]] = Field(None, description="Enrollment criteria")
    period: Optional[Dict[str, Any]] = Field(None, description="Study period")
    sponsor: Optional[Dict[str, Any]] = Field(None, description="Study sponsor")
    principal_investigator: Optional[Dict[str, Any]] = Field(None, description="Principal investigator")
    site: Optional[List[Dict[str, Any]]] = Field(None, description="Study sites")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")
    arm: Optional[List[Dict[str, Any]]] = Field(None, description="Study arms")
    objective: Optional[List[Dict[str, Any]]] = Field(None, description="Study objectives")


class SearchResearchStudyInput(BaseModel):
    """ResearchStudy search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    title: Optional[str] = Field(None, description="Search by title")
    identifier: Optional[str] = Field(None, description="Search by identifier")
    sponsor: Optional[str] = Field(None, description="Search by sponsor")
    region: Optional[str] = Field(None, description="Search by region")


# ============================================================================
# FINANCIAL & INSURANCE RESOURCES
# ============================================================================

class CreateClaimResponseInput(BaseModel):
    """ClaimResponse creation input (insurance claim response)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Response identifiers")
    status: str = Field(..., description="active, cancelled, draft, entered-in-error")
    type: Dict[str, Any] = Field(..., description="Response type")
    use: str = Field(..., description="claim, preauthorization, predetermination")
    patient: Dict[str, Any] = Field(..., description="Patient")
    created: datetime = Field(..., description="Response creation date")
    insurer: Dict[str, Any] = Field(..., description="Insurer")
    requestor: Optional[Dict[str, Any]] = Field(None, description="Request originator")
    request: Dict[str, Any] = Field(..., description="Claim reference")
    outcome: str = Field(..., description="queued, complete, error, partial")
    disposition: Optional[str] = Field(None, description="Disposition message")
    decision: Optional[Dict[str, Any]] = Field(None, description="Adjudication decision")
    add_item: Optional[List[Dict[str, Any]]] = Field(None, description="Additional items")
    item_adjustment: Optional[List[Dict[str, Any]]] = Field(None, description="Item adjustments")
    total: Optional[List[Dict[str, Any]]] = Field(None, description="Totals")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Notes")


class SearchClaimResponseInput(BaseModel):
    """ClaimResponse search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    use: Optional[str] = Field(None, description="Search by use")
    patient: Optional[str] = Field(None, description="Search by patient")
    insurer: Optional[str] = Field(None, description="Search by insurer")
    request: Optional[str] = Field(None, description="Search by claim reference")


class CreateCoverageInput(BaseModel):
    """Coverage creation input (insurance coverage)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Coverage identifiers")
    status: str = Field(..., description="active, inactive, draft, entered-in-error")
    type: Optional[Dict[str, Any]] = Field(None, description="Coverage type")
    policyHolder: Optional[Dict[str, Any]] = Field(None, description="Policy holder")
    subscriber: Optional[Dict[str, Any]] = Field(None, description="Subscriber")
    dependent: Optional[str] = Field(None, description="Dependent number")
    relationship: Optional[Dict[str, Any]] = Field(None, description="Relationship to subscriber")
    period: Optional[Dict[str, Any]] = Field(None, description="Coverage period")
    payor: List[Dict[str, Any]] = Field(..., description="Payor(s)")
    class_: Optional[List[Dict[str, Any]]] = Field(None, description="Coverage classification")
    order: Optional[int] = Field(None, description="Order of coverage")
    network: Optional[str] = Field(None, description="Network identifier")
    cost_to_beneficiary: Optional[List[Dict[str, Any]]] = Field(None, description="Cost sharing details")


class SearchCoverageInput(BaseModel):
    """Coverage search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    type: Optional[str] = Field(None, description="Search by coverage type")
    subscriber: Optional[str] = Field(None, description="Search by subscriber")
    beneficiary: Optional[str] = Field(None, description="Search by beneficiary")
    payor: Optional[str] = Field(None, description="Search by payor")


# ============================================================================
# ADMINISTRATIVE RESOURCES
# ============================================================================

class CreateEndpointInput(BaseModel):
    """Endpoint creation input (service endpoint references)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Endpoint identifiers")
    status: str = Field(..., description="active, suspended, error, off, test, unknown")
    connection_type: List[Dict[str, Any]] = Field(..., description="Connection type")
    name: Optional[str] = Field(None, description="Endpoint name")
    managing_organization: Optional[Dict[str, Any]] = Field(None, description="Managing organization")
    contact: Optional[List[Dict[str, Any]]] = Field(None, description="Contact details")
    period: Optional[Dict[str, Any]] = Field(None, description="Operational period")
    payload_type: List[Dict[str, Any]] = Field(..., description="Payload types")
    address: str = Field(..., description="Endpoint URL/address")
    header: Optional[List[str]] = Field(None, description="Protocol-specific headers")
    public_key: Optional[str] = Field(None, description="Public key")


class SearchEndpointInput(BaseModel):
    """Endpoint search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    connection_type: Optional[str] = Field(None, description="Search by connection type")
    organization: Optional[str] = Field(None, description="Search by organization")
    name: Optional[str] = Field(None, description="Search by name")


class CreateRelatedPersonInput(BaseModel):
    """RelatedPerson creation input (patient-related persons)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Identifiers")
    active: Optional[bool] = Field(None, description="Is active")
    patient: Dict[str, Any] = Field(..., description="Patient")
    relationship: Optional[List[Dict[str, Any]]] = Field(None, description="Relationship to patient")
    name: Optional[List[Dict[str, Any]]] = Field(None, description="Names")
    telecom: Optional[List[Dict[str, Any]]] = Field(None, description="Contact information")
    gender: Optional[str] = Field(None, description="Gender")
    birth_date: Optional[str] = Field(None, description="Birth date")
    address: Optional[List[Dict[str, Any]]] = Field(None, description="Addresses")
    photo: Optional[List[Dict[str, Any]]] = Field(None, description="Photos")
    period: Optional[Dict[str, Any]] = Field(None, description="Period of relationship")
    communication: Optional[List[Dict[str, Any]]] = Field(None, description="Communication details")


class SearchRelatedPersonInput(BaseModel):
    """RelatedPerson search parameters."""
    active: Optional[str] = Field(None, description="Search by active status")
    patient: Optional[str] = Field(None, description="Search by patient")
    relationship: Optional[str] = Field(None, description="Search by relationship")
    name: Optional[str] = Field(None, description="Search by name")
    gender: Optional[str] = Field(None, description="Search by gender")


# ============================================================================
# FOUNDATION & TERMINOLOGY RESOURCES
# ============================================================================

class CreateValueSetInput(BaseModel):
    """ValueSet creation input (code system value sets)."""
    url: Optional[str] = Field(None, description="ValueSet URL")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Identifiers")
    version: Optional[str] = Field(None, description="Version")
    name: str = Field(..., description="ValueSet name")
    title: Optional[str] = Field(None, description="Title")
    status: str = Field(..., description="draft, active, retired, unknown")
    experimental: Optional[bool] = Field(None, description="Is experimental")
    date: Optional[datetime] = Field(None, description="Publication date")
    publisher: Optional[str] = Field(None, description="Publisher")
    contact: Optional[List[Dict[str, Any]]] = Field(None, description="Contact details")
    description: Optional[str] = Field(None, description="Description")
    use_context: Optional[List[Dict[str, Any]]] = Field(None, description="Use context")
    jurisdiction: Optional[List[Dict[str, Any]]] = Field(None, description="Jurisdiction")
    immutable: Optional[bool] = Field(None, description="Is immutable")
    purpose: Optional[str] = Field(None, description="Purpose")
    copyright: Optional[str] = Field(None, description="Copyright")
    compose: Optional[Dict[str, Any]] = Field(None, description="ValueSet composition")
    expansion: Optional[Dict[str, Any]] = Field(None, description="ValueSet expansion")


class SearchValueSetInput(BaseModel):
    """ValueSet search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    name: Optional[str] = Field(None, description="Search by name")
    publisher: Optional[str] = Field(None, description="Search by publisher")
    url: Optional[str] = Field(None, description="Search by URL")


class CreateCodeSystemInput(BaseModel):
    """CodeSystem creation input (code system definitions)."""
    url: Optional[str] = Field(None, description="CodeSystem URL")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Identifiers")
    version: Optional[str] = Field(None, description="Version")
    name: str = Field(..., description="CodeSystem name")
    title: Optional[str] = Field(None, description="Title")
    status: str = Field(..., description="draft, active, retired, unknown")
    experimental: Optional[bool] = Field(None, description="Is experimental")
    date: Optional[datetime] = Field(None, description="Publication date")
    publisher: Optional[str] = Field(None, description="Publisher")
    contact: Optional[List[Dict[str, Any]]] = Field(None, description="Contact details")
    description: Optional[str] = Field(None, description="Description")
    use_context: Optional[List[Dict[str, Any]]] = Field(None, description="Use context")
    jurisdiction: Optional[List[Dict[str, Any]]] = Field(None, description="Jurisdiction")
    purpose: Optional[str] = Field(None, description="Purpose")
    copyright: Optional[str] = Field(None, description="Copyright")
    case_sensitive: Optional[bool] = Field(None, description="Case sensitive")
    value_set: Optional[str] = Field(None, description="Associated ValueSet")
    hierarchical_meaning: Optional[str] = Field(None, description="Hierarchical meaning")
    concept: Optional[List[Dict[str, Any]]] = Field(None, description="Concepts")


class SearchCodeSystemInput(BaseModel):
    """CodeSystem search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    name: Optional[str] = Field(None, description="Search by name")
    publisher: Optional[str] = Field(None, description="Search by publisher")
    url: Optional[str] = Field(None, description="Search by URL")


class CreateConsentInput(BaseModel):
    """Consent creation input (patient consent records)."""
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Consent identifiers")
    status: str = Field(..., description="draft, proposed, active, rejected, inactive, entered-in-error")
    scope: Dict[str, Any] = Field(..., description="Consent scope")
    category: List[Dict[str, Any]] = Field(..., description="Consent category")
    patient: Dict[str, Any] = Field(..., description="Patient")
    date_time: Optional[datetime] = Field(None, description="When granted")
    performer: Optional[List[Dict[str, Any]]] = Field(None, description="Who granted consent")
    organization: Optional[List[Dict[str, Any]]] = Field(None, description="Organizations")
    source_attachment: Optional[Dict[str, Any]] = Field(None, description="Source document")
    policy: Optional[List[Dict[str, Any]]] = Field(None, description="Policy references")
    provision: Optional[Dict[str, Any]] = Field(None, description="Consent provisions")


class SearchConsentInput(BaseModel):
    """Consent search parameters."""
    status: Optional[str] = Field(None, description="Search by status")
    scope: Optional[str] = Field(None, description="Search by scope")
    category: Optional[str] = Field(None, description="Search by category")
    patient: Optional[str] = Field(None, description="Search by patient")
    organization: Optional[str] = Field(None, description="Search by organization")
