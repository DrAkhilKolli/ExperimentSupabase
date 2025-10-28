"""
FHIR Resource Schemas Package.
This package provides Pydantic models for all supported FHIR resources.
"""

from .fhir_schemas import *
from .constants import *
from . import administrative, clinical, financial, foundation, medication, documentation, workflow, research

# Phase 1 FHIR R4B Resources (Complete set - includes core, complete, and comprehensive resources)
from . import complete_resources
from . import comprehensive_resources

# Phase 2 FHIR R4B Resources (15 new resources - Financial & Administrative)
from . import phase2_financial

# Phase 3 FHIR R4B Resources (17 new resources - Specialized Clinical)
from . import phase3_specialized_clinical

# Phase 4 FHIR R4B Resources (16 new resources - Foundation & Metadata)
from . import phase4_foundation_metadata

# Phase 5 FHIR R4B Resources (23 new resources - Remaining Resources)
from . import phase5_remaining

# Import advanced operation schemas from foundation
from .foundation import (
    EverythingOperationInput,
    DocumentOperationInput,
    BatchOperationInput,
)

__all__ = [
    # Core Resource Models
    'ResourceIdInput',
    'ResourceUpdateInput',
    'ResourceHistoryInput',
    'BulkExportInput',
    'TransactionInput',
    'SearchPatientInput',
    'SearchPractitionerInput',
    'SearchOrganizationInput',
    'SearchMedicationInput',

    # Additional Core Models
    'CreateGroupInput',
    'SearchGroupInput',
    'CreatePersonInput',
    'SearchPersonInput',
    'CreateHealthcareServiceInput',
    'SearchHealthcareServiceInput',
    'CreateEndpointInput',
    'SearchEndpointInput',

    # Clinical Models
    'CreateClinicalImpressionInput',
    'SearchClinicalImpressionInput',
    'CreateFamilyMemberHistoryInput',
    'SearchFamilyMemberHistoryInput',
    'CreateMolecularSequenceInput',
    'SearchMolecularSequenceInput',
    'CreateSpecimenInput',
    'SearchSpecimenInput',
    'CreateBodyStructureInput',
    'SearchBodyStructureInput',

    # Diagnostic Models
    'CreateImagingStudyInput',
    'SearchImagingStudyInput',
    'CreateMediaInput',
    'SearchMediaInput',
    
    # Advanced Operations
    'EverythingOperationInput',
    'DocumentOperationInput',
    'BatchOperationInput',
    
    # And so on for all other resource categories...
]