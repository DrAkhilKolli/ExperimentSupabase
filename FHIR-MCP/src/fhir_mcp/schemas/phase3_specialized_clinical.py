"""
Phase 3: Specialized Clinical FHIR R4B Resource Schemas
This module contains input schemas for specialized clinical resources.

Resources covered (20 total):
- AdverseEvent, ClinicalUseDefinition, DeviceMetric, GuidanceResponse
- MeasureReport, NutritionProduct, RegulatedAuthorization
- AdministrableProductDefinition, Ingredient, ManufacturedItemDefinition
- MedicinalProductDefinition, PackagedProductDefinition, SubstanceDefinition
- DeviceDefinition (extended), MolecularSequence, ImagingStudy (extended)
- Linkage, EventDefinition, Evidence, EvidenceVariable
"""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field


# ============================================================================
# AdverseEvent Resource
# ============================================================================

class CreateAdverseEventInput(BaseModel):
    """Input for creating an AdverseEvent resource"""
    resourceType: Literal["AdverseEvent"] = "AdverseEvent"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifier for the event")
    status: str = Field(..., description="in-progress | completed | entered-in-error | unknown")
    actuality: str = Field(..., description="actual | potential")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="wrong-patient | procedure-mishap | medication-mishap | device | unsafe-physical-environment | hospital-aquired-infection | wrong-body-site")
    code: Optional[Dict[str, Any]] = Field(None, description="Event or incident that occurred or was averted")
    subject: Dict[str, Any] = Field(..., description="Subject impacted by event")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Encounter created as part of")
    occurrenceDateTime: Optional[str] = Field(None, description="When the event occurred")
    occurrencePeriod: Optional[Dict[str, Any]] = Field(None, description="When the event occurred")
    occurrenceTiming: Optional[Dict[str, Any]] = Field(None, description="When the event occurred")
    detected: Optional[str] = Field(None, description="When the event was detected")
    recordedDate: Optional[str] = Field(None, description="When the event was recorded")
    resultingCondition: Optional[List[Dict[str, Any]]] = Field(None, description="Effect on the subject due to this event")
    location: Optional[Dict[str, Any]] = Field(None, description="Location where adverse event occurred")
    seriousness: Optional[Dict[str, Any]] = Field(None, description="Seriousness of the event")
    outcome: Optional[Dict[str, Any]] = Field(None, description="resolved | recovering | ongoing | resolvedWithSequelae | fatal | unknown")
    recorder: Optional[Dict[str, Any]] = Field(None, description="Who recorded the adverse event")
    contributor: Optional[List[Dict[str, Any]]] = Field(None, description="Who was involved in the adverse event")
    suspectEntity: Optional[List[Dict[str, Any]]] = Field(None, description="The suspected agent causing the adverse event")


class SearchAdverseEventInput(BaseModel):
    """Input for searching AdverseEvent resources"""
    identifier: Optional[str] = Field(None, description="Business identifier for the event")
    status: Optional[str] = Field(None, description="The status of the adverse event")
    actuality: Optional[str] = Field(None, description="actual | potential")
    category: Optional[str] = Field(None, description="The category of the adverse event")
    subject: Optional[str] = Field(None, description="Subject impacted by event")
    date: Optional[str] = Field(None, description="When the event occurred")
    location: Optional[str] = Field(None, description="Location where adverse event occurred")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# ClinicalUseDefinition Resource
# ============================================================================

class CreateClinicalUseDefinitionInput(BaseModel):
    """Input for creating a ClinicalUseDefinition resource"""
    resourceType: Literal["ClinicalUseDefinition"] = "ClinicalUseDefinition"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifier for this issue")
    type: str = Field(..., description="indication | contraindication | interaction | undesirable-effect | warning")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="A categorisation of the issue")
    subject: Optional[List[Dict[str, Any]]] = Field(None, description="The medication or procedure for which this is an indication")
    status: Optional[Dict[str, Any]] = Field(None, description="Whether this is a current issue or one that has been retired")
    contraindication: Optional[Dict[str, Any]] = Field(None, description="Specifics for when this is a contraindication")
    indication: Optional[Dict[str, Any]] = Field(None, description="Specifics for when this is an indication")
    interaction: Optional[Dict[str, Any]] = Field(None, description="Specifics for when this is an interaction")
    population: Optional[List[Dict[str, Any]]] = Field(None, description="The population group to which this applies")
    undesirableEffect: Optional[Dict[str, Any]] = Field(None, description="A possible negative outcome from the use of this treatment")
    warning: Optional[Dict[str, Any]] = Field(None, description="Critical environmental, health or physical risks")


