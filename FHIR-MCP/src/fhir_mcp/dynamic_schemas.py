"""Dynamic FHIR schema validation."""
from typing import Dict, Any, Optional, Type, List
from pydantic import BaseModel, create_model
import json
from fhir.resources import (
    bundle,
    patient,
    observation,
    condition,
    encounter,
    organization,
    practitioner,
    medicationrequest
)

# Map resource types to their modules
RESOURCE_MODULES = {
    'Patient': patient,
    'Observation': observation,
    'Condition': condition,
    'Encounter': encounter,
    'Organization': organization,
    'Practitioner': practitioner,
    'MedicationRequest': medicationrequest,
    'Bundle': bundle
}

def get_fhir_model_class(resource_type: str) -> Type[BaseModel]:
    """Get FHIR model class for a resource type."""
    module = RESOURCE_MODULES.get(resource_type)
    if not module:
        raise ValueError(f"Unsupported resource type: {resource_type}")
    return getattr(module, resource_type)

class DynamicFHIRValidator:
    """Dynamic FHIR resource validator using Pydantic."""
    
    _cache: Dict[str, Type[BaseModel]] = {}
    
    @classmethod
    def validate_resource(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate a FHIR resource using its corresponding model."""
        if not isinstance(data, dict):
            raise ValueError("Resource must be a dictionary")
            
        resource_type = data.get("resourceType")
        if not resource_type:
            raise ValueError("Resource must have a resourceType")
            
        model = cls._get_or_create_model(resource_type)
        validated = model(**data)
        return validated.model_dump()
    
    @classmethod
    def _get_or_create_model(cls, resource_type: str) -> Type[BaseModel]:
        """Get or create a Pydantic model for a resource type."""
        if resource_type not in cls._cache:
            try:
                model_class = get_fhir_model_class(resource_type)
                cls._cache[resource_type] = model_class
            except Exception as e:
                raise ValueError(f"Failed to create model for {resource_type}: {str(e)}")
        return cls._cache[resource_type]

    @classmethod
    def validate_bundle(cls, bundle_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate a FHIR Bundle resource and its entries."""
        if bundle_data.get("resourceType") != "Bundle":
            raise ValueError("Resource must be a Bundle")
            
        # Validate bundle structure
        bundle_model = get_fhir_model_class("Bundle")
        validated_bundle = bundle_model(**bundle_data)
        
        # Validate each entry
        if "entry" in bundle_data:
            for entry in bundle_data["entry"]:
                if "resource" in entry:
                    entry["resource"] = cls.validate_resource(entry["resource"])
                    
        return validated_bundle.model_dump()