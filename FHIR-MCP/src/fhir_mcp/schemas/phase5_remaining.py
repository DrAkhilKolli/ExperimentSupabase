"""
Phase 5: Remaining Resources (23 resources)
FHIR R4B Resources to complete 100% coverage

This module implements the final set of FHIR R4B resources to achieve complete
standard compliance, including workflow, research, and specialized resources.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal


# Workflow Resources (4)

# 1. MessageHeader - Message header
class CreateMessageHeaderInput(BaseModel):
    """Input for creating a MessageHeader resource"""
    resourceType: Literal["MessageHeader"] = "MessageHeader"
    eventCoding: Optional[Dict[str, Any]] = Field(None, description="Event code")
    eventUri: Optional[str] = Field(None, description="Event URI")
    destination: Optional[List[Dict[str, Any]]] = Field(None, description="Message destination")
    sender: Optional[Dict[str, Any]] = Field(None, description="Real world sender of the message")
    enterer: Optional[Dict[str, Any]] = Field(None, description="Person who entered the message")
    author: Optional[Dict[str, Any]] = Field(None, description="Author of the message")
    source: Dict[str, Any] = Field(..., description="Message source application")
    responsible: Optional[Dict[str, Any]] = Field(None, description="Final responsibility for event")
    reason: Optional[Dict[str, Any]] = Field(None, description="Cause of event")
    response: Optional[Dict[str, Any]] = Field(None, description="Response to message")
    focus: Optional[List[Dict[str, Any]]] = Field(None, description="Actual message resources")
    definition: Optional[str] = Field(None, description="Canonical URL for MessageDefinition")

class SearchMessageHeaderInput(BaseModel):
    """Input for searching MessageHeader resources"""
    event: Optional[str] = Field(None, description="Event code or URI")
    source: Optional[str] = Field(None, description="Name of system")
    destination: Optional[str] = Field(None, description="Name of destination")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 2. Subscription - Server push subscription
class CreateSubscriptionInput(BaseModel):
    """Input for creating a Subscription resource"""
    resourceType: Literal["Subscription"] = "Subscription"
    status: str = Field(..., description="requested | active | error | off")
    contact: Optional[List[Dict[str, Any]]] = Field(None, description="Contact details")
    end: Optional[str] = Field(None, description="When to automatically delete")
    reason: str = Field(..., description="Description of why this subscription was created")
    criteria: str = Field(..., description="Rule for server push")
    error: Optional[str] = Field(None, description="Latest error note")
    channel: Dict[str, Any] = Field(..., description="Channel details")

class SearchSubscriptionInput(BaseModel):
    """Input for searching Subscription resources"""
    status: Optional[str] = Field(None, description="requested | active | error | off")
    criteria: Optional[str] = Field(None, description="Rule for server push")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 3. SubscriptionStatus - Subscription status notification
class CreateSubscriptionStatusInput(BaseModel):
    """Input for creating a SubscriptionStatus resource"""
    resourceType: Literal["SubscriptionStatus"] = "SubscriptionStatus"
    status: Optional[str] = Field(None, description="requested | active | error | off")
    type: str = Field(..., description="handshake | heartbeat | event-notification | query-status")
    eventsSinceSubscriptionStart: Optional[int] = Field(None, description="Events since subscription start")
    eventsInNotification: Optional[int] = Field(None, description="Events in this notification")
    subscription: Dict[str, Any] = Field(..., description="Reference to subscription")
    topic: Optional[str] = Field(None, description="Canonical URL for SubscriptionTopic")
    error: Optional[List[Dict[str, Any]]] = Field(None, description="List of errors")
    notificationEvent: Optional[List[Dict[str, Any]]] = Field(None, description="Notification events")

class SearchSubscriptionStatusInput(BaseModel):
    """Input for searching SubscriptionStatus resources"""
    status: Optional[str] = Field(None, description="requested | active | error | off")
    type: Optional[str] = Field(None, description="handshake | heartbeat | event-notification")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 4. SubscriptionTopic - Subscription topic definition
class CreateSubscriptionTopicInput(BaseModel):
    """Input for creating a SubscriptionTopic resource"""
    resourceType: Literal["SubscriptionTopic"] = "SubscriptionTopic"
    url: str = Field(..., description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this subscription topic")
    resourceTrigger: Optional[List[Dict[str, Any]]] = Field(None, description="Resource triggers for subscription")
    canFilterBy: Optional[List[Dict[str, Any]]] = Field(None, description="Filter parameters")
    notificationShape: Optional[List[Dict[str, Any]]] = Field(None, description="Shape of notifications")

class SearchSubscriptionTopicInput(BaseModel):
    """Input for searching SubscriptionTopic resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the subscription topic")
    version: Optional[str] = Field(None, description="The business version")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# Research Resources (4)

