"""Backward-compatible shim exposing additional tool operations at module level."""

from .tools import additional as _additional
from .tools import core as _core

create_claim = _additional.create_claim
search_claims = _additional.search_claims
create_invoice = _additional.create_invoice
search_invoices = _additional.search_invoices
create_charge_item = _additional.create_charge_item
search_charge_items = _additional.search_charge_items
create_document_reference = _additional.create_document_reference
search_document_references = _additional.search_document_references
create_device = _additional.create_device
search_devices = _additional.search_devices
create_research_study = _additional.create_research_study
search_research_studies = _additional.search_research_studies
create_consent = _additional.create_consent
search_consents = _additional.search_consents
create_organization = _core.create_organization
create_practitioner = _core.create_practitioner

__all__ = list(_additional.__all__) + [
    "create_organization",
    "create_practitioner",
]
