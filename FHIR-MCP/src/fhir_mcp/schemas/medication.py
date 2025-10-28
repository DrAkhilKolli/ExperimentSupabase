"""Medication schemas for FHIR resources"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel


# MedicationDispense Resource
class CreateMedicationDispenseInput(BaseModel):
    """Input model for MedicationDispense resource - dispensing medication event."""
    status: str  # preparation | in-progress | cancelled | on-hold | completed | entered-in-error | stopped | declined | unknown
    medicationCodeableConcept: Optional[Dict[str, Any]] = None  # What medication was supplied (code)
    medicationReference: Optional[Dict[str, Any]] = None  # What medication was supplied (reference)
    subject: Optional[Dict[str, Any]] = None  # Who the dispense is for
    context: Optional[Dict[str, Any]] = None  # Encounter / Episode associated with event
    performer: Optional[List[Dict[str, Any]]] = None  # Who performed event
    location: Optional[Dict[str, Any]] = None  # Where the dispense occurred
    authorizingPrescription: Optional[List[Dict[str, Any]]] = None  # Medication order that authorizes the dispense
    type: Optional[Dict[str, Any]] = None  # Trial fill, partial fill, emergency fill, etc.
    quantity: Optional[Dict[str, Any]] = None  # Amount dispensed
    daysSupply: Optional[Dict[str, Any]] = None  # Amount of medication expressed as a timing amount
    whenPrepared: Optional[str] = None  # When product was packaged and reviewed
    whenHandedOver: Optional[str] = None  # When product was given out
    destination: Optional[Dict[str, Any]] = None  # Where the medication was sent
    receiver: Optional[List[Dict[str, Any]]] = None  # Who collected the medication
    note: Optional[List[Dict[str, Any]]] = None  # Information about the dispense
    dosageInstruction: Optional[List[Dict[str, Any]]] = None  # How the medication is to be used
    substitution: Optional[Dict[str, Any]] = None  # Whether a substitution was performed
    detectedIssue: Optional[List[Dict[str, Any]]] = None  # Clinical issue with action
    eventHistory: Optional[List[Dict[str, Any]]] = None  # A list of relevant lifecycle events
    identifier: Optional[List[Dict[str, Any]]] = None  # External identifier
    category: Optional[Dict[str, Any]] = None  # Type of medication dispense
    meta: Optional[Dict[str, Any]] = None  # Metadata about the resource


class SearchMedicationDispenseInput(BaseModel):
    """Search parameters for MedicationDispense resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    medication: Optional[str] = None
    code: Optional[str] = None
    prescription: Optional[str] = None
    status: Optional[str] = None
    context: Optional[str] = None
    performer: Optional[str] = None
    type: Optional[str] = None
    whenhandedover: Optional[str] = None
    whenprepared: Optional[str] = None
    destination: Optional[str] = None
    receiver: Optional[str] = None
    identifier: Optional[str] = None
    _id: Optional[str] = None


# MedicationStatement Resource
class CreateMedicationStatementInput(BaseModel):
    """Input model for MedicationStatement resource - record of medication being taken."""
    status: str  # active | completed | entered-in-error | intended | stopped | on-hold | unknown | not-taken
    medicationCodeableConcept: Optional[Dict[str, Any]] = None  # What medication was taken (code)
    medicationReference: Optional[Dict[str, Any]] = None  # What medication was taken (reference)
    subject: Dict[str, Any]  # Who is/was taking the medication
    context: Optional[Dict[str, Any]] = None  # Encounter / Episode associated with statement
    effectiveDateTime: Optional[str] = None  # The date/time or interval when the medication is/was/will be taken
    effectivePeriod: Optional[Dict[str, Any]] = None  # The date/time or interval when the medication is/was/will be taken (period)
    dateAsserted: Optional[str] = None  # When the statement was asserted
    informationSource: Optional[Dict[str, Any]] = None  # Person or organization that provided information
    derivedFrom: Optional[List[Dict[str, Any]]] = None  # Link to information used to derive statement
    reasonCode: Optional[List[Dict[str, Any]]] = None  # Reason for why the medication is being/was taken
    reasonReference: Optional[List[Dict[str, Any]]] = None  # Condition or observation that supports why medication is being/was taken
    note: Optional[List[Dict[str, Any]]] = None  # Further information about the statement
    dosage: Optional[List[Dict[str, Any]]] = None  # Details of how medication is/was taken or should be taken
    identifier: Optional[List[Dict[str, Any]]] = None  # External identifier
    basedOn: Optional[List[Dict[str, Any]]] = None  # Fulfils plan, proposal or order
    partOf: Optional[List[Dict[str, Any]]] = None  # Part of referenced event
    category: Optional[Dict[str, Any]] = None  # Type of medication usage
    meta: Optional[Dict[str, Any]] = None  # Metadata about the resource


class SearchMedicationStatementInput(BaseModel):
    """Search parameters for MedicationStatement resource."""
    patient: Optional[str] = None
    subject: Optional[str] = None
    medication: Optional[str] = None
    code: Optional[str] = None
    status: Optional[str] = None
    context: Optional[str] = None
    effective: Optional[str] = None
    source: Optional[str] = None
    category: Optional[str] = None
    identifier: Optional[str] = None
    _id: Optional[str] = None