class SearchClinicalUseDefinitionInput(BaseModel):
    """Input for searching ClinicalUseDefinition resources"""
    identifier: Optional[str] = Field(None, description="Business identifier for this issue")
    type: Optional[str] = Field(None, description="indication | contraindication | interaction | undesirable-effect | warning")
    subject: Optional[str] = Field(None, description="The medication or procedure for which this is a clinical usage issue")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# DeviceMetric Resource
# ============================================================================

class CreateDeviceMetricInput(BaseModel):
    """Input for creating a DeviceMetric resource"""
    resourceType: Literal["DeviceMetric"] = "DeviceMetric"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Instance identifier")
    type: Dict[str, Any] = Field(..., description="Identity of metric, for example Heart Rate or PEEP Setting")
    unit: Optional[Dict[str, Any]] = Field(None, description="Unit of Measure for the Metric")
    source: Optional[Dict[str, Any]] = Field(None, description="Describes the link to the source Device")
    parent: Optional[Dict[str, Any]] = Field(None, description="Describes the link to the parent Device")
    operationalStatus: Optional[str] = Field(None, description="on | off | standby | entered-in-error")
    color: Optional[str] = Field(None, description="black | red | green | yellow | blue | magenta | cyan | white")
    category: str = Field(..., description="measurement | setting | calculation | unspecified")
    measurementPeriod: Optional[Dict[str, Any]] = Field(None, description="Describes the measurement repetition time")
    calibration: Optional[List[Dict[str, Any]]] = Field(None, description="Describes the calibrations that have been performed")


class SearchDeviceMetricInput(BaseModel):
    """Input for searching DeviceMetric resources"""
    identifier: Optional[str] = Field(None, description="The identifier of the metric")
    type: Optional[str] = Field(None, description="The component type")
    source: Optional[str] = Field(None, description="The device resource")
    parent: Optional[str] = Field(None, description="The parent DeviceMetric resource")
    category: Optional[str] = Field(None, description="The category of the metric")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# GuidanceResponse Resource
# ============================================================================

class CreateGuidanceResponseInput(BaseModel):
    """Input for creating a GuidanceResponse resource"""
    resourceType: Literal["GuidanceResponse"] = "GuidanceResponse"
    requestIdentifier: Optional[Dict[str, Any]] = Field(None, description="The identifier of the request associated with this response")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifier")
    moduleUri: Optional[str] = Field(None, description="What guidance was requested")
    moduleCanonical: Optional[str] = Field(None, description="What guidance was requested")
    moduleCodeableConcept: Optional[Dict[str, Any]] = Field(None, description="What guidance was requested")
    status: str = Field(..., description="success | data-requested | data-required | in-progress | failure | entered-in-error")
    subject: Optional[Dict[str, Any]] = Field(None, description="Patient the request was performed for")
    encounter: Optional[Dict[str, Any]] = Field(None, description="Encounter during which the response was returned")
    occurrenceDateTime: Optional[str] = Field(None, description="When the guidance response was processed")
    performer: Optional[Dict[str, Any]] = Field(None, description="Device returning the guidance")
    reasonCode: Optional[List[Dict[str, Any]]] = Field(None, description="Why guidance is needed")
    reasonReference: Optional[List[Dict[str, Any]]] = Field(None, description="Why guidance is needed")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Additional notes about the response")
    evaluationMessage: Optional[List[Dict[str, Any]]] = Field(None, description="Messages resulting from the evaluation of the artifact")
    outputParameters: Optional[Dict[str, Any]] = Field(None, description="The output parameters of the evaluation")
    result: Optional[Dict[str, Any]] = Field(None, description="Proposed actions, if any")
    dataRequirement: Optional[List[Dict[str, Any]]] = Field(None, description="Additional required data")


