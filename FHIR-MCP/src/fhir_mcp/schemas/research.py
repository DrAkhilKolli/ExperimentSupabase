"""Research schemas for FHIR resources"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel


# EvidenceReport Resource
class CreateEvidenceReportInput(BaseModel):
    """Input model for EvidenceReport resource - clinical evidence and research findings."""
    status: str  # draft | active | retired | unknown
    url: Optional[str] = None  # Canonical identifier for this evidence report
    identifier: Optional[List[Dict[str, Any]]] = None  # Additional identifier for the report
    version: Optional[str] = None  # Business version of this summary
    title: Optional[str] = None  # Name for this summary (human friendly)
    citeAsReference: Optional[Dict[str, Any]] = None  # Citation for this report (reference)
    citeAsMarkdown: Optional[str] = None  # Citation for this report (markdown)
    type: Optional[Dict[str, Any]] = None  # Kind of report
    note: Optional[List[Dict[str, Any]]] = None  # Used for footnotes and annotations
    relatedIdentifier: Optional[List[Dict[str, Any]]] = None  # Identifiers for articles that may be related
    relatedArtifact: Optional[List[Dict[str, Any]]] = None  # Link or citation to artifact associated with the report
    subject: Optional[Dict[str, Any]] = None  # Focus of the report
    publisher: Optional[str] = None  # Name of the publisher
    contact: Optional[List[Dict[str, Any]]] = None  # Contact details for the publisher
    author: Optional[List[Dict[str, Any]]] = None  # Who authored the report
    editor: Optional[List[Dict[str, Any]]] = None  # Who edited the report
    reviewer: Optional[List[Dict[str, Any]]] = None  # Who reviewed the report
    endorser: Optional[List[Dict[str, Any]]] = None  # Who endorsed the report
    useContext: Optional[List[Dict[str, Any]]] = None  # The context that the content is intended to support
    relatesTo: Optional[List[Dict[str, Any]]] = None  # Relationships to other reports, documents, etc.
    section: Optional[List[Dict[str, Any]]] = None  # Composition is broken into sections
    meta: Optional[Dict[str, Any]] = None  # Metadata about the resource


class SearchEvidenceReportInput(BaseModel):
    """Search parameters for EvidenceReport resource."""
    url: Optional[str] = None
    identifier: Optional[str] = None
    version: Optional[str] = None
    title: Optional[str] = None
    status: Optional[str] = None
    publisher: Optional[str] = None
    context: Optional[str] = None
    _id: Optional[str] = None

