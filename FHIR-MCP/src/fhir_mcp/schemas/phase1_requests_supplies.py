"""
FHIR R4B High-Priority Request/Supply/Device Resources - Phase 1 Part 3
Request groups, nutrition orders, vision prescriptions, supplies, biologics, device requests
"""

from typing import Optional, List
from pydantic import Field
from .foundation import BaseModel

# =============================================================================
# REQUEST GROUP RESOURCES
# =============================================================================

class CreateRequestGroupInput(BaseModel):
    """Create a new RequestGroup (group of related service requests)."""
    status: str = Field(..., description="draft | active | on-hold | revoked | completed | entered-in-error | unknown")
    intent: str = Field(..., description="proposal | plan | directive | order | original-order | reflex-order | filler-order | instance-order | option")
    subject: Optional[dict] = Field(None, description="Who request group is for")
    encounter: Optional[dict] = Field(None, description="Encounter for request")
    authored_on: Optional[str] = Field(None, alias="authoredOn", description="When request group was authored")
    author: Optional[dict] = Field(None, description="Device or practitioner that authored")
    reason_code: Optional[List[dict]] = Field(None, alias="reasonCode", description="Why request group is needed")
    reason_reference: Optional[List[dict]] = Field(None, alias="reasonReference", description="Why request group is needed reference")
    note: Optional[List[dict]] = Field(None, description="Additional notes")
    action: Optional[List[dict]] = Field(None, description="Proposed actions")
    priority: Optional[str] = Field(None, description="routine | urgent | asap | stat")
    code: Optional[dict] = Field(None, description="What's being requested")
    replaces: Optional[List[dict]] = Field(None, description="Request(s) replaced by this request")
    group_identifier: Optional[dict] = Field(None, alias="groupIdentifier", description="Composite request identifier")
    instantiates_canonical: Optional[List[str]] = Field(None, alias="instantiatesCanonical", description="Canonical URL")
    instantiates_uri: Optional[List[str]] = Field(None, alias="instantiatesUri", description="Instantiates external protocol")
    based_on: Optional[List[dict]] = Field(None, alias="basedOn", description="Fulfills plan/proposal")

class SearchRequestGroupInput(BaseModel):
    """Search for RequestGroup resources."""
    patient: Optional[str] = Field(None, description="Patient")
    subject: Optional[str] = Field(None, description="Subject")
    encounter: Optional[str] = Field(None, description="Encounter")
    author: Optional[str] = Field(None, description="Author")
    authored: Optional[str] = Field(None, description="Authored date")
    status: Optional[str] = Field(None, description="Status")
    intent: Optional[str] = Field(None, description="Intent")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# NUTRITION ORDER RESOURCES
# =============================================================================

class CreateNutritionOrderInput(BaseModel):
    """Create a new NutritionOrder (diet/nutrition order)."""
    status: str = Field(..., description="draft | active | on-hold | revoked | completed | entered-in-error | unknown")
    intent: str = Field(..., description="proposal | plan | directive | order | original-order | reflex-order | filler-order | instance-order | option")
    patient: dict = Field(..., description="Patient nutrition order is for")
    encounter: Optional[dict] = Field(None, description="Encounter for nutrition order")
    date_time: str = Field(..., alias="dateTime", description="Date and time order was requested")
    orderer: Optional[dict] = Field(None, description="Who ordered the diet")
    allergy_intolerance: Optional[List[dict]] = Field(None, alias="allergyIntolerance", description="Allergy/intolerance")
    food_preference_modifier: Optional[List[dict]] = Field(None, alias="foodPreferenceModifier", description="Dietary preferences")
    exclude_food_modifier: Optional[List[dict]] = Field(None, alias="excludeFoodModifier", description="Foods to exclude")
    oral_diet: Optional[dict] = Field(None, alias="oralDiet", description="Oral diet components")
    supplement: Optional[List[dict]] = Field(None, description="Supplement components")
    enteral_formula: Optional[dict] = Field(None, alias="enteralFormula", description="Enteral formula components")
    note: Optional[List[dict]] = Field(None, description="Comments")