class SearchGuidanceResponseInput(BaseModel):
    """Input for searching GuidanceResponse resources"""
    identifier: Optional[str] = Field(None, description="The identifier of the guidance response")
    request: Optional[str] = Field(None, description="The identifier of the request associated with the response")
    subject: Optional[str] = Field(None, description="The subject that the guidance response is about")
    patient: Optional[str] = Field(None, description="The identity of a patient to search for guidance response")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# MeasureReport Resource
# ============================================================================

class CreateMeasureReportInput(BaseModel):
    """Input for creating a MeasureReport resource"""
    resourceType: Literal["MeasureReport"] = "MeasureReport"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifier for the MeasureReport")
    status: str = Field(..., description="complete | pending | error")
    type: str = Field(..., description="individual | subject-list | summary | data-collection")
    measure: str = Field(..., description="What measure was calculated")
    subject: Optional[Dict[str, Any]] = Field(None, description="What individual(s) the report is for")
    date: Optional[str] = Field(None, description="When the report was generated")
    reporter: Optional[Dict[str, Any]] = Field(None, description="Who is reporting the data")
    period: Dict[str, Any] = Field(..., description="What period the report covers")
    improvementNotation: Optional[Dict[str, Any]] = Field(None, description="increase | decrease")
    group: Optional[List[Dict[str, Any]]] = Field(None, description="Measure results for each group")
    evaluatedResource: Optional[List[Dict[str, Any]]] = Field(None, description="What data was used to calculate the measure score")


class SearchMeasureReportInput(BaseModel):
    """Input for searching MeasureReport resources"""
    identifier: Optional[str] = Field(None, description="External identifier of the measure report")
    status: Optional[str] = Field(None, description="The status of the measure report")
    subject: Optional[str] = Field(None, description="The identity of the subject")
    patient: Optional[str] = Field(None, description="The identity of a patient to search for")
    measure: Optional[str] = Field(None, description="The measure that was calculated")
    date: Optional[str] = Field(None, description="The date of the measure report")
    period: Optional[str] = Field(None, description="Period the report is for")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# NutritionProduct Resource
# ============================================================================

class CreateNutritionProductInput(BaseModel):
    """Input for creating a NutritionProduct resource"""
    resourceType: Literal["NutritionProduct"] = "NutritionProduct"
    status: str = Field(..., description="active | inactive | entered-in-error")
    category: Optional[List[Dict[str, Any]]] = Field(None, description="A category or class of the nutrition product")
    code: Optional[Dict[str, Any]] = Field(None, description="A code designating a specific type of nutritional product")
    manufacturer: Optional[List[Dict[str, Any]]] = Field(None, description="Manufacturer, representative or officially responsible for the product")
    nutrient: Optional[List[Dict[str, Any]]] = Field(None, description="The product's nutritional information")
    ingredient: Optional[List[Dict[str, Any]]] = Field(None, description="Ingredients contained in this product")
    knownAllergen: Optional[List[Dict[str, Any]]] = Field(None, description="Known or suspected allergens that are a part of this product")
    productCharacteristic: Optional[List[Dict[str, Any]]] = Field(None, description="Specifies descriptive properties of the nutrition product")
    instance: Optional[List[Dict[str, Any]]] = Field(None, description="One or several physical instances or occurrences of the nutrition product")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Comments made about the product")


class SearchNutritionProductInput(BaseModel):
    """Input for searching NutritionProduct resources"""
    status: Optional[str] = Field(None, description="The status of the nutrition product")
    code: Optional[str] = Field(None, description="A code designating a specific type of nutritional product")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# RegulatedAuthorization Resource
# ============================================================================

