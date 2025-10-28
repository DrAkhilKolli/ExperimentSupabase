"""
Terminology management module for FHIR-MCP.

Supports:
- SNOMED CT (RF2 format)
- LOINC (CSV format)
- ICD-10-CM (XML format)
- CPT codes
- FHIR CodeSystem/ValueSet/ConceptMap
- Local StructureDefinitions

Works WITHOUT LLM - pure terminology operations.
"""

from .rf2_models import (
    RF2FileReader,
    RF2Concept,
    RF2Description,
    RF2Relationship,
    RF2ContentType,
    RF2FileType
)

__all__ = [
    "RF2FileReader",
    "RF2Concept",
    "RF2Description",
    "RF2Relationship",
    "RF2ContentType",
    "RF2FileType",
]
