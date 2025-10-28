"""Clinical schemas for FHIR resources"""

from typing import Optional, List, Any, Dict
from pydantic import BaseModel


class CreateDiagnosticReportInput(BaseModel):
    """Input model for DiagnosticReport resource."""
    status: str
    code: dict
    subject: dict
    result: Optional[List[dict]] = None
    performer: Optional[List[dict]] = None
    conclusion: Optional[str] = None


class SearchDiagnosticReportInput(BaseModel):
    """Search parameters for DiagnosticReport resource."""
    patient: Optional[str] = None
    code: Optional[str] = None
    date: Optional[str] = None
    status: Optional[str] = None


class CreateObservationInput(BaseModel):
    """Input model for Observation resource."""
    status: str
    code: dict
    subject: dict
    value: Optional[dict] = None
    component: Optional[List[dict]] = None


class SearchObservationInput(BaseModel):
    """Search parameters for Observation resource."""
    patient: Optional[str] = None
    code: Optional[str] = None
    date: Optional[str] = None
    category: Optional[str] = None


class CreateConditionInput(BaseModel):
    """Input model for Condition resource."""
    clinicalStatus: dict
    verificationStatus: dict
    code: dict
    subject: dict
    onsetDateTime: Optional[str] = None
    abatementDateTime: Optional[str] = None


class SearchConditionInput(BaseModel):
    """Search parameters for Condition resource."""
    patient: Optional[str] = None
    category: Optional[str] = None
    clinical_status: Optional[str] = None
    code: Optional[str] = None
    onset_date: Optional[str] = None


# Composition Resource
class CreateCompositionInput(BaseModel):
    """Input model for Composition resource - document composition."""
    status: str  # preliminary | final | amended | entered-in-error
    type: Dict[str, Any]  # Kind of composition (LOINC code)
    subject: Optional[Dict[str, Any]] = None  # Who/what the composition is about
    date: str  # Composition editing time
    author: List[Dict[str, Any]]  # Who and/or what authored the composition
    title: str  # Human Readable name/title
    category: Optional[List[Dict[str, Any]]] = None  # Categorization of Composition
    encounter: Optional[Dict[str, Any]] = None  # Context of the Composition
    attester: Optional[List[Dict[str, Any]]] = None  # Attests to accuracy of composition
    custodian: Optional[Dict[str, Any]] = None  # Organization which maintains the composition
    relatesTo: Optional[List[Dict[str, Any]]] = None  # Relationships to other compositions/documents
    event: Optional[List[Dict[str, Any]]] = None  # The clinical service(s) being documented
    section: Optional[List[Dict[str, Any]]] = None  # Composition sections with content
    identifier: Optional[List[Dict[str, Any]]] = None  # Logical identifier
    meta: Optional[Dict[str, Any]] = None  # Metadata about the resource


class SearchCompositionInput(BaseModel):
    """Search parameters for Composition resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    type: Optional[str] = None
    date: Optional[str] = None
    author: Optional[str] = None
    title: Optional[str] = None
    status: Optional[str] = None
    encounter: Optional[str] = None
    category: Optional[str] = None
    identifier: Optional[str] = None
    _id: Optional[str] = None


# RiskAssessment Resource
class CreateRiskAssessmentInput(BaseModel):
    """Input model for RiskAssessment resource - predicted outcomes and risks."""
    status: str  # registered | preliminary | final | amended +
    subject: Dict[str, Any]  # Who/what does assessment apply to
    identifier: Optional[List[Dict[str, Any]]] = None  # Unique identifier
    basedOn: Optional[Dict[str, Any]] = None  # Request fulfilled by this assessment
    parent: Optional[Dict[str, Any]] = None  # Part of this occurrence
    method: Optional[Dict[str, Any]] = None  # Evaluation mechanism
    code: Optional[Dict[str, Any]] = None  # Type of assessment
    encounter: Optional[Dict[str, Any]] = None  # Where was assessment performed
    occurrenceDateTime: Optional[str] = None  # When was assessment made
    occurrencePeriod: Optional[Dict[str, Any]] = None  # When was assessment made (period)
    condition: Optional[Dict[str, Any]] = None  # Condition assessed
    performer: Optional[Dict[str, Any]] = None  # Who did assessment
    reasonCode: Optional[List[Dict[str, Any]]] = None  # Why the assessment was necessary
    reasonReference: Optional[List[Dict[str, Any]]] = None  # Why the assessment was necessary (reference)
    basis: Optional[List[Dict[str, Any]]] = None  # Information used in assessment
    prediction: Optional[List[Dict[str, Any]]] = None  # Outcome predicted
    mitigation: Optional[str] = None  # How to reduce risk
    note: Optional[List[Dict[str, Any]]] = None  # Comments on the risk assessment
    meta: Optional[Dict[str, Any]] = None  # Metadata about the resource


class SearchRiskAssessmentInput(BaseModel):
    """Search parameters for RiskAssessment resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    encounter: Optional[str] = None
    condition: Optional[str] = None
    method: Optional[str] = None
    performer: Optional[str] = None
    date: Optional[str] = None
    identifier: Optional[str] = None
    status: Optional[str] = None
    _id: Optional[str] = None
