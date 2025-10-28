"""Additional FHIR tool operations for extended resource coverage."""

from typing import Dict, Any

from ..fhir_client import fhir_get, fhir_post
from ..schemas_additional import (
    CreateClaimInput,
    SearchClaimInput,
    CreateDocumentReferenceInput,
    SearchDocumentReferenceInput,
    CreateDeviceInput,
    SearchDeviceInput,
    CreateResearchStudyInput,
    SearchResearchStudyInput,
    CreateConsentInput,
    SearchConsentInput,
)
from ..tools.core import (
    create_document_reference as core_create_document_reference,
    search_document_references as core_search_document_references,
    create_invoice as core_create_invoice,
    search_invoices as core_search_invoices,
    create_charge_item as core_create_charge_item,
    search_charge_items as core_search_charge_items,
)


async def create_claim(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Claim resource and wrap the response."""
    data = CreateClaimInput(**payload)
    resource = data.model_dump(exclude_none=True)
    created = await fhir_post("Claim", resource)
    return {"claim": created}


async def search_claims(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Claim resources."""
    params = SearchClaimInput(**payload).model_dump(exclude_none=True)
    bundle = await fhir_get("Claim", params)
    entries = [entry.get("resource") for entry in bundle.get("entry", [])]
    return {"claims": entries}


async def create_invoice(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an Invoice resource with wrapped response."""
    invoice = await core_create_invoice(payload)
    return {"invoice": invoice}


async def search_invoices(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Proxy to the core invoice search implementation."""
    return await core_search_invoices(payload)


async def create_charge_item(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a ChargeItem resource with wrapped response."""
    charge_item = await core_create_charge_item(payload)
    return {"chargeItem": charge_item}


async def search_charge_items(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Proxy to the core charge item search implementation."""
    return await core_search_charge_items(payload)


async def create_document_reference(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a DocumentReference resource with wrapped response."""
    CreateDocumentReferenceInput(**payload)  # validation only
    doc = await core_create_document_reference(payload)
    return {"documentReference": doc}


async def search_document_references(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Proxy to the core DocumentReference search implementation."""
    SearchDocumentReferenceInput(**payload)
    return await core_search_document_references(payload)


async def create_device(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Device resource with wrapped response."""
    data = CreateDeviceInput(**payload)
    resource = data.model_dump(exclude_none=True)
    created = await fhir_post("Device", resource)
    return {"device": created}


async def search_devices(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Device resources."""
    params = SearchDeviceInput(**payload).model_dump(exclude_none=True)
    bundle = await fhir_get("Device", params)
    entries = [entry.get("resource") for entry in bundle.get("entry", [])]
    return {"devices": entries}


async def create_research_study(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a ResearchStudy resource."""
    data = CreateResearchStudyInput(**payload)
    resource = data.model_dump(exclude_none=True)
    created = await fhir_post("ResearchStudy", resource)
    return {"researchStudy": created}


async def search_research_studies(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ResearchStudy resources."""
    params = SearchResearchStudyInput(**payload).model_dump(exclude_none=True)
    bundle = await fhir_get("ResearchStudy", params)
    entries = [entry.get("resource") for entry in bundle.get("entry", [])]
    return {"researchStudies": entries}


async def create_consent(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Consent resource."""
    data = CreateConsentInput(**payload)
    resource = data.model_dump(exclude_none=True)
    created = await fhir_post("Consent", resource)
    return {"consent": created}


async def search_consents(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Consent resources."""
    params = SearchConsentInput(**payload).model_dump(exclude_none=True)
    bundle = await fhir_get("Consent", params)
    entries = [entry.get("resource") for entry in bundle.get("entry", [])]
    return {"consents": entries}


__all__ = [
    "create_claim",
    "search_claims",
    "create_invoice",
    "search_invoices",
    "create_charge_item",
    "search_charge_items",
    "create_document_reference",
    "search_document_references",
    "create_device",
    "search_devices",
    "create_research_study",
    "search_research_studies",
    "create_consent",
    "search_consents",
]
