"""Foundation schemas for FHIR resources and advanced operations"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


# ============================================================================
# FHIR Advanced Operations
# ============================================================================

class EverythingOperationInput(BaseModel):
    """Input schema for $everything operation (Patient or Group)."""
    resourceType: str = Field(..., description="Resource type (Patient or Group)")
    id: str = Field(..., description="Resource ID")
    since: Optional[str] = Field(None, alias="_since", description="Only include resources updated after this date")
    count: Optional[int] = Field(None, alias="_count", description="Maximum number of resources to return")
    type_list: Optional[List[str]] = Field(None, alias="_type", description="Resource types to include")
    
    class Config:
        populate_by_name = True


class DocumentOperationInput(BaseModel):
    """Input schema for $document operation (Composition)."""
    resourceType: str = Field(default="Composition", description="Must be Composition")
    id: str = Field(..., description="Composition ID")
    persist: Optional[bool] = Field(False, description="Whether to persist the generated document")
    graph: Optional[str] = Field(None, description="GraphDefinition to apply")


class BatchOperationInput(BaseModel):
    """Input schema for batch/transaction Bundle operations."""
    resourceType: str = Field(default="Bundle", description="Must be Bundle")
    type: str = Field(..., description="Bundle type: batch or transaction")
    entry: List[Dict[str, Any]] = Field(..., description="Bundle entries with request/resource")
    
    class Config:
        populate_by_name = True