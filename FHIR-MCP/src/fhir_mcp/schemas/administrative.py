"""Administrative schemas for FHIR resources"""

from typing import Optional, List
from pydantic import BaseModel


class CreateLocationInput(BaseModel):
    """Input model for Location resource."""
    name: str
    type: str
    status: str
    mode: Optional[str] = None
    telecom: Optional[List[dict]] = None
    address: Optional[dict] = None
    
class SearchLocationInput(BaseModel):
    """Search parameters for Location resource."""
    name: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None
    mode: Optional[str] = None

class CreateScheduleInput(BaseModel):
    """Input model for Schedule resource."""
    actor: List[dict]
    planningHorizon: Optional[dict] = None
    comment: Optional[str] = None

class SearchScheduleInput(BaseModel):
    """Search parameters for Schedule resource."""
    actor: Optional[str] = None
    date: Optional[str] = None
    service_type: Optional[str] = None

class CreateSlotInput(BaseModel):
    """Input model for Slot resource."""
    schedule: dict
    start: str
    end: str
    status: str = "free"

class SearchSlotInput(BaseModel):
    """Search parameters for Slot resource."""
    schedule: Optional[str] = None
    start: Optional[str] = None
    end: Optional[str] = None
    status: Optional[str] = None

class CreateAppointmentInput(BaseModel):
    """Input model for Appointment resource."""
    status: str
    participant: List[dict]
    start: str
    end: str
    priority: Optional[int] = None

class SearchAppointmentInput(BaseModel):
    """Search parameters for Appointment resource."""
    patient: Optional[str] = None
    practitioner: Optional[str] = None
    date: Optional[str] = None
    status: Optional[str] = None

class CreateAppointmentResponseInput(BaseModel):
    """Input model for AppointmentResponse resource."""
    appointment: dict
    actor: dict
    participantStatus: str

class SearchAppointmentResponseInput(BaseModel):
    """Search parameters for AppointmentResponse resource."""
    appointment: Optional[str] = None
    actor: Optional[str] = None
    status: Optional[str] = None