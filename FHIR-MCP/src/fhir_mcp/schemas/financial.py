"""Financial schemas for FHIR resources"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel


# Invoice Resource
class CreateInvoiceInput(BaseModel):
    """Input model for Invoice resource - detailed bill for services."""
    status: str  # draft | issued | balanced | cancelled | entered-in-error
    identifier: Optional[List[Dict[str, Any]]] = None  # Business identifier for invoice
    type: Optional[Dict[str, Any]] = None  # Type of Invoice
    subject: Optional[Dict[str, Any]] = None  # Recipient(s) of goods and services
    recipient: Optional[Dict[str, Any]] = None  # Recipient of this invoice
    date: Optional[str] = None  # Invoice date / posting date
    participant: Optional[List[Dict[str, Any]]] = None  # Participant in creation of invoice
    issuer: Optional[Dict[str, Any]] = None  # Issuing organization
    account: Optional[Dict[str, Any]] = None  # Account that is being balanced
    lineItem: Optional[List[Dict[str, Any]]] = None  # Line items of this invoice
    totalPriceComponent: Optional[List[Dict[str, Any]]] = None  # Components of total line item price
    totalNet: Optional[Dict[str, Any]] = None  # Net total of invoice
    totalGross: Optional[Dict[str, Any]] = None  # Gross total of invoice
    paymentTerms: Optional[str] = None  # Payment details
    note: Optional[List[Dict[str, Any]]] = None  # Comments made about the invoice
    meta: Optional[Dict[str, Any]] = None  # Metadata about the resource


class SearchInvoiceInput(BaseModel):
    """Search parameters for Invoice resource."""
    account: Optional[str] = None
    date: Optional[str] = None
    identifier: Optional[str] = None
    issuer: Optional[str] = None
    participant: Optional[str] = None
    patient: Optional[str] = None
    recipient: Optional[str] = None
    status: Optional[str] = None
    subject: Optional[str] = None
    totalgross: Optional[str] = None
    totalnet: Optional[str] = None
    type: Optional[str] = None
    _id: Optional[str] = None


# ChargeItem Resource
class CreateChargeItemInput(BaseModel):
    """Input model for ChargeItem resource - individual charge details."""
    status: str  # planned | billable | not-billable | aborted | billed | entered-in-error | unknown
    code: Dict[str, Any]  # A code that identifies the charge, like a billing code
    subject: Dict[str, Any]  # Individual service was done for/to
    identifier: Optional[List[Dict[str, Any]]] = None  # Business identifier for this charge item
    definitionUri: Optional[List[str]] = None  # Defining information about the code of this charge item
    definitionCanonical: Optional[List[str]] = None  # Resource defining the code of this charge item
    context: Optional[Dict[str, Any]] = None  # Encounter / Episode associated with event
    occurrenceDateTime: Optional[str] = None  # When the charged service was applied
    occurrencePeriod: Optional[Dict[str, Any]] = None  # When the charged service was applied (period)
    occurrenceTiming: Optional[Dict[str, Any]] = None  # When the charged service was applied (timing)
    performer: Optional[List[Dict[str, Any]]] = None  # Who performed charged service
    performingOrganization: Optional[Dict[str, Any]] = None  # Organization providing the charged service
    requestingOrganization: Optional[Dict[str, Any]] = None  # Organization requesting the charged service
    costCenter: Optional[Dict[str, Any]] = None  # Organization that has ownership of the (potential, future) revenue
    quantity: Optional[Dict[str, Any]] = None  # Quantity of which the charge item has been serviced
    bodysite: Optional[List[Dict[str, Any]]] = None  # Anatomical location, if relevant
    factorOverride: Optional[float] = None  # Factor overriding the associated rules
    priceOverride: Optional[Dict[str, Any]] = None  # Price overriding the associated rules
    overrideReason: Optional[str] = None  # Reason for override
    enterer: Optional[Dict[str, Any]] = None  # Individual who was entering
    enteredDate: Optional[str] = None  # Date the charge item was entered
    reason: Optional[List[Dict[str, Any]]] = None  # Why was the charged service rendered?
    service: Optional[List[Dict[str, Any]]] = None  # Which rendered service is being charged?
    productReference: Optional[Dict[str, Any]] = None  # Product charged (reference)
    productCodeableConcept: Optional[Dict[str, Any]] = None  # Product charged (code)
    account: Optional[List[Dict[str, Any]]] = None  # Account to place this charge
    note: Optional[List[Dict[str, Any]]] = None  # Comments made about the ChargeItem
    supportingInformation: Optional[List[Dict[str, Any]]] = None  # Further information supporting this charge
    meta: Optional[Dict[str, Any]] = None  # Metadata about the resource


class SearchChargeItemInput(BaseModel):
    """Search parameters for ChargeItem resource."""
    account: Optional[str] = None
    code: Optional[str] = None
    context: Optional[str] = None
    entereddate: Optional[str] = None
    enterer: Optional[str] = None
    factoroverride: Optional[str] = None
    identifier: Optional[str] = None
    occurrence: Optional[str] = None
    patient: Optional[str] = None
    performerorganization: Optional[str] = None
    performerfunction: Optional[str] = None
    performeractor: Optional[str] = None
    priceoverride: Optional[str] = None
    quantity: Optional[str] = None
    requestingorganization: Optional[str] = None
    service: Optional[str] = None
    subject: Optional[str] = None
    _id: Optional[str] = None
