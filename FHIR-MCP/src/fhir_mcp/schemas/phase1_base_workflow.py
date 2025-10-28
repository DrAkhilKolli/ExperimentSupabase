"""
FHIR R4B High-Priority Base & Workflow Resources - Phase 1 Part 2
Provider roles, healthcare services, organizations, appointments, groups, flags, episodes
"""

from typing import Optional, List
from pydantic import Field
from .foundation import BaseModel

# =============================================================================
# PRACTITIONER ROLE RESOURCES
# =============================================================================

class CreatePractitionerRoleInput(BaseModel):
    """Create a new PractitionerRole (roles/specialties for practitioners)."""
    active: Optional[bool] = Field(None, description="Whether record is in active use")
    period: Optional[dict] = Field(None, description="Period role is/was valid")
    practitioner: Optional[dict] = Field(None, description="Practitioner in role")
    organization: Optional[dict] = Field(None, description="Organization where role is available")
    code: Optional[List[dict]] = Field(None, description="Roles which practitioner may perform")
    specialty: Optional[List[dict]] = Field(None, description="Specific specialty of practitioner")
    location: Optional[List[dict]] = Field(None, description="Locations where practitioner works")
    healthcare_service: Optional[List[dict]] = Field(None, alias="healthcareService", description="Services provided")
    telecom: Optional[List[dict]] = Field(None, description="Contact details")
    available_time: Optional[List[dict]] = Field(None, alias="availableTime", description="Times practitioner is available")
    not_available: Optional[List[dict]] = Field(None, alias="notAvailable", description="Not available during this time")
    availability_exceptions: Optional[str] = Field(None, alias="availabilityExceptions", description="Description of availability exceptions")
    endpoint: Optional[List[dict]] = Field(None, description="Technical endpoints")

class SearchPractitionerRoleInput(BaseModel):
    """Search for PractitionerRole resources."""
    practitioner: Optional[str] = Field(None, description="Practitioner reference")
    organization: Optional[str] = Field(None, description="Organization reference")
    role: Optional[str] = Field(None, description="Practitioner role")
    specialty: Optional[str] = Field(None, description="Practitioner specialty")
    location: Optional[str] = Field(None, description="Location reference")
    service: Optional[str] = Field(None, description="Healthcare service")
    active: Optional[str] = Field(None, description="Whether role is active")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# HEALTHCARE SERVICE RESOURCES
# =============================================================================

class CreateHealthcareServiceInput(BaseModel):
    """Create a new HealthcareService (services offered by organization/practitioner)."""
    active: Optional[bool] = Field(None, description="Whether service is in active use")
    provided_by: Optional[dict] = Field(None, alias="providedBy", description="Organization providing service")
    category: Optional[List[dict]] = Field(None, description="Broad category of service")
    type: Optional[List[dict]] = Field(None, description="Type of service")
    specialty: Optional[List[dict]] = Field(None, description="Specialties handled")
    location: Optional[List[dict]] = Field(None, description="Locations where service is provided")
    name: Optional[str] = Field(None, description="Service name")
    comment: Optional[str] = Field(None, description="Additional description")
    extra_details: Optional[str] = Field(None, alias="extraDetails", description="Extra details about service")
    photo: Optional[dict] = Field(None, description="Facilitates quick identification")
    telecom: Optional[List[dict]] = Field(None, description="Contact details")
    coverage_area: Optional[List[dict]] = Field(None, alias="coverageArea", description="Geographic area served")
    service_provision_code: Optional[List[dict]] = Field(None, alias="serviceProvisionCode", description="Conditions under which service is available")
    eligibility: Optional[List[dict]] = Field(None, description="Eligibility requirements")
    program: Optional[List[dict]] = Field(None, description="Programs service is applicable to")
    characteristic: Optional[List[dict]] = Field(None, description="Service characteristics")
    communication: Optional[List[dict]] = Field(None, description="Languages spoken")
    referral_method: Optional[List[dict]] = Field(None, alias="referralMethod", description="Ways to refer patients")
    appointment_required: Optional[bool] = Field(None, alias="appointmentRequired", description="Is appointment required")
    available_time: Optional[List[dict]] = Field(None, alias="availableTime", description="Times service is available")
    not_available: Optional[List[dict]] = Field(None, alias="notAvailable", description="Not available during this time")
    availability_exceptions: Optional[str] = Field(None, alias="availabilityExceptions", description="Availability exceptions")
    endpoint: Optional[List[dict]] = Field(None, description="Technical endpoints")