class CreateRegulatedAuthorizationInput(BaseModel):
    """Input for creating a RegulatedAuthorization resource"""
    resourceType: Literal["RegulatedAuthorization"] = "RegulatedAuthorization"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifier for the authorization")
    subject: Optional[List[Dict[str, Any]]] = Field(None, description="The product type, treatment, facility or activity to which this authorization applies")
    type: Optional[Dict[str, Any]] = Field(None, description="Overall type of this authorization")
    description: Optional[str] = Field(None, description="General textual supporting information")
    region: Optional[List[Dict[str, Any]]] = Field(None, description="The territory in which the authorization has been granted")
    status: Optional[Dict[str, Any]] = Field(None, description="The status that is authorised")
    statusDate: Optional[str] = Field(None, description="The date at which the current status was assigned")
    validityPeriod: Optional[Dict[str, Any]] = Field(None, description="The time period in which the regulatory approval etc. is in effect")
    indication: Optional[Dict[str, Any]] = Field(None, description="Condition for which the use of the regulated product applies")
    intendedUse: Optional[Dict[str, Any]] = Field(None, description="The intended use of the product")
    basis: Optional[List[Dict[str, Any]]] = Field(None, description="The legal or regulatory framework against which this authorization is granted")
    holder: Optional[Dict[str, Any]] = Field(None, description="The organization that holds the granted authorization")
    regulator: Optional[Dict[str, Any]] = Field(None, description="The regulatory authority or authorizing body granting the authorization")
    case: Optional[Dict[str, Any]] = Field(None, description="The case or regulatory procedure for granting or amending a regulated authorization")


class SearchRegulatedAuthorizationInput(BaseModel):
    """Input for searching RegulatedAuthorization resources"""
    identifier: Optional[str] = Field(None, description="Business identifier for the authorization")
    subject: Optional[str] = Field(None, description="The subject of the authorization")
    region: Optional[str] = Field(None, description="The territory in which the authorization has been granted")
    status: Optional[str] = Field(None, description="The status that is authorised")
    holder: Optional[str] = Field(None, description="The organization that holds the authorization")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# AdministrableProductDefinition Resource
# ============================================================================

class CreateAdministrableProductDefinitionInput(BaseModel):
    """Input for creating an AdministrableProductDefinition resource"""
    resourceType: Literal["AdministrableProductDefinition"] = "AdministrableProductDefinition"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="An identifier for the administrable product")
    status: str = Field(..., description="draft | active | retired | unknown")
    formOf: Optional[List[Dict[str, Any]]] = Field(None, description="References a product from which this is derived")
    administrableDoseForm: Optional[Dict[str, Any]] = Field(None, description="The dose form of the final product after necessary reconstitution")
    unitOfPresentation: Optional[Dict[str, Any]] = Field(None, description="The presentation type in which this item is given")
    producedFrom: Optional[List[Dict[str, Any]]] = Field(None, description="Indicates the specific manufactured items that are part of")
    ingredient: Optional[List[Dict[str, Any]]] = Field(None, description="The ingredients of this administrable product")
    device: Optional[Dict[str, Any]] = Field(None, description="A device that is integral to the medicinal product")
    property: Optional[List[Dict[str, Any]]] = Field(None, description="Characteristics e.g. a products onset of action")
    routeOfAdministration: List[Dict[str, Any]] = Field(..., description="The path by which the product is taken into or makes contact with the body")


class SearchAdministrableProductDefinitionInput(BaseModel):
    """Input for searching AdministrableProductDefinition resources"""
    identifier: Optional[str] = Field(None, description="An identifier for the administrable product")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    dose_form: Optional[str] = Field(None, alias="dose-form", description="The administrable dose form")
    route: Optional[str] = Field(None, description="Coded expression for the route")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# Ingredient Resource
# ============================================================================

class CreateIngredientInput(BaseModel):
    """Input for creating an Ingredient resource"""
    resourceType: Literal["Ingredient"] = "Ingredient"
    identifier: Optional[Dict[str, Any]] = Field(None, description="An identifier or code by which the ingredient can be referenced")
    status: str = Field(..., description="draft | active | retired | unknown")
    for_: Optional[List[Dict[str, Any]]] = Field(None, alias="for", description="The product which this ingredient is a constituent part of")
    role: Dict[str, Any] = Field(..., description="A classification of the ingredient identifying its purpose")
    function: Optional[List[Dict[str, Any]]] = Field(None, description="A classification of the ingredient according to where it came from")
    allergenicIndicator: Optional[bool] = Field(None, description="If the ingredient is a known or suspected allergen")
    manufacturer: Optional[List[Dict[str, Any]]] = Field(None, description="The organization that manufactures this ingredient")
    substance: Dict[str, Any] = Field(..., description="The substance that comprises this ingredient")


