"""
Pydantic schemas for MCP Terminology Tools.

These schemas define the input/output structures for terminology operations
exposed as MCP tools.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


# ============================================================================
# Search Terminology
# ============================================================================

class SearchTerminologyInput(BaseModel):
    """Input schema for searching across all terminology systems."""
    
    query: str = Field(
        ...,
        description="Search query text (required). Searches across code, display, and definition.",
        min_length=1
    )
    system: Optional[str] = Field(
        None,
        description="Filter by system URI (optional). Examples: http://snomed.info/sct, http://loinc.org"
    )
    language: str = Field(
        "en",
        description="Language code for search results, default 'en' (optional)"
    )
    limit: int = Field(
        20,
        description="Maximum number of results to return, default 20, max 100 (optional)",
        ge=1,
        le=100
    )
    offset: int = Field(
        0,
        description="Pagination offset for results, default 0 (optional)",
        ge=0
    )
    includeInactive: bool = Field(
        False,
        description="Include inactive/deprecated codes in results, default false (optional)"
    )


# ============================================================================
# Lookup Code
# ============================================================================

class LookupCodeInput(BaseModel):
    """Input schema for looking up detailed code information."""
    
    system: str = Field(
        ...,
        description="System URI (required). Examples: http://snomed.info/sct, http://loinc.org, http://hl7.org/fhir/sid/icd-10-cm",
        min_length=1
    )
    code: str = Field(
        ...,
        description="Code value (required)",
        min_length=1
    )
    language: str = Field(
        "en",
        description="Language code for descriptions, default 'en' (optional)"
    )
    properties: Optional[List[str]] = Field(
        None,
        description="List of property names to return (optional). If not specified, all properties are returned."
    )


# ============================================================================
# Validate Code
# ============================================================================

class ValidateCodeInput(BaseModel):
    """Input schema for validating a code exists in a system."""
    
    system: str = Field(
        ...,
        description="System URI (required)",
        min_length=1
    )
    code: str = Field(
        ...,
        description="Code value to validate (required)",
        min_length=1
    )
    display: Optional[str] = Field(
        None,
        description="Display text to validate against the code (optional). If provided, will check if display matches."
    )


# ============================================================================
# Concept Hierarchy
# ============================================================================

class ConceptHierarchyInput(BaseModel):
    """Input schema for retrieving concept hierarchy."""
    
    system: str = Field(
        ...,
        description="System URI (required). Currently only supports SNOMED CT: http://snomed.info/sct",
        min_length=1
    )
    code: str = Field(
        ...,
        description="Code value (required)",
        min_length=1
    )
    direction: str = Field(
        "ancestors",
        description="Direction to traverse: 'ancestors' (parent concepts) or 'descendants' (child concepts)"
    )
    maxDepth: int = Field(
        5,
        description="Maximum depth to traverse, default 5, max 10 (optional)",
        ge=1,
        le=10
    )
    
    @validator("direction")
    def validate_direction(cls, v):
        """Validate direction is either ancestors or descendants."""
        if v.lower() not in ["ancestors", "descendants"]:
            raise ValueError("direction must be 'ancestors' or 'descendants'")
        return v.lower()


# ============================================================================
# Expand ValueSet
# ============================================================================

class ExpandValueSetInput(BaseModel):
    """Input schema for expanding a FHIR ValueSet."""
    
    url: str = Field(
        ...,
        description="ValueSet canonical URL (required). Example: http://hl7.org/fhir/ValueSet/condition-code",
        min_length=1
    )
    filter: Optional[str] = Field(
        None,
        description="Filter text to narrow expansion results (optional)"
    )
    limit: int = Field(
        100,
        description="Maximum number of codes to return, default 100, max 500 (optional)",
        ge=1,
        le=500
    )
    offset: int = Field(
        0,
        description="Pagination offset, default 0 (optional)",
        ge=0
    )


# ============================================================================
# Translate Code
# ============================================================================

class TranslateCodeInput(BaseModel):
    """Input schema for translating a code between systems."""
    
    system: str = Field(
        ...,
        description="Source system URI (required)",
        min_length=1
    )
    code: str = Field(
        ...,
        description="Source code value (required)",
        min_length=1
    )
    targetSystem: Optional[str] = Field(
        None,
        description="Target system URI (optional). If not specified, returns all available mappings."
    )


# ============================================================================
# Get Statistics
# ============================================================================

class GetTerminologyStatisticsInput(BaseModel):
    """Input schema for getting terminology statistics (no parameters needed)."""
    pass


# ============================================================================
# Output Schemas (for documentation/validation)
# ============================================================================

class TerminologySearchResult(BaseModel):
    """Single search result from terminology search."""
    
    system: str = Field(..., description="System URI")
    code: str = Field(..., description="Code value")
    display: str = Field(..., description="Preferred display term")
    definition: Optional[str] = Field(None, description="Code definition")
    status: str = Field(..., description="Code status: active or inactive")
    rank: float = Field(..., description="Search relevance rank (0.0-1.0)")


class SearchTerminologyOutput(BaseModel):
    """Output schema for terminology search."""
    
    total: int = Field(..., description="Total number of matching results")
    offset: int = Field(..., description="Pagination offset")
    limit: int = Field(..., description="Result limit")
    results: List[TerminologySearchResult] = Field(..., description="Search results")


class CodeDesignation(BaseModel):
    """Code designation/synonym in a specific language."""
    
    language: str = Field(..., description="Language code")
    use: str = Field(..., description="Designation use/type")
    value: str = Field(..., description="Designation text")


class LookupCodeOutput(BaseModel):
    """Output schema for code lookup."""
    
    system: str = Field(..., description="System URI")
    code: str = Field(..., description="Code value")
    display: str = Field(..., description="Preferred display term")
    definition: Optional[str] = Field(None, description="Code definition")
    status: str = Field(..., description="Code status")
    properties: Dict[str, Any] = Field({}, description="Code properties")
    designations: List[CodeDesignation] = Field([], description="Alternative designations")


class ValidateCodeOutput(BaseModel):
    """Output schema for code validation."""
    
    result: bool = Field(..., description="True if code is valid")
    message: str = Field(..., description="Validation message")
    display: Optional[str] = Field(None, description="Correct display term (if valid)")


class HierarchyNode(BaseModel):
    """Single node in concept hierarchy."""
    
    code: str = Field(..., description="Concept code")
    display: str = Field(..., description="Concept display term")
    level: int = Field(..., description="Distance from source concept (0 = source)")
    relationship: str = Field(..., description="Relationship type (e.g., IS-A)")


class ConceptHierarchyOutput(BaseModel):
    """Output schema for concept hierarchy."""
    
    system: str = Field(..., description="System URI")
    code: str = Field(..., description="Source code")
    direction: str = Field(..., description="Traversal direction")
    hierarchy: List[HierarchyNode] = Field(..., description="Hierarchical relationships")


class ValueSetContains(BaseModel):
    """Single code in ValueSet expansion."""
    
    system: str = Field(..., description="System URI")
    code: str = Field(..., description="Code value")
    display: str = Field(..., description="Display term")


class ValueSetExpansion(BaseModel):
    """ValueSet expansion details."""
    
    timestamp: str = Field(..., description="Expansion timestamp (ISO 8601)")
    total: int = Field(..., description="Total number of codes in expansion")
    offset: int = Field(..., description="Pagination offset")
    contains: List[ValueSetContains] = Field(..., description="Codes in expansion")


class ExpandValueSetOutput(BaseModel):
    """Output schema for ValueSet expansion."""
    
    url: str = Field(..., description="ValueSet canonical URL")
    name: str = Field(..., description="ValueSet name")
    title: str = Field(..., description="ValueSet title")
    status: str = Field(..., description="ValueSet status")
    expansion: ValueSetExpansion = Field(..., description="Expansion results")


class TranslatedConcept(BaseModel):
    """Target concept in code translation."""
    
    system: str = Field(..., description="Target system URI")
    code: str = Field(..., description="Target code")
    display: str = Field(..., description="Target display term")


class TranslationMatch(BaseModel):
    """Single translation match."""
    
    equivalence: str = Field(..., description="Equivalence type: equivalent, equal, wider, narrower, etc.")
    concept: TranslatedConcept = Field(..., description="Target concept")


class TranslateCodeOutput(BaseModel):
    """Output schema for code translation."""
    
    result: bool = Field(..., description="True if translation found")
    message: str = Field(..., description="Translation message")
    matches: List[TranslationMatch] = Field(..., description="Translation matches")


class TerminologySystemStatistics(BaseModel):
    """Statistics for a single terminology system."""
    
    system: str = Field(..., description="System URI")
    name: str = Field(..., description="System name")
    totalCodes: int = Field(..., description="Total number of codes")
    activeCodes: int = Field(..., description="Number of active codes")
    lastUpdated: str = Field(..., description="Last update date/version")


class GetTerminologyStatisticsOutput(BaseModel):
    """Output schema for terminology statistics."""
    
    timestamp: str = Field(..., description="Statistics generation timestamp")
    systems: List[TerminologySystemStatistics] = Field(..., description="Statistics by system")