class SearchHealthcareServiceInput(BaseModel):
    """Search for HealthcareService resources."""
    organization: Optional[str] = Field(None, description="Organization providing service")
    location: Optional[str] = Field(None, description="Location")
    name: Optional[str] = Field(None, description="Service name")
    service_category: Optional[str] = Field(None, alias="service-category", description="Service category")
    service_type: Optional[str] = Field(None, alias="service-type", description="Service type")
    specialty: Optional[str] = Field(None, description="Specialty")
    active: Optional[str] = Field(None, description="Active status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# ORGANIZATION AFFILIATION RESOURCES
# =============================================================================

class CreateOrganizationAffiliationInput(BaseModel):
    """Create a new OrganizationAffiliation (relationships between organizations)."""
    active: Optional[bool] = Field(None, description="Whether record is in active use")
    period: Optional[dict] = Field(None, description="Period affiliation is/was in effect")
    organization: Optional[dict] = Field(None, description="Organization where role is available")
    participating_organization: Optional[dict] = Field(None, alias="participatingOrganization", description="Organization that provides/receives services")
    network: Optional[List[dict]] = Field(None, description="Health insurance provider network")
    code: Optional[List[dict]] = Field(None, description="Roles organization holds")
    specialty: Optional[List[dict]] = Field(None, description="Specific specialty")
    location: Optional[List[dict]] = Field(None, description="Locations where role is performed")
    healthcare_service: Optional[List[dict]] = Field(None, alias="healthcareService", description="Healthcare services provided")
    telecom: Optional[List[dict]] = Field(None, description="Contact details")
    endpoint: Optional[List[dict]] = Field(None, description="Technical endpoints")

class SearchOrganizationAffiliationInput(BaseModel):
    """Search for OrganizationAffiliation resources."""
    organization: Optional[str] = Field(None, description="Organization reference")
    participating_organization: Optional[str] = Field(None, alias="participating-organization", description="Participating organization")
    location: Optional[str] = Field(None, description="Location")
    service: Optional[str] = Field(None, description="Healthcare service")
    role: Optional[str] = Field(None, description="Role code")
    specialty: Optional[str] = Field(None, description="Specialty")
    active: Optional[str] = Field(None, description="Active status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# PERSON RESOURCES
# =============================================================================

class CreatePersonInput(BaseModel):
    """Create a new Person resource (non-patient/practitioner person)."""
    active: Optional[bool] = Field(None, description="Record is in active use")
    name: Optional[List[dict]] = Field(None, description="Person's name")
    telecom: Optional[List[dict]] = Field(None, description="Contact details")
    gender: Optional[str] = Field(None, description="male | female | other | unknown")
    birth_date: Optional[str] = Field(None, alias="birthDate", description="Birth date")
    address: Optional[List[dict]] = Field(None, description="Addresses")
    photo: Optional[dict] = Field(None, description="Photo")
    managing_organization: Optional[dict] = Field(None, alias="managingOrganization", description="Organization managing record")
    link: Optional[List[dict]] = Field(None, description="Link to related person/patient")

class SearchPersonInput(BaseModel):
    """Search for Person resources."""
    name: Optional[str] = Field(None, description="Person's name")
    gender: Optional[str] = Field(None, description="Gender")
    birthdate: Optional[str] = Field(None, description="Birth date")
    address: Optional[str] = Field(None, description="Address")
    organization: Optional[str] = Field(None, description="Organization")
    telecom: Optional[str] = Field(None, description="Contact details")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# APPOINTMENT RESPONSE RESOURCES
# =============================================================================

class CreateAppointmentResponseInput(BaseModel):
    """Create a new AppointmentResponse (response to appointment request)."""
    appointment: dict = Field(..., description="Appointment responded to")
    participant_status: str = Field(..., alias="participantStatus", description="accepted | declined | tentative | needs-action")
    start: Optional[str] = Field(None, description="Time from appointment")
    end: Optional[str] = Field(None, description="Time to appointment")
    participant_type: Optional[List[dict]] = Field(None, alias="participantType", description="Role of participant")
    actor: Optional[dict] = Field(None, description="Person/location/device")
    comment: Optional[str] = Field(None, description="Additional comments")

class SearchAppointmentResponseInput(BaseModel):
    """Search for AppointmentResponse resources."""
    appointment: Optional[str] = Field(None, description="Appointment reference")
    actor: Optional[str] = Field(None, description="Actor reference")
    participant_status: Optional[str] = Field(None, alias="part-status", description="Participant status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# GROUP RESOURCES
# =============================================================================

class CreateGroupInput(BaseModel):
    """Create a new Group (collection of entities)."""
    type: str = Field(..., description="person | animal | practitioner | device | medication | substance")
    actual: bool = Field(..., description="Descriptive or actual")
    active: Optional[bool] = Field(None, description="Whether group is active")
    code: Optional[dict] = Field(None, description="Kind of Group members")
    name: Optional[str] = Field(None, description="Label for Group")
    quantity: Optional[int] = Field(None, description="Number of members")
    managing_entity: Optional[dict] = Field(None, alias="managingEntity", description="Entity managing group")
    characteristic: Optional[List[dict]] = Field(None, description="Include/exclude group members")
    member: Optional[List[dict]] = Field(None, description="Group members")

class SearchGroupInput(BaseModel):
    """Search for Group resources."""
    type: Optional[str] = Field(None, description="Group type")
    code: Optional[str] = Field(None, description="Group code")
    member: Optional[str] = Field(None, description="Member reference")
    managing_entity: Optional[str] = Field(None, alias="managing-entity", description="Managing entity")
    actual: Optional[str] = Field(None, description="Actual group")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# LIST RESOURCES
# =============================================================================

class CreateListInput(BaseModel):
    """Create a new List resource (information list)."""
    status: str = Field(..., description="current | retired | entered-in-error")
    mode: str = Field(..., description="working | snapshot | changes")
    title: Optional[str] = Field(None, description="List title")
    code: Optional[dict] = Field(None, description="List category")
    subject: Optional[dict] = Field(None, description="List subject")
    encounter: Optional[dict] = Field(None, description="Context for list")
    date: Optional[str] = Field(None, description="When list was prepared")
    source: Optional[dict] = Field(None, description="Who/what defined list")
    ordered_by: Optional[dict] = Field(None, alias="orderedBy", description="List order")
    note: Optional[List[dict]] = Field(None, description="Comments")
    entry: Optional[List[dict]] = Field(None, description="List entries")
    empty_reason: Optional[dict] = Field(None, alias="emptyReason", description="Why list is empty")

class SearchListInput(BaseModel):
    """Search for List resources."""
    patient: Optional[str] = Field(None, description="Patient")
    subject: Optional[str] = Field(None, description="Subject")
    encounter: Optional[str] = Field(None, description="Encounter")
    code: Optional[str] = Field(None, description="List category")
    date: Optional[str] = Field(None, description="Date")
    source: Optional[str] = Field(None, description="Source")
    status: Optional[str] = Field(None, description="Status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# FLAG RESOURCES
# =============================================================================

class CreateFlagInput(BaseModel):
    """Create a new Flag (patient alert/warning)."""
    status: str = Field(..., description="active | inactive | entered-in-error")
    code: dict = Field(..., description="Flag type")
    subject: dict = Field(..., description="Who/What is flag about")
    category: Optional[List[dict]] = Field(None, description="Clinical, administrative, etc.")
    period: Optional[dict] = Field(None, description="Time period flag is active")
    encounter: Optional[dict] = Field(None, description="Alert relevant encounter")
    author: Optional[dict] = Field(None, description="Flag creator")

class SearchFlagInput(BaseModel):
    """Search for Flag resources."""
    patient: Optional[str] = Field(None, description="Patient")
    subject: Optional[str] = Field(None, description="Subject")
    encounter: Optional[str] = Field(None, description="Encounter")
    author: Optional[str] = Field(None, description="Author")
    date: Optional[str] = Field(None, description="Date")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# EPISODE OF CARE RESOURCES
# =============================================================================

class CreateEpisodeOfCareInput(BaseModel):
    """Create a new EpisodeOfCare (care episode)."""
    status: str = Field(..., description="planned | waitlist | active | onhold | finished | cancelled | entered-in-error")
    patient: dict = Field(..., description="Patient for episode")
    status_history: Optional[List[dict]] = Field(None, alias="statusHistory", description="Status history")
    type: Optional[List[dict]] = Field(None, description="Episode type")
    diagnosis: Optional[List[dict]] = Field(None, description="Diagnosis")
    managing_organization: Optional[dict] = Field(None, alias="managingOrganization", description="Organization managing episode")
    period: Optional[dict] = Field(None, description="Episode time interval")
    referral_request: Optional[List[dict]] = Field(None, alias="referralRequest", description="Originating referral")
    care_manager: Optional[dict] = Field(None, alias="careManager", description="Care manager")
    team: Optional[List[dict]] = Field(None, description="Care team")
    account: Optional[List[dict]] = Field(None, description="Billing accounts")

class SearchEpisodeOfCareInput(BaseModel):
    """Search for EpisodeOfCare resources."""
    patient: Optional[str] = Field(None, description="Patient")
    status: Optional[str] = Field(None, description="Status")
    type: Optional[str] = Field(None, description="Episode type")
    organization: Optional[str] = Field(None, description="Organization")
    care_manager: Optional[str] = Field(None, alias="care-manager", description="Care manager")
    date: Optional[str] = Field(None, description="Episode date")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# Export all schemas
__all__ = [
    # PractitionerRole
    "CreatePractitionerRoleInput",
    "SearchPractitionerRoleInput",
    # HealthcareService
    "CreateHealthcareServiceInput",
    "SearchHealthcareServiceInput",
    # OrganizationAffiliation
    "CreateOrganizationAffiliationInput",
    "SearchOrganizationAffiliationInput",
    # Person
    "CreatePersonInput",
    "SearchPersonInput",
    # AppointmentResponse
    "CreateAppointmentResponseInput",
    "SearchAppointmentResponseInput",
    # Group
    "CreateGroupInput",
    "SearchGroupInput",
    # List
    "CreateListInput",
    "SearchListInput",
    # Flag
    "CreateFlagInput",
    "SearchFlagInput",
    # EpisodeOfCare
    "CreateEpisodeOfCareInput",
    "SearchEpisodeOfCareInput",
]