class SearchIngredientInput(BaseModel):
    """Input for searching Ingredient resources"""
    identifier: Optional[str] = Field(None, description="An identifier or code by which the ingredient can be referenced")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    for_: Optional[str] = Field(None, alias="for", description="The product which this ingredient is a constituent part of")
    role: Optional[str] = Field(None, description="A classification of the ingredient")
    substance: Optional[str] = Field(None, description="Reference to a resource containing details of the ingredient")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# ManufacturedItemDefinition Resource
# ============================================================================

class CreateManufacturedItemDefinitionInput(BaseModel):
    """Input for creating a ManufacturedItemDefinition resource"""
    resourceType: Literal["ManufacturedItemDefinition"] = "ManufacturedItemDefinition"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Unique identifier")
    status: str = Field(..., description="draft | active | retired | unknown")
    manufacturedDoseForm: Dict[str, Any] = Field(..., description="Dose form as manufactured")
    unitOfPresentation: Optional[Dict[str, Any]] = Field(None, description="The real world units in which the quantity of the item is described")
    manufacturer: Optional[List[Dict[str, Any]]] = Field(None, description="Manufacturer of the item")
    ingredient: Optional[List[Dict[str, Any]]] = Field(None, description="The ingredients that compose this manufactured item")
    property: Optional[List[Dict[str, Any]]] = Field(None, description="General characteristics of this item")


class SearchManufacturedItemDefinitionInput(BaseModel):
    """Input for searching ManufacturedItemDefinition resources"""
    identifier: Optional[str] = Field(None, description="Unique identifier")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    dose_form: Optional[str] = Field(None, alias="dose-form", description="Dose form as manufactured")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# MedicinalProductDefinition Resource
# ============================================================================

class CreateMedicinalProductDefinitionInput(BaseModel):
    """Input for creating a MedicinalProductDefinition resource"""
    resourceType: Literal["MedicinalProductDefinition"] = "MedicinalProductDefinition"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifier for this product")
    type: Optional[Dict[str, Any]] = Field(None, description="Regulatory type")
    domain: Optional[Dict[str, Any]] = Field(None, description="If this medicine applies to human or veterinary uses")
    version: Optional[str] = Field(None, description="A business level version identifier of the product")
    status: Optional[Dict[str, Any]] = Field(None, description="The status within the lifecycle of this product record")
    statusDate: Optional[str] = Field(None, description="The date at which the given status became applicable")
    description: Optional[str] = Field(None, description="General description of this product")
    combinedPharmaceuticalDoseForm: Optional[Dict[str, Any]] = Field(None, description="The dose form for a single part product")
    route: Optional[List[Dict[str, Any]]] = Field(None, description="The path by which the product is taken into the body")
    indication: Optional[str] = Field(None, description="Description of indication(s) for this product")
    legalStatusOfSupply: Optional[Dict[str, Any]] = Field(None, description="The legal status of supply")
    additionalMonitoringIndicator: Optional[Dict[str, Any]] = Field(None, description="Whether the product is subject to additional monitoring")
    specialMeasures: Optional[List[Dict[str, Any]]] = Field(None, description="Whether the product is subject to special measures for regulatory reasons")
    pediatricUseIndicator: Optional[Dict[str, Any]] = Field(None, description="If authorised for use in children")
    classification: Optional[List[Dict[str, Any]]] = Field(None, description="Allows the product to be classified by various systems")
    characteristic: Optional[List[Dict[str, Any]]] = Field(None, description="Key product features")
    marketingStatus: Optional[List[Dict[str, Any]]] = Field(None, description="Marketing status of the medicinal product")
    ingredient: Optional[List[Dict[str, Any]]] = Field(None, description="The ingredients of this medicinal product")
    name: List[Dict[str, Any]] = Field(..., description="The product's name, including full name and possibly coded parts")
    crossReference: Optional[List[Dict[str, Any]]] = Field(None, description="Reference to another product")
    operation: Optional[List[Dict[str, Any]]] = Field(None, description="A manufacturing or administrative process")
    package: Optional[List[Dict[str, Any]]] = Field(None, description="Package representation for the product")