# 5. Citation - Citation resource
class CreateCitationInput(BaseModel):
    """Input for creating a Citation resource"""
    resourceType: Literal["Citation"] = "Citation"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this citation")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this citation")
    author: Optional[List[Dict[str, Any]]] = Field(None, description="Authors")
    editor: Optional[List[Dict[str, Any]]] = Field(None, description="Editors")
    citedArtifact: Optional[Dict[str, Any]] = Field(None, description="Cited artifact")
    summary: Optional[List[Dict[str, Any]]] = Field(None, description="Summary of citation")

class SearchCitationInput(BaseModel):
    """Input for searching Citation resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the citation")
    version: Optional[str] = Field(None, description="The business version")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 6. ResearchDefinition - Research definition
class CreateResearchDefinitionInput(BaseModel):
    """Input for creating a ResearchDefinition resource"""
    resourceType: Literal["ResearchDefinition"] = "ResearchDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this research definition")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this research definition")
    population: Dict[str, Any] = Field(..., description="Population being studied")
    exposure: Optional[Dict[str, Any]] = Field(None, description="Exposure group")
    exposureAlternative: Optional[Dict[str, Any]] = Field(None, description="Alternative exposure group")
    outcome: Optional[Dict[str, Any]] = Field(None, description="Outcome being measured")

class SearchResearchDefinitionInput(BaseModel):
    """Input for searching ResearchDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the research definition")
    version: Optional[str] = Field(None, description="The business version")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 7. ResearchElementDefinition - Research element definition
class CreateResearchElementDefinitionInput(BaseModel):
    """Input for creating a ResearchElementDefinition resource"""
    resourceType: Literal["ResearchElementDefinition"] = "ResearchElementDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this research element definition")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this research element definition")
    type: str = Field(..., description="population | exposure | outcome")
    variableType: Optional[str] = Field(None, description="dichotomous | continuous | descriptive")
    characteristic: List[Dict[str, Any]] = Field(..., description="Characteristics of the element")

