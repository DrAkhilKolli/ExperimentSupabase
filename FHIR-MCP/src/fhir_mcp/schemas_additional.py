"""Additional FHIR schemas for extended resource support."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from .schemas.fhir_schemas import (
    CreateClaimInput as CoreCreateClaimInput,
    SearchClaimInput as CoreSearchClaimInput,
    CreateDocumentReferenceInput as CoreCreateDocumentReferenceInput,
    SearchDocumentReferenceInput as CoreSearchDocumentReferenceInput,
    CreateDeviceInput as CoreCreateDeviceInput,
    SearchDeviceInput as CoreSearchDeviceInput,
)
from .schemas.financial import (
    CreateInvoiceInput as CoreCreateInvoiceInput,
    SearchInvoiceInput as CoreSearchInvoiceInput,
    CreateChargeItemInput as CoreCreateChargeItemInput,
    SearchChargeItemInput as CoreSearchChargeItemInput,
)


# Re-export canonical models for backwards compatibility with historical imports
CreateClaimInput = CoreCreateClaimInput
SearchClaimInput = CoreSearchClaimInput
CreateDocumentReferenceInput = CoreCreateDocumentReferenceInput
SearchDocumentReferenceInput = CoreSearchDocumentReferenceInput
CreateDeviceInput = CoreCreateDeviceInput
SearchDeviceInput = CoreSearchDeviceInput
CreateInvoiceInput = CoreCreateInvoiceInput
SearchInvoiceInput = CoreSearchInvoiceInput
CreateChargeItemInput = CoreCreateChargeItemInput
SearchChargeItemInput = CoreSearchChargeItemInput


class CreateResearchStudyInput(BaseModel):
    """Input model for ResearchStudy resources."""

    status: str
    title: Optional[str] = None
    identifier: Optional[List[Dict[str, Any]]] = None
    category: Optional[List[Dict[str, Any]]] = None
    focus: Optional[List[Dict[str, Any]]] = None
    condition: Optional[List[Dict[str, Any]]] = None
    keyword: Optional[List[Dict[str, Any]]] = None
    description: Optional[str] = None
    period: Optional[Dict[str, Any]] = None
    site: Optional[List[Dict[str, Any]]] = None
    sponsor: Optional[Dict[str, Any]] = None
    principalInvestigator: Optional[Dict[str, Any]] = None
    protocol: Optional[List[Dict[str, Any]]] = None
    arm: Optional[List[Dict[str, Any]]] = None
    objective: Optional[List[Dict[str, Any]]] = None
    meta: Optional[Dict[str, Any]] = None


class SearchResearchStudyInput(BaseModel):
    """Search parameters for ResearchStudy resources."""

    identifier: Optional[str] = None
    keyword: Optional[str] = None
    sponsor: Optional[str] = None
    status: Optional[str] = None
    title: Optional[str] = None
    focus: Optional[str] = None
    condition: Optional[str] = None
    principalinvestigator: Optional[str] = None
    protocol: Optional[str] = None
    _id: Optional[str] = None


class CreateConsentInput(BaseModel):
    """Input model for Consent resources."""

    status: str
    scope: Dict[str, Any]
    category: List[Dict[str, Any]]
    patient: Dict[str, Any]
    dateTime: Optional[str] = None
    performer: Optional[List[Dict[str, Any]]] = None
    organization: Optional[List[Dict[str, Any]]] = None
    policy: Optional[List[Dict[str, Any]]] = None
    policyRule: Optional[Dict[str, Any]] = None
    verification: Optional[List[Dict[str, Any]]] = None
    provision: Optional[Dict[str, Any]] = None
    meta: Optional[Dict[str, Any]] = None


class SearchConsentInput(BaseModel):
    """Search parameters for Consent resources."""

    actor: Optional[str] = None
    category: Optional[str] = None
    date: Optional[str] = None
    identifier: Optional[str] = None
    organization: Optional[str] = None
    patient: Optional[str] = None
    performer: Optional[str] = None
    purpose: Optional[str] = None
    status: Optional[str] = None
    scope: Optional[str] = None
    data: Optional[str] = None
    securitylabel: Optional[str] = None
    _id: Optional[str] = None


__all__ = [
    "CreateClaimInput",
    "SearchClaimInput",
    "CreateInvoiceInput",
    "SearchInvoiceInput",
    "CreateChargeItemInput",
    "SearchChargeItemInput",
    "CreateDocumentReferenceInput",
    "SearchDocumentReferenceInput",
    "CreateDeviceInput",
    "SearchDeviceInput",
    "CreateResearchStudyInput",
    "SearchResearchStudyInput",
    "CreateConsentInput",
    "SearchConsentInput",
]