class SearchMedicinalProductDefinitionInput(BaseModel):
    """Input for searching MedicinalProductDefinition resources"""
    identifier: Optional[str] = Field(None, description="Business identifier for this product")
    name: Optional[str] = Field(None, description="The full product name")
    status: Optional[str] = Field(None, description="The status within the lifecycle")
    domain: Optional[str] = Field(None, description="If this medicine applies to human or veterinary uses")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# PackagedProductDefinition Resource
# ============================================================================

class CreatePackagedProductDefinitionInput(BaseModel):
    """Input for creating a PackagedProductDefinition resource"""
    resourceType: Literal["PackagedProductDefinition"] = "PackagedProductDefinition"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="A unique identifier for this package")
    name: Optional[str] = Field(None, description="A name for this package")
    type: Optional[Dict[str, Any]] = Field(None, description="A high level category e.g. medicinal product, raw material")
    packageFor: Optional[List[Dict[str, Any]]] = Field(None, description="The product that this is a pack for")
    status: Optional[Dict[str, Any]] = Field(None, description="The status within the lifecycle of this item")
    statusDate: Optional[str] = Field(None, description="The date at which the given status became applicable")
    containedItemQuantity: Optional[List[Dict[str, Any]]] = Field(None, description="A total of the complete count of contained items")
    description: Optional[str] = Field(None, description="Textual description")
    legalStatusOfSupply: Optional[List[Dict[str, Any]]] = Field(None, description="The legal status of supply")
    marketingStatus: Optional[List[Dict[str, Any]]] = Field(None, description="Marketing information")
    characteristic: Optional[List[Dict[str, Any]]] = Field(None, description="Allows packages within packages")
    copackagedIndicator: Optional[bool] = Field(None, description="Identifies if the package contains different items")
    manufacturer: Optional[List[Dict[str, Any]]] = Field(None, description="Manufacturer of this package type")
    package: Optional[Dict[str, Any]] = Field(None, description="A packaging item")


class SearchPackagedProductDefinitionInput(BaseModel):
    """Input for searching PackagedProductDefinition resources"""
    identifier: Optional[str] = Field(None, description="A unique identifier for this package")
    name: Optional[str] = Field(None, description="A name for this package")
    status: Optional[str] = Field(None, description="The status within the lifecycle of this item")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# SubstanceDefinition Resource
# ============================================================================

class CreateSubstanceDefinitionInput(BaseModel):
    """Input for creating a SubstanceDefinition resource"""
    resourceType: Literal["SubstanceDefinition"] = "SubstanceDefinition"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Identifier by which this substance is known")
    version: Optional[str] = Field(None, description="A business level version identifier of the substance")
    status: Optional[Dict[str, Any]] = Field(None, description="Status of substance within the catalogue")
    classification: Optional[List[Dict[str, Any]]] = Field(None, description="A categorization of the substance")
    domain: Optional[Dict[str, Any]] = Field(None, description="If the substance applies to human or veterinary use")
    grade: Optional[List[Dict[str, Any]]] = Field(None, description="The quality standard, established benchmark")
    description: Optional[str] = Field(None, description="Textual description of the substance")
    informationSource: Optional[List[Dict[str, Any]]] = Field(None, description="Supporting literature")
    note: Optional[List[Dict[str, Any]]] = Field(None, description="Textual comment about the substance")
    manufacturer: Optional[List[Dict[str, Any]]] = Field(None, description="The entity that creates, makes, produces or fabricates the substance")
    supplier: Optional[List[Dict[str, Any]]] = Field(None, description="An entity that is the source for the substance")
    moiety: Optional[List[Dict[str, Any]]] = Field(None, description="Moiety, for structural modifications")
    property: Optional[List[Dict[str, Any]]] = Field(None, description="General specifications for this substance")
    molecularWeight: Optional[List[Dict[str, Any]]] = Field(None, description="The molecular weight or weight range")
    structure: Optional[Dict[str, Any]] = Field(None, description="Structural information")
    code: Optional[List[Dict[str, Any]]] = Field(None, description="Codes associated with the substance")
    name: Optional[List[Dict[str, Any]]] = Field(None, description="Names applicable to this substance")
    relationship: Optional[List[Dict[str, Any]]] = Field(None, description="A link between this substance and another")
    sourceMaterial: Optional[Dict[str, Any]] = Field(None, description="Material or taxonomic/anatomical source")