class SearchResearchElementDefinitionInput(BaseModel):
    """Input for searching ResearchElementDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the research element definition")
    version: Optional[str] = Field(None, description="The business version")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    type: Optional[str] = Field(None, description="population | exposure | outcome")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 8. ResearchSubject - Research subject
class CreateResearchSubjectInput(BaseModel):
    """Input for creating a ResearchSubject resource"""
    resourceType: Literal["ResearchSubject"] = "ResearchSubject"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifiers")
    status: str = Field(..., description="candidate | eligible | follow-up | ineligible | not-registered | off-study | on-study | on-study-intervention | on-study-observation | pending-on-study | potential-candidate | screening | withdrawn")
    period: Optional[Dict[str, Any]] = Field(None, description="Start and end of participation")
    study: Dict[str, Any] = Field(..., description="Study subject is part of")
    individual: Dict[str, Any] = Field(..., description="Individual subject")
    assignedArm: Optional[str] = Field(None, description="Assigned arm of the study")
    actualArm: Optional[str] = Field(None, description="Actual arm")
    consent: Optional[Dict[str, Any]] = Field(None, description="Agreement to participate")

class SearchResearchSubjectInput(BaseModel):
    """Input for searching ResearchSubject resources"""
    status: Optional[str] = Field(None, description="Status of subject")
    individual: Optional[str] = Field(None, description="Individual subject")
    study: Optional[str] = Field(None, description="Study subject is part of")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# Clinical Resources (1)

# 9. MolecularSequence - Molecular sequence
class CreateMolecularSequenceInput(BaseModel):
    """Input for creating a MolecularSequence resource"""
    resourceType: Literal["MolecularSequence"] = "MolecularSequence"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Unique identifiers")
    type: Optional[str] = Field(None, description="aa | dna | rna")
    coordinateSystem: int = Field(..., description="Base number of coordinate system (0 for 0-based numbering or 1 for 1-based)")
    patient: Optional[Dict[str, Any]] = Field(None, description="Patient sequence is about")
    specimen: Optional[Dict[str, Any]] = Field(None, description="Specimen used")
    device: Optional[Dict[str, Any]] = Field(None, description="Device used")
    performer: Optional[Dict[str, Any]] = Field(None, description="Who performed sequencing")
    quantity: Optional[Dict[str, Any]] = Field(None, description="Quantity of the sequence")
    referenceSeq: Optional[Dict[str, Any]] = Field(None, description="Reference sequence")
    variant: Optional[List[Dict[str, Any]]] = Field(None, description="Variant details")
    observedSeq: Optional[str] = Field(None, description="Observed sequence")
    quality: Optional[List[Dict[str, Any]]] = Field(None, description="Quality metrics")
    readCoverage: Optional[int] = Field(None, description="Read coverage")
    repository: Optional[List[Dict[str, Any]]] = Field(None, description="External repository")
    pointer: Optional[List[Dict[str, Any]]] = Field(None, description="Pointer to sequence")
    structureVariant: Optional[List[Dict[str, Any]]] = Field(None, description="Structural variant")

class SearchMolecularSequenceInput(BaseModel):
    """Input for searching MolecularSequence resources"""
    type: Optional[str] = Field(None, description="aa | dna | rna")
    patient: Optional[str] = Field(None, description="Patient sequence is about")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# Administrative Resources (1)

# 10. Basic - Basic resource
class CreateBasicInput(BaseModel):
    """Input for creating a Basic resource"""
    resourceType: Literal["Basic"] = "Basic"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifiers")
    code: Dict[str, Any] = Field(..., description="Kind of resource")
    subject: Optional[Dict[str, Any]] = Field(None, description="Subject of resource")
    created: Optional[str] = Field(None, description="When created")
    author: Optional[Dict[str, Any]] = Field(None, description="Who created")

class SearchBasicInput(BaseModel):
    """Input for searching Basic resources"""
    code: Optional[str] = Field(None, description="Kind of resource")
    subject: Optional[str] = Field(None, description="Subject of resource")
    created: Optional[str] = Field(None, description="When created")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# Medication Resources (1)

# 11. MedicationKnowledge - Medication knowledge
class CreateMedicationKnowledgeInput(BaseModel):
    """Input for creating a MedicationKnowledge resource"""
    resourceType: Literal["MedicationKnowledge"] = "MedicationKnowledge"
    code: Optional[Dict[str, Any]] = Field(None, description="Code that identifies medication")
    status: Optional[str] = Field(None, description="active | inactive | entered-in-error")
    manufacturer: Optional[Dict[str, Any]] = Field(None, description="Manufacturer of the item")
    doseForm: Optional[Dict[str, Any]] = Field(None, description="Form of the item")
    amount: Optional[Dict[str, Any]] = Field(None, description="Amount of drug in package")
    synonym: Optional[List[str]] = Field(None, description="Additional names")
    relatedMedicationKnowledge: Optional[List[Dict[str, Any]]] = Field(None, description="Related medication knowledge")
    associatedMedication: Optional[List[Dict[str, Any]]] = Field(None, description="Associated medications")
    productType: Optional[List[Dict[str, Any]]] = Field(None, description="Product type")
    monograph: Optional[List[Dict[str, Any]]] = Field(None, description="Monograph information")
    ingredient: Optional[List[Dict[str, Any]]] = Field(None, description="Active or inactive ingredient")
    preparationInstruction: Optional[str] = Field(None, description="Preparation instructions")
    intendedRoute: Optional[List[Dict[str, Any]]] = Field(None, description="Route of administration")
    cost: Optional[List[Dict[str, Any]]] = Field(None, description="Cost information")
    monitoringProgram: Optional[List[Dict[str, Any]]] = Field(None, description="Monitoring program")
    administrationGuidelines: Optional[List[Dict[str, Any]]] = Field(None, description="Administration guidelines")
    medicineClassification: Optional[List[Dict[str, Any]]] = Field(None, description="Medicine classification")
    packaging: Optional[Dict[str, Any]] = Field(None, description="Packaging details")
    drugCharacteristic: Optional[List[Dict[str, Any]]] = Field(None, description="Drug characteristics")
    regulatory: Optional[List[Dict[str, Any]]] = Field(None, description="Regulatory information")
    kinetics: Optional[List[Dict[str, Any]]] = Field(None, description="Pharmacokinetics")

class SearchMedicationKnowledgeInput(BaseModel):
    """Input for searching MedicationKnowledge resources"""
    code: Optional[str] = Field(None, description="Code that identifies medication")
    status: Optional[str] = Field(None, description="active | inactive | entered-in-error")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# Specialized Resources (12)

# 12. AuditEvent - Audit event record
class CreateAuditEventInput(BaseModel):
    """Input for creating an AuditEvent resource"""
    resourceType: Literal["AuditEvent"] = "AuditEvent"
    type: Dict[str, Any] = Field(..., description="Type/identifier of event")
    subtype: Optional[List[Dict[str, Any]]] = Field(None, description="Subtype of event")
    action: Optional[str] = Field(None, description="C | R | U | D | E (Create, Read, Update, Delete, Execute)")
    period: Optional[Dict[str, Any]] = Field(None, description="Event period")
    recorded: str = Field(..., description="When event was recorded")
    outcome: Optional[str] = Field(None, description="0 | 4 | 8 | 12 (Success | Minor failure | Serious failure | Major failure)")
    outcomeDesc: Optional[str] = Field(None, description="Description of outcome")
    purposeOfEvent: Optional[List[Dict[str, Any]]] = Field(None, description="Purpose of event")
    agent: List[Dict[str, Any]] = Field(..., description="Actors involved")
    source: Dict[str, Any] = Field(..., description="Audit event source")
    entity: Optional[List[Dict[str, Any]]] = Field(None, description="Data or objects used")

class SearchAuditEventInput(BaseModel):
    """Input for searching AuditEvent resources"""
    action: Optional[str] = Field(None, description="C | R | U | D | E")
    date: Optional[str] = Field(None, description="When event was recorded")
    outcome: Optional[str] = Field(None, description="0 | 4 | 8 | 12")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 13. Bundle - Bundle of resources
class CreateBundleInput(BaseModel):
    """Input for creating a Bundle resource"""
    resourceType: Literal["Bundle"] = "Bundle"
    identifier: Optional[Dict[str, Any]] = Field(None, description="Persistent identifier")
    type: str = Field(..., description="document | message | transaction | transaction-response | batch | batch-response | history | searchset | collection")
    timestamp: Optional[str] = Field(None, description="When the bundle was assembled")
    total: Optional[int] = Field(None, description="Total in search results")
    link: Optional[List[Dict[str, Any]]] = Field(None, description="Links related to this bundle")
    entry: Optional[List[Dict[str, Any]]] = Field(None, description="Entry in the bundle")
    signature: Optional[Dict[str, Any]] = Field(None, description="Digital signature")

class SearchBundleInput(BaseModel):
    """Input for searching Bundle resources"""
    type: Optional[str] = Field(None, description="Bundle type")
    timestamp: Optional[str] = Field(None, description="When assembled")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 14. CoverageEligibilityRequest - Coverage eligibility request
class CreateCoverageEligibilityRequestInput(BaseModel):
    """Input for creating a CoverageEligibilityRequest resource"""
    resourceType: Literal["CoverageEligibilityRequest"] = "CoverageEligibilityRequest"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifiers")
    status: str = Field(..., description="active | cancelled | draft | entered-in-error")
    priority: Optional[Dict[str, Any]] = Field(None, description="Desired processing priority")
    purpose: List[str] = Field(..., description="auth-requirements | benefits | discovery | validation")
    patient: Dict[str, Any] = Field(..., description="Patient")
    servicedDate: Optional[str] = Field(None, description="Service date")
    servicedPeriod: Optional[Dict[str, Any]] = Field(None, description="Service period")
    created: str = Field(..., description="Creation date")
    enterer: Optional[Dict[str, Any]] = Field(None, description="Author")
    provider: Optional[Dict[str, Any]] = Field(None, description="Provider")
    insurer: Dict[str, Any] = Field(..., description="Coverage issuer")
    facility: Optional[Dict[str, Any]] = Field(None, description="Servicing facility")
    supportingInfo: Optional[List[Dict[str, Any]]] = Field(None, description="Supporting information")
    insurance: Optional[List[Dict[str, Any]]] = Field(None, description="Patient insurance")
    item: Optional[List[Dict[str, Any]]] = Field(None, description="Item to be evaluated")

class SearchCoverageEligibilityRequestInput(BaseModel):
    """Input for searching CoverageEligibilityRequest resources"""
    status: Optional[str] = Field(None, description="Request status")
    patient: Optional[str] = Field(None, description="Patient")
    created: Optional[str] = Field(None, description="Creation date")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 15. CoverageEligibilityResponse - Coverage eligibility response
class CreateCoverageEligibilityResponseInput(BaseModel):
    """Input for creating a CoverageEligibilityResponse resource"""
    resourceType: Literal["CoverageEligibilityResponse"] = "CoverageEligibilityResponse"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifiers")
    status: str = Field(..., description="active | cancelled | draft | entered-in-error")
    purpose: List[str] = Field(..., description="auth-requirements | benefits | discovery | validation")
    patient: Dict[str, Any] = Field(..., description="Patient")
    servicedDate: Optional[str] = Field(None, description="Service date")
    servicedPeriod: Optional[Dict[str, Any]] = Field(None, description="Service period")
    created: str = Field(..., description="Creation date")
    request: Dict[str, Any] = Field(..., description="Eligibility request")
    outcome: str = Field(..., description="queued | complete | error | partial")
    disposition: Optional[str] = Field(None, description="Disposition message")
    insurer: Dict[str, Any] = Field(..., description="Coverage issuer")
    insurance: Optional[List[Dict[str, Any]]] = Field(None, description="Patient insurance")
    preAuthRef: Optional[str] = Field(None, description="Preauthorization reference")
    form: Optional[Dict[str, Any]] = Field(None, description="Printed form")
    error: Optional[List[Dict[str, Any]]] = Field(None, description="Processing errors")

class SearchCoverageEligibilityResponseInput(BaseModel):
    """Input for searching CoverageEligibilityResponse resources"""
    status: Optional[str] = Field(None, description="Response status")
    patient: Optional[str] = Field(None, description="Patient")
    created: Optional[str] = Field(None, description="Creation date")
    outcome: Optional[str] = Field(None, description="queued | complete | error | partial")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 16. DocumentManifest - Document manifest
class CreateDocumentManifestInput(BaseModel):
    """Input for creating a DocumentManifest resource"""
    resourceType: Literal["DocumentManifest"] = "DocumentManifest"
    masterIdentifier: Optional[Dict[str, Any]] = Field(None, description="Master identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Other identifiers")
    status: str = Field(..., description="current | superseded | entered-in-error")
    type: Optional[Dict[str, Any]] = Field(None, description="Kind of document set")
    subject: Optional[Dict[str, Any]] = Field(None, description="Subject of the manifest")
    created: Optional[str] = Field(None, description="When created")
    author: Optional[List[Dict[str, Any]]] = Field(None, description="Authors")
    recipient: Optional[List[Dict[str, Any]]] = Field(None, description="Intended recipients")
    source: Optional[str] = Field(None, description="Source system")
    description: Optional[str] = Field(None, description="Human-readable description")
    content: List[Dict[str, Any]] = Field(..., description="Items in manifest")
    related: Optional[List[Dict[str, Any]]] = Field(None, description="Related resources")

class SearchDocumentManifestInput(BaseModel):
    """Input for searching DocumentManifest resources"""
    status: Optional[str] = Field(None, description="current | superseded | entered-in-error")
    subject: Optional[str] = Field(None, description="Subject of the manifest")
    created: Optional[str] = Field(None, description="When created")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 17. ImmunizationEvaluation - Immunization evaluation
class CreateImmunizationEvaluationInput(BaseModel):
    """Input for creating an ImmunizationEvaluation resource"""
    resourceType: Literal["ImmunizationEvaluation"] = "ImmunizationEvaluation"
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifiers")
    status: str = Field(..., description="completed | entered-in-error")
    patient: Dict[str, Any] = Field(..., description="Patient")
    date: Optional[str] = Field(None, description="Date evaluation was published")
    authority: Optional[Dict[str, Any]] = Field(None, description="Who performed evaluation")
    targetDisease: Dict[str, Any] = Field(..., description="Disease being evaluated for")
    immunizationEvent: Dict[str, Any] = Field(..., description="Immunization being evaluated")
    doseStatus: Dict[str, Any] = Field(..., description="valid | notvalid")
    doseStatusReason: Optional[List[Dict[str, Any]]] = Field(None, description="Reason for status")
    description: Optional[str] = Field(None, description="Evaluation notes")
    series: Optional[str] = Field(None, description="Name of vaccine series")
    doseNumberPositiveInt: Optional[int] = Field(None, description="Dose number")
    doseNumberString: Optional[str] = Field(None, description="Dose number (string)")
    seriesDosesPositiveInt: Optional[int] = Field(None, description="Series doses")
    seriesDosesString: Optional[str] = Field(None, description="Series doses (string)")

class SearchImmunizationEvaluationInput(BaseModel):
    """Input for searching ImmunizationEvaluation resources"""
    status: Optional[str] = Field(None, description="completed | entered-in-error")
    patient: Optional[str] = Field(None, description="Patient")
    date: Optional[str] = Field(None, description="Date evaluation was published")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 18. ObservationDefinition - Observation definition
class CreateObservationDefinitionInput(BaseModel):
    """Input for creating an ObservationDefinition resource"""
    resourceType: Literal["ObservationDefinition"] = "ObservationDefinition"
    category: Optional[List[Dict[str, Any]]] = Field(None, description="Category of observation")
    code: Dict[str, Any] = Field(..., description="Type of observation")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Business identifiers")
    permittedDataType: Optional[List[str]] = Field(None, description="Quantity | CodeableConcept | string | boolean | integer | Range | Ratio | SampledData | time | dateTime | Period")
    multipleResultsAllowed: Optional[bool] = Field(None, description="Multiple results allowed")
    method: Optional[Dict[str, Any]] = Field(None, description="Method used")
    preferredReportName: Optional[str] = Field(None, description="Preferred report name")
    quantitativeDetails: Optional[Dict[str, Any]] = Field(None, description="Quantitative details")
    qualifiedInterval: Optional[List[Dict[str, Any]]] = Field(None, description="Qualified range for results")
    validCodedValueSet: Optional[Dict[str, Any]] = Field(None, description="Valid coded values")
    normalCodedValueSet: Optional[Dict[str, Any]] = Field(None, description="Normal coded values")
    abnormalCodedValueSet: Optional[Dict[str, Any]] = Field(None, description="Abnormal coded values")
    criticalCodedValueSet: Optional[Dict[str, Any]] = Field(None, description="Critical coded values")

class SearchObservationDefinitionInput(BaseModel):
    """Input for searching ObservationDefinition resources"""
    code: Optional[str] = Field(None, description="Type of observation")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 19. OperationOutcome - Operation outcome
class CreateOperationOutcomeInput(BaseModel):
    """Input for creating an OperationOutcome resource"""
    resourceType: Literal["OperationOutcome"] = "OperationOutcome"
    issue: List[Dict[str, Any]] = Field(..., description="Issues or errors")

class SearchOperationOutcomeInput(BaseModel):
    """Input for searching OperationOutcome resources"""
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 20. SpecimenDefinition - Specimen definition
class CreateSpecimenDefinitionInput(BaseModel):
    """Input for creating a SpecimenDefinition resource"""
    resourceType: Literal["SpecimenDefinition"] = "SpecimenDefinition"
    identifier: Optional[Dict[str, Any]] = Field(None, description="Business identifier")
    typeCollected: Optional[Dict[str, Any]] = Field(None, description="Type of specimen collected")
    patientPreparation: Optional[List[Dict[str, Any]]] = Field(None, description="Patient preparation")
    timeAspect: Optional[str] = Field(None, description="Time aspect")
    collection: Optional[List[Dict[str, Any]]] = Field(None, description="Collection procedure")
    typeTested: Optional[List[Dict[str, Any]]] = Field(None, description="Specimen type tested")

class SearchSpecimenDefinitionInput(BaseModel):
    """Input for searching SpecimenDefinition resources"""
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 21. SubstancePolymer - Substance polymer
class CreateSubstancePolymerInput(BaseModel):
    """Input for creating a SubstancePolymer resource"""
    resourceType: Literal["SubstancePolymer"] = "SubstancePolymer"
    class_: Optional[Dict[str, Any]] = Field(None, alias="class", description="Class of polymer")
    geometry: Optional[Dict[str, Any]] = Field(None, description="Geometry of polymer")
    copolymerConnectivity: Optional[List[Dict[str, Any]]] = Field(None, description="Copolymer connectivity")
    modification: Optional[List[str]] = Field(None, description="Polymer modifications")
    monomerSet: Optional[List[Dict[str, Any]]] = Field(None, description="Monomer sets")
    repeat: Optional[List[Dict[str, Any]]] = Field(None, description="Repeat units")

class SearchSubstancePolymerInput(BaseModel):
    """Input for searching SubstancePolymer resources"""
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 22. TestReport - Test report
class CreateTestReportInput(BaseModel):
    """Input for creating a TestReport resource"""
    resourceType: Literal["TestReport"] = "TestReport"
    identifier: Optional[Dict[str, Any]] = Field(None, description="External identifier")
    name: Optional[str] = Field(None, description="Informal name")
    status: str = Field(..., description="completed | in-progress | waiting | stopped | entered-in-error")
    testScript: Dict[str, Any] = Field(..., description="TestScript executed")
    result: str = Field(..., description="pass | fail | pending")
    score: Optional[float] = Field(None, description="Score (0-100)")
    tester: Optional[str] = Field(None, description="Name of tester")
    issued: Optional[str] = Field(None, description="When test report was issued")
    participant: Optional[List[Dict[str, Any]]] = Field(None, description="Participants")
    setup: Optional[Dict[str, Any]] = Field(None, description="Setup operations")
    test: Optional[List[Dict[str, Any]]] = Field(None, description="Test operations")
    teardown: Optional[Dict[str, Any]] = Field(None, description="Teardown operations")

class SearchTestReportInput(BaseModel):
    """Input for searching TestReport resources"""
    status: Optional[str] = Field(None, description="completed | in-progress | waiting | stopped")
    result: Optional[str] = Field(None, description="pass | fail | pending")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 23. TestScript - Test script
class CreateTestScriptInput(BaseModel):
    """Input for creating a TestScript resource"""
    resourceType: Literal["TestScript"] = "TestScript"
    url: str = Field(..., description="Canonical identifier")
    identifier: Optional[Dict[str, Any]] = Field(None, description="Additional identifier")
    version: Optional[str] = Field(None, description="Business version")
    name: str = Field(..., description="Name for this test script")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this test script")
    origin: Optional[List[Dict[str, Any]]] = Field(None, description="Test system origins")
    destination: Optional[List[Dict[str, Any]]] = Field(None, description="Test system destinations")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Required metadata")
    fixture: Optional[List[Dict[str, Any]]] = Field(None, description="Test fixtures")
    profile: Optional[List[Dict[str, Any]]] = Field(None, description="Profiles used")
    variable: Optional[List[Dict[str, Any]]] = Field(None, description="Test variables")
    setup: Optional[Dict[str, Any]] = Field(None, description="Setup operations")
    test: Optional[List[Dict[str, Any]]] = Field(None, description="Test operations")
    teardown: Optional[Dict[str, Any]] = Field(None, description="Teardown operations")

class SearchTestScriptInput(BaseModel):
    """Input for searching TestScript resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the test script")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")