class SearchNutritionOrderInput(BaseModel):
    """Search for NutritionOrder resources."""
    patient: Optional[str] = Field(None, description="Patient")
    encounter: Optional[str] = Field(None, description="Encounter")
    datetime: Optional[str] = Field(None, description="Date time")
    provider: Optional[str] = Field(None, description="Provider")
    status: Optional[str] = Field(None, description="Status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# VISION PRESCRIPTION RESOURCES
# =============================================================================

class CreateVisionPrescriptionInput(BaseModel):
    """Create a new VisionPrescription (eyewear prescription)."""
    status: str = Field(..., description="active | cancelled | draft | entered-in-error")
    patient: dict = Field(..., description="Patient prescription is for")
    created: str = Field(..., description="When prescription was written")
    prescriber: dict = Field(..., description="Who authorized prescription")
    encounter: Optional[dict] = Field(None, description="Encounter prescription created during")
    date_written: Optional[str] = Field(None, alias="dateWritten", description="When prescription was written")
    lens_specification: List[dict] = Field(..., alias="lensSpecification", description="Vision lens authorization")

class SearchVisionPrescriptionInput(BaseModel):
    """Search for VisionPrescription resources."""
    patient: Optional[str] = Field(None, description="Patient")
    prescriber: Optional[str] = Field(None, description="Prescriber")
    encounter: Optional[str] = Field(None, description="Encounter")
    datewritten: Optional[str] = Field(None, description="Date written")
    status: Optional[str] = Field(None, description="Status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# SUPPLY REQUEST RESOURCES
# =============================================================================

class CreateSupplyRequestInput(BaseModel):
    """Create a new SupplyRequest (request for supplies)."""
    status: Optional[str] = Field(None, description="draft | active | suspended | cancelled | completed | entered-in-error | unknown")
    category: Optional[dict] = Field(None, description="Category of supply")
    priority: Optional[str] = Field(None, description="routine | urgent | asap | stat")
    item_codeable_concept: Optional[dict] = Field(None, alias="itemCodeableConcept", description="Item requested")
    item_reference: Optional[dict] = Field(None, alias="itemReference", description="Item requested reference")
    quantity: dict = Field(..., description="Requested quantity")
    parameter: Optional[List[dict]] = Field(None, description="Ordered item details")
    occurrence_datetime: Optional[str] = Field(None, alias="occurrenceDateTime", description="When needed")
    occurrence_period: Optional[dict] = Field(None, alias="occurrencePeriod", description="When needed period")
    occurrence_timing: Optional[dict] = Field(None, alias="occurrenceTiming", description="When needed timing")
    authored_on: Optional[str] = Field(None, alias="authoredOn", description="When request was created")
    requester: Optional[dict] = Field(None, description="Who/what requested")
    supplier: Optional[List[dict]] = Field(None, description="Preferred suppliers")
    reason_code: Optional[List[dict]] = Field(None, alias="reasonCode", description="Why supply is needed")
    reason_reference: Optional[List[dict]] = Field(None, alias="reasonReference", description="Why reference")
    deliver_from: Optional[dict] = Field(None, alias="deliverFrom", description="Where from")
    deliver_to: Optional[dict] = Field(None, alias="deliverTo", description="Where to")

class SearchSupplyRequestInput(BaseModel):
    """Search for SupplyRequest resources."""
    requester: Optional[str] = Field(None, description="Requester")
    subject: Optional[str] = Field(None, description="Subject")
    category: Optional[str] = Field(None, description="Category")
    status: Optional[str] = Field(None, description="Status")
    supplier: Optional[str] = Field(None, description="Supplier")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# SUPPLY DELIVERY RESOURCES
# =============================================================================

class CreateSupplyDeliveryInput(BaseModel):
    """Create a new SupplyDelivery (delivery of supplies)."""
    status: Optional[str] = Field(None, description="in-progress | completed | abandoned | entered-in-error")
    patient: Optional[dict] = Field(None, description="Patient for whom supply was delivered")
    type: Optional[dict] = Field(None, description="Category of dispense event")
    supplied_item: Optional[dict] = Field(None, alias="suppliedItem", description="Item being delivered")
    occurrence_datetime: Optional[str] = Field(None, alias="occurrenceDateTime", description="When delivered")
    occurrence_period: Optional[dict] = Field(None, alias="occurrencePeriod", description="Delivery period")
    occurrence_timing: Optional[dict] = Field(None, alias="occurrenceTiming", description="Delivery timing")
    supplier: Optional[dict] = Field(None, description="Who delivered")
    destination: Optional[dict] = Field(None, description="Where delivered to")
    receiver: Optional[List[dict]] = Field(None, description="Who received")
    based_on: Optional[List[dict]] = Field(None, alias="basedOn", description="Fulfills plan/proposal")
    part_of: Optional[List[dict]] = Field(None, alias="partOf", description="Part of referenced event")

class SearchSupplyDeliveryInput(BaseModel):
    """Search for SupplyDelivery resources."""
    patient: Optional[str] = Field(None, description="Patient")
    supplier: Optional[str] = Field(None, description="Supplier")
    status: Optional[str] = Field(None, description="Status")
    receiver: Optional[str] = Field(None, description="Receiver")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# BIOLOGICALLY DERIVED PRODUCT RESOURCES
# =============================================================================

class CreateBiologicallyDerivedProductInput(BaseModel):
    """Create a new BiologicallyDerivedProduct (blood, tissue products)."""
    product_category: Optional[str] = Field(None, alias="productCategory", description="organ | tissue | fluid | cells | biologicalAgent")
    product_code: Optional[dict] = Field(None, alias="productCode", description="Product code")
    status: Optional[str] = Field(None, description="available | unavailable")
    request: Optional[List[dict]] = Field(None, description="Procedure request")
    quantity: Optional[int] = Field(None, description="Quantity")
    parent: Optional[List[dict]] = Field(None, description="Parent product")
    collection: Optional[dict] = Field(None, description="Collection details")
    processing: Optional[List[dict]] = Field(None, description="Processing procedures")
    manipulation: Optional[dict] = Field(None, description="Manipulation process")
    storage: Optional[List[dict]] = Field(None, description="Storage procedures")

class SearchBiologicallyDerivedProductInput(BaseModel):
    """Search for BiologicallyDerivedProduct resources."""
    product_category: Optional[str] = Field(None, alias="product-category", description="Product category")
    product_code: Optional[str] = Field(None, alias="product-code", description="Product code")
    status: Optional[str] = Field(None, description="Status")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# =============================================================================
# DEVICE REQUEST RESOURCES
# =============================================================================

class CreateDeviceRequestInput(BaseModel):
    """Create a new DeviceRequest (device order/requisition)."""
    status: str = Field(..., description="draft | active | on-hold | revoked | completed | entered-in-error | unknown")
    intent: str = Field(..., description="proposal | plan | directive | order | original-order | reflex-order | filler-order | instance-order | option")
    code_reference: Optional[dict] = Field(None, alias="codeReference", description="Device requested")
    code_codeable_concept: Optional[dict] = Field(None, alias="codeCodeableConcept", description="Device requested code")
    subject: dict = Field(..., description="Patient/group for whom device is requested")
    encounter: Optional[dict] = Field(None, description="Encounter for request")
    occurrence_datetime: Optional[str] = Field(None, alias="occurrenceDateTime", description="When service should occur")
    occurrence_period: Optional[dict] = Field(None, alias="occurrencePeriod", description="Occurrence period")
    occurrence_timing: Optional[dict] = Field(None, alias="occurrenceTiming", description="Occurrence timing")
    authored_on: Optional[str] = Field(None, alias="authoredOn", description="When request was created")
    requester: Optional[dict] = Field(None, description="Who/what requested")
    performer_type: Optional[dict] = Field(None, alias="performerType", description="Requested performer type")
    performer: Optional[dict] = Field(None, description="Requested performer")
    reason_code: Optional[List[dict]] = Field(None, alias="reasonCode", description="Reason code")
    reason_reference: Optional[List[dict]] = Field(None, alias="reasonReference", description="Reason reference")
    insurance: Optional[List[dict]] = Field(None, description="Insurance plans")
    supporting_info: Optional[List[dict]] = Field(None, alias="supportingInfo", description="Supporting information")
    note: Optional[List[dict]] = Field(None, description="Notes")
    relevant_history: Optional[List[dict]] = Field(None, alias="relevantHistory", description="Request provenance")
    parameter: Optional[List[dict]] = Field(None, description="Device details")
    priority: Optional[str] = Field(None, description="routine | urgent | asap | stat")
    based_on: Optional[List[dict]] = Field(None, alias="basedOn", description="Plan/proposal fulfilled")
    prior_request: Optional[List[dict]] = Field(None, alias="priorRequest", description="Prior request")
    group_identifier: Optional[dict] = Field(None, alias="groupIdentifier", description="Group identifier")

class SearchDeviceRequestInput(BaseModel):
    """Search for DeviceRequest resources."""
    patient: Optional[str] = Field(None, description="Patient")
    subject: Optional[str] = Field(None, description="Subject")
    encounter: Optional[str] = Field(None, description="Encounter")
    requester: Optional[str] = Field(None, description="Requester")
    performer: Optional[str] = Field(None, description="Performer")
    status: Optional[str] = Field(None, description="Status")
    intent: Optional[str] = Field(None, description="Intent")
    code: Optional[str] = Field(None, description="Device code")
    authored_on: Optional[str] = Field(None, alias="authored-on", description="Authored date")
    count: Optional[int] = Field(None, alias="_count", description="Number of results")

# Export all schemas
__all__ = [
    # RequestGroup
    "CreateRequestGroupInput",
    "SearchRequestGroupInput",
    # NutritionOrder
    "CreateNutritionOrderInput",
    "SearchNutritionOrderInput",
    # VisionPrescription
    "CreateVisionPrescriptionInput",
    "SearchVisionPrescriptionInput",
    # SupplyRequest
    "CreateSupplyRequestInput",
    "SearchSupplyRequestInput",
    # SupplyDelivery
    "CreateSupplyDeliveryInput",
    "SearchSupplyDeliveryInput",
    # BiologicallyDerivedProduct
    "CreateBiologicallyDerivedProductInput",
    "SearchBiologicallyDerivedProductInput",
    # DeviceRequest
    "CreateDeviceRequestInput",
    "SearchDeviceRequestInput",
]