class SearchSubstanceDefinitionInput(BaseModel):
    """Input for searching SubstanceDefinition resources"""
    identifier: Optional[str] = Field(None, description="Identifier by which this substance is known")
    code: Optional[str] = Field(None, description="Codes associated with the substance")
    name: Optional[str] = Field(None, description="Name of the substance")
    classification: Optional[str] = Field(None, description="A categorization of the substance")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# Linkage Resource
# ============================================================================

class CreateLinkageInput(BaseModel):
    """Input for creating a Linkage resource"""
    resourceType: Literal["Linkage"] = "Linkage"
    active: Optional[bool] = Field(None, description="Whether this linkage assertion is active or not")
    author: Optional[Dict[str, Any]] = Field(None, description="Who is responsible for linkages")
    item: List[Dict[str, Any]] = Field(..., description="Item to be linked")


class SearchLinkageInput(BaseModel):
    """Input for searching Linkage resources"""
    author: Optional[str] = Field(None, description="Author of the Linkage")
    item: Optional[str] = Field(None, description="Matches on any item in the Linkage")
    source: Optional[str] = Field(None, description="Matches on any item in the Linkage with a type of 'source'")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# EventDefinition Resource
# ============================================================================

class CreateEventDefinitionInput(BaseModel):
    """Input for creating an EventDefinition resource"""
    resourceType: Literal["EventDefinition"] = "EventDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier for this event definition")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifier for the event definition")
    version: Optional[str] = Field(None, description="Business version of the event definition")
    name: Optional[str] = Field(None, description="Name for this event definition")
    title: Optional[str] = Field(None, description="Name for this event definition (human friendly)")
    subtitle: Optional[str] = Field(None, description="Subordinate title of the event definition")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes, not real usage")
    subjectCodeableConcept: Optional[Dict[str, Any]] = Field(None, description="Type of individual the event definition is focused on")
    subjectReference: Optional[Dict[str, Any]] = Field(None, description="Type of individual the event definition is focused on")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    contact: Optional[List[Dict[str, Any]]] = Field(None, description="Contact details for the publisher")
    description: Optional[str] = Field(None, description="Natural language description of the event definition")
    useContext: Optional[List[Dict[str, Any]]] = Field(None, description="The context that the content is intended to support")
    jurisdiction: Optional[List[Dict[str, Any]]] = Field(None, description="Intended jurisdiction for event definition")
    purpose: Optional[str] = Field(None, description="Why this event definition is defined")
    usage: Optional[str] = Field(None, description="Describes the clinical usage of the event definition")
    copyright: Optional[str] = Field(None, description="Use and/or publishing restrictions")
    approvalDate: Optional[str] = Field(None, description="When the event definition was approved by publisher")
    lastReviewDate: Optional[str] = Field(None, description="When the event definition was last reviewed")
    effectivePeriod: Optional[Dict[str, Any]] = Field(None, description="When the event definition is expected to be used")
    topic: Optional[List[Dict[str, Any]]] = Field(None, description="E.g. Education, Treatment, Assessment, etc")
    author: Optional[List[Dict[str, Any]]] = Field(None, description="Who authored the content")
    editor: Optional[List[Dict[str, Any]]] = Field(None, description="Who edited the content")
    reviewer: Optional[List[Dict[str, Any]]] = Field(None, description="Who reviewed the content")
    endorser: Optional[List[Dict[str, Any]]] = Field(None, description="Who endorsed the content")
    relatedArtifact: Optional[List[Dict[str, Any]]] = Field(None, description="Additional documentation, citations, etc")
    trigger: List[Dict[str, Any]] = Field(..., description="\"when\" the event occurs")


class SearchEventDefinitionInput(BaseModel):
    """Input for searching EventDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the event definition")
    identifier: Optional[str] = Field(None, description="External identifier for the event definition")
    version: Optional[str] = Field(None, description="Business version of the event definition")
    name: Optional[str] = Field(None, description="Computationally friendly name of the event definition")
    title: Optional[str] = Field(None, description="The human-friendly name of the event definition")
    status: Optional[str] = Field(None, description="The current status of the event definition")
    publisher: Optional[str] = Field(None, description="Name of the publisher of the event definition")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# Evidence Resource
# ============================================================================

class CreateEvidenceInput(BaseModel):
    """Input for creating an Evidence resource"""
    resourceType: Literal["Evidence"] = "Evidence"
    url: Optional[str] = Field(None, description="Canonical identifier for this evidence")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifier for the summary")
    version: Optional[str] = Field(None, description="Business version of this summary")
    title: Optional[str] = Field(None, description="Name for this summary (human friendly)")
    status: str = Field(..., description="draft | active | retired | unknown")
    date: Optional[str] = Field(None, description="Date last changed")
    description: Optional[str] = Field(None, description="Description of the particular summary")
    variableDefinition: List[Dict[str, Any]] = Field(..., description="Evidence variable such as population, exposure, or outcome")
    synthesisType: Optional[Dict[str, Any]] = Field(None, description="The method to combine studies")
    studyType: Optional[Dict[str, Any]] = Field(None, description="The type of study that produced this evidence")
    statistic: Optional[List[Dict[str, Any]]] = Field(None, description="Values and parameters for a single statistic")
    certainty: Optional[List[Dict[str, Any]]] = Field(None, description="Certainty or quality of the evidence")


class SearchEvidenceInput(BaseModel):
    """Input for searching Evidence resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the evidence")
    identifier: Optional[str] = Field(None, description="External identifier for the evidence")
    version: Optional[str] = Field(None, description="Business version of the evidence")
    title: Optional[str] = Field(None, description="The human-friendly name of the evidence")
    status: Optional[str] = Field(None, description="The current status of the evidence")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# ============================================================================
# EvidenceVariable Resource
# ============================================================================

class CreateEvidenceVariableInput(BaseModel):
    """Input for creating an EvidenceVariable resource"""
    resourceType: Literal["EvidenceVariable"] = "EvidenceVariable"
    url: Optional[str] = Field(None, description="Canonical identifier for this evidence variable")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifier for the evidence variable")
    version: Optional[str] = Field(None, description="Business version of the evidence variable")
    name: Optional[str] = Field(None, description="Name for this evidence variable")
    title: Optional[str] = Field(None, description="Name for this evidence variable (human friendly)")
    status: str = Field(..., description="draft | active | retired | unknown")
    date: Optional[str] = Field(None, description="Date last changed")
    description: Optional[str] = Field(None, description="Natural language description of the evidence variable")
    actual: Optional[bool] = Field(None, description="Actual or conceptual")
    characteristic: List[Dict[str, Any]] = Field(..., description="What defines the members of the evidence element")
    handling: Optional[str] = Field(None, description="continuous | dichotomous | ordinal | polychotomous")


class SearchEvidenceVariableInput(BaseModel):
    """Input for searching EvidenceVariable resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the evidence variable")
    identifier: Optional[str] = Field(None, description="External identifier for the evidence variable")
    version: Optional[str] = Field(None, description="Business version of the evidence variable")
    name: Optional[str] = Field(None, description="Computationally friendly name of the evidence variable")
    title: Optional[str] = Field(None, description="The human-friendly name of the evidence variable")
    status: Optional[str] = Field(None, description="The current status of the evidence variable")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")
