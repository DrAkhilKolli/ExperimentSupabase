"""
Phase 4: Foundation & Metadata Resources (16 resources)
FHIR R4B Resources for terminology, conformance, and workflow definitions

This module implements input schemas for FHIR foundation and metadata resources
including terminology services (CodeSystem, ValueSet), conformance statements
(CapabilityStatement, StructureDefinition), and workflow definitions (ActivityDefinition,
PlanDefinition).
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal


# 1. ActivityDefinition - Definition of an activity to be performed
class CreateActivityDefinitionInput(BaseModel):
    """Input for creating an ActivityDefinition resource"""
    resourceType: Literal["ActivityDefinition"] = "ActivityDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier for this activity definition")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifier for the activity definition")
    version: Optional[str] = Field(None, description="Business version of the activity definition")
    name: Optional[str] = Field(None, description="Name for this activity definition (computer friendly)")
    title: Optional[str] = Field(None, description="Name for this activity definition (human friendly)")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes, not real usage")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this activity definition is defined")
    usage: Optional[str] = Field(None, description="Describes the clinical usage")
    topic: Optional[List[Dict[str, Any]]] = Field(None, description="E.g. Education, Treatment, Assessment")
    kind: Optional[str] = Field(None, description="Kind of resource (Appointment, Procedure, etc.)")
    profile: Optional[str] = Field(None, description="What profile the resource needs to conform to")
    code: Optional[Dict[str, Any]] = Field(None, description="Detail type of activity")
    intent: Optional[str] = Field(None, description="proposal | plan | order")
    priority: Optional[str] = Field(None, description="routine | urgent | asap | stat")
    timingTiming: Optional[Dict[str, Any]] = Field(None, description="When activity is to occur")
    participant: Optional[List[Dict[str, Any]]] = Field(None, description="Who should participate")
    productReference: Optional[Dict[str, Any]] = Field(None, description="What's administered/supplied")
    dosage: Optional[List[Dict[str, Any]]] = Field(None, description="Detailed dosage instructions")

class SearchActivityDefinitionInput(BaseModel):
    """Input for searching ActivityDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the activity definition")
    version: Optional[str] = Field(None, description="The business version of the activity definition")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    title: Optional[str] = Field(None, description="Human-friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 2. CapabilityStatement - System capabilities
class CreateCapabilityStatementInput(BaseModel):
    """Input for creating a CapabilityStatement resource"""
    resourceType: Literal["CapabilityStatement"] = "CapabilityStatement"
    url: Optional[str] = Field(None, description="Canonical identifier")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this capability statement")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: str = Field(..., description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    kind: str = Field(..., description="instance | capability | requirements")
    fhirVersion: str = Field(..., description="FHIR Version (e.g., 4.3.0)")
    format: List[str] = Field(..., description="formats supported (xml | json | ttl | mime type)")
    rest: Optional[List[Dict[str, Any]]] = Field(None, description="REST API capabilities")
    messaging: Optional[List[Dict[str, Any]]] = Field(None, description="Messaging capabilities")
    document: Optional[List[Dict[str, Any]]] = Field(None, description="Document capabilities")

class SearchCapabilityStatementInput(BaseModel):
    """Input for searching CapabilityStatement resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the capability statement")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    fhirVersion: Optional[str] = Field(None, description="FHIR version")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 3. CodeSystem - Declares a code system
class CreateCodeSystemInput(BaseModel):
    """Input for creating a CodeSystem resource (NOTE: CodeSystem already exists in foundation.py)"""
    resourceType: Literal["CodeSystem"] = "CodeSystem"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this code system")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    caseSensitive: Optional[bool] = Field(None, description="If code comparison is case sensitive")
    valueSet: Optional[str] = Field(None, description="Canonical reference to value set")
    hierarchyMeaning: Optional[str] = Field(None, description="grouped-by | is-a | part-of | classified-with")
    compositional: Optional[bool] = Field(None, description="If code system defines compositional grammar")
    content: str = Field(..., description="not-present | example | fragment | complete | supplement")
    count: Optional[int] = Field(None, description="Total concepts in the code system")
    concept: Optional[List[Dict[str, Any]]] = Field(None, description="Concepts in the code system")

class SearchCodeSystemInput(BaseModel):
    """Input for searching CodeSystem resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the code system")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    content: Optional[str] = Field(None, description="not-present | example | fragment | complete")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 4. CompartmentDefinition - Compartment definition
class CreateCompartmentDefinitionInput(BaseModel):
    """Input for creating a CompartmentDefinition resource"""
    resourceType: Literal["CompartmentDefinition"] = "CompartmentDefinition"
    url: str = Field(..., description="Canonical identifier")
    version: Optional[str] = Field(None, description="Business version")
    name: str = Field(..., description="Name for this compartment definition")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this compartment definition")
    code: str = Field(..., description="Patient | Encounter | RelatedPerson | Practitioner | Device")
    search: bool = Field(..., description="Whether the search syntax is supported")
    resource: Optional[List[Dict[str, Any]]] = Field(None, description="How resource is related to compartment")

class SearchCompartmentDefinitionInput(BaseModel):
    """Input for searching CompartmentDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the compartment definition")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    code: Optional[str] = Field(None, description="Patient | Encounter | RelatedPerson | Practitioner | Device")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 5. ExampleScenario - Example of workflow instance
class CreateExampleScenarioInput(BaseModel):
    """Input for creating an ExampleScenario resource"""
    resourceType: Literal["ExampleScenario"] = "ExampleScenario"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this example scenario")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Purpose of the example scenario")
    actor: Optional[List[Dict[str, Any]]] = Field(None, description="Actor participating in the scenario")
    instance: Optional[List[Dict[str, Any]]] = Field(None, description="Resource instances used in scenario")
    process: Optional[List[Dict[str, Any]]] = Field(None, description="Process steps in scenario")
    workflow: Optional[List[str]] = Field(None, description="Workflow URLs")

class SearchExampleScenarioInput(BaseModel):
    """Input for searching ExampleScenario resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the example scenario")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    date: Optional[str] = Field(None, description="Date last changed")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 6. GraphDefinition - Graph definition
class CreateGraphDefinitionInput(BaseModel):
    """Input for creating a GraphDefinition resource"""
    resourceType: Literal["GraphDefinition"] = "GraphDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier")
    version: Optional[str] = Field(None, description="Business version")
    name: str = Field(..., description="Name for this graph definition")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this graph definition")
    start: str = Field(..., description="Starting resource type")
    profile: Optional[str] = Field(None, description="Profile on base resource")
    link: Optional[List[Dict[str, Any]]] = Field(None, description="Links this graph makes rules about")

class SearchGraphDefinitionInput(BaseModel):
    """Input for searching GraphDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the graph definition")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    start: Optional[str] = Field(None, description="Starting resource type")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 7. ImplementationGuide - Implementation guide
class CreateImplementationGuideInput(BaseModel):
    """Input for creating an ImplementationGuide resource"""
    resourceType: Literal["ImplementationGuide"] = "ImplementationGuide"
    url: str = Field(..., description="Canonical identifier")
    version: Optional[str] = Field(None, description="Business version")
    name: str = Field(..., description="Name for this implementation guide")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    packageId: str = Field(..., description="NPM Package name for IG")
    fhirVersion: List[str] = Field(..., description="FHIR Version(s) this IG targets")
    dependsOn: Optional[List[Dict[str, Any]]] = Field(None, description="Other IGs this depends on")
    global_: Optional[List[Dict[str, Any]]] = Field(None, alias="global", description="Profiles that apply globally")
    definition: Optional[Dict[str, Any]] = Field(None, description="Information needed to build the IG")
    manifest: Optional[Dict[str, Any]] = Field(None, description="Info about rendered IG")

class SearchImplementationGuideInput(BaseModel):
    """Input for searching ImplementationGuide resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the implementation guide")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 8. Library - Logic library
class CreateLibraryInput(BaseModel):
    """Input for creating a Library resource"""
    resourceType: Literal["Library"] = "Library"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this library")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    type: Dict[str, Any] = Field(..., description="logic-library | model-definition | asset-collection | module-definition")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this library")
    usage: Optional[str] = Field(None, description="How the library is used")
    topic: Optional[List[Dict[str, Any]]] = Field(None, description="Topics for the library")
    relatedArtifact: Optional[List[Dict[str, Any]]] = Field(None, description="Related artifacts")
    parameter: Optional[List[Dict[str, Any]]] = Field(None, description="Parameters defined by the library")
    dataRequirement: Optional[List[Dict[str, Any]]] = Field(None, description="Data requirements")
    content: Optional[List[Dict[str, Any]]] = Field(None, description="Library contents")

class SearchLibraryInput(BaseModel):
    """Input for searching Library resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the library")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    type: Optional[str] = Field(None, description="logic-library | model-definition | asset-collection")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 9. Measure - Quality measure
class CreateMeasureInput(BaseModel):
    """Input for creating a Measure resource"""
    resourceType: Literal["Measure"] = "Measure"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this measure")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this measure")
    usage: Optional[str] = Field(None, description="How the measure is used")
    topic: Optional[List[Dict[str, Any]]] = Field(None, description="Topics for the measure")
    scoring: Optional[Dict[str, Any]] = Field(None, description="proportion | ratio | continuous-variable | cohort")
    type: Optional[List[Dict[str, Any]]] = Field(None, description="process | outcome | structure | patient-reported-outcome")
    improvementNotation: Optional[Dict[str, Any]] = Field(None, description="increase | decrease")
    group: Optional[List[Dict[str, Any]]] = Field(None, description="Population criteria groups")
    supplementalData: Optional[List[Dict[str, Any]]] = Field(None, description="Additional data for reporting")

class SearchMeasureInput(BaseModel):
    """Input for searching Measure resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the measure")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 10. MessageDefinition - Message definition
class CreateMessageDefinitionInput(BaseModel):
    """Input for creating a MessageDefinition resource"""
    resourceType: Literal["MessageDefinition"] = "MessageDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this message definition")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: str = Field(..., description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this message definition")
    eventCoding: Optional[Dict[str, Any]] = Field(None, description="Event code")
    eventUri: Optional[str] = Field(None, description="Event URI")
    category: Optional[str] = Field(None, description="consequence | currency | notification")
    focus: Optional[List[Dict[str, Any]]] = Field(None, description="Resource(s) that are the subject of the event")
    responseRequired: Optional[str] = Field(None, description="always | on-error | never | on-success")
    allowedResponse: Optional[List[Dict[str, Any]]] = Field(None, description="Responses to this message")

class SearchMessageDefinitionInput(BaseModel):
    """Input for searching MessageDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the message definition")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    category: Optional[str] = Field(None, description="consequence | currency | notification")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 11. NamingSystem - Naming system
class CreateNamingSystemInput(BaseModel):
    """Input for creating a NamingSystem resource"""
    resourceType: Literal["NamingSystem"] = "NamingSystem"
    name: str = Field(..., description="Name for this naming system")
    status: str = Field(..., description="draft | active | retired | unknown")
    kind: str = Field(..., description="codesystem | identifier | root")
    date: str = Field(..., description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    responsible: Optional[str] = Field(None, description="Who maintains system namespace")
    type: Optional[Dict[str, Any]] = Field(None, description="Type of identifier")
    description: Optional[str] = Field(None, description="Natural language description")
    usage: Optional[str] = Field(None, description="How the naming system is used")
    uniqueId: List[Dict[str, Any]] = Field(..., description="Unique identifiers for the namespace")

class SearchNamingSystemInput(BaseModel):
    """Input for searching NamingSystem resources"""
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    kind: Optional[str] = Field(None, description="codesystem | identifier | root")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 12. OperationDefinition - Operation definition
class CreateOperationDefinitionInput(BaseModel):
    """Input for creating an OperationDefinition resource"""
    resourceType: Literal["OperationDefinition"] = "OperationDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier")
    version: Optional[str] = Field(None, description="Business version")
    name: str = Field(..., description="Name for this operation definition")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    kind: str = Field(..., description="operation | query")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this operation definition")
    code: str = Field(..., description="Name used to invoke the operation")
    base: Optional[str] = Field(None, description="Base operation definition")
    resource: Optional[List[str]] = Field(None, description="Types this operation applies to")
    system: bool = Field(..., description="Invoke at system level")
    type: bool = Field(..., description="Invoke at resource type level")
    instance: bool = Field(..., description="Invoke at instance level")
    parameter: Optional[List[Dict[str, Any]]] = Field(None, description="Parameters for operation")
    overload: Optional[List[Dict[str, Any]]] = Field(None, description="Define overloads")

class SearchOperationDefinitionInput(BaseModel):
    """Input for searching OperationDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the operation definition")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    code: Optional[str] = Field(None, description="Name used to invoke the operation")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 13. PlanDefinition - Plan definition
class CreatePlanDefinitionInput(BaseModel):
    """Input for creating a PlanDefinition resource"""
    resourceType: Literal["PlanDefinition"] = "PlanDefinition"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this plan definition")
    title: Optional[str] = Field(None, description="Title for human")
    type: Optional[Dict[str, Any]] = Field(None, description="order-set | clinical-protocol | eca-rule | workflow-definition")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this plan definition")
    usage: Optional[str] = Field(None, description="How the plan is used")
    topic: Optional[List[Dict[str, Any]]] = Field(None, description="Topics for the plan")
    goal: Optional[List[Dict[str, Any]]] = Field(None, description="What goals")
    action: Optional[List[Dict[str, Any]]] = Field(None, description="Action defined by the plan")

class SearchPlanDefinitionInput(BaseModel):
    """Input for searching PlanDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the plan definition")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 14. SearchParameter - Search parameter definition
class CreateSearchParameterInput(BaseModel):
    """Input for creating a SearchParameter resource"""
    resourceType: Literal["SearchParameter"] = "SearchParameter"
    url: str = Field(..., description="Canonical identifier")
    version: Optional[str] = Field(None, description="Business version")
    name: str = Field(..., description="Name for this search parameter")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: str = Field(..., description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this search parameter")
    code: str = Field(..., description="Code used in URL")
    base: List[str] = Field(..., description="Resources this search parameter applies to")
    type: str = Field(..., description="number | date | string | token | reference | composite | quantity | uri | special")
    expression: Optional[str] = Field(None, description="FHIRPath expression for search parameter")
    xpath: Optional[str] = Field(None, description="XPath for search parameter")
    comparator: Optional[List[str]] = Field(None, description="eq | ne | gt | lt | ge | le | sa | eb | ap")
    modifier: Optional[List[str]] = Field(None, description="missing | exact | contains | etc.")
    component: Optional[List[Dict[str, Any]]] = Field(None, description="For composite search parameters")

class SearchSearchParameterInput(BaseModel):
    """Input for searching SearchParameter resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the search parameter")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    code: Optional[str] = Field(None, description="Code used in URL")
    base: Optional[str] = Field(None, description="Resources this search parameter applies to")
    type: Optional[str] = Field(None, description="number | date | string | token | reference | composite")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 15. StructureDefinition - Structure definition
class CreateStructureDefinitionInput(BaseModel):
    """Input for creating a StructureDefinition resource"""
    resourceType: Literal["StructureDefinition"] = "StructureDefinition"
    url: str = Field(..., description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: str = Field(..., description="Name for this structure definition")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this structure definition")
    fhirVersion: Optional[str] = Field(None, description="FHIR Version this StructureDefinition targets")
    kind: str = Field(..., description="primitive-type | complex-type | resource | logical")
    abstract: bool = Field(..., description="Whether the structure is abstract")
    type: str = Field(..., description="Type defined or constrained by this structure")
    baseDefinition: Optional[str] = Field(None, description="Definition that this constrains")
    derivation: Optional[str] = Field(None, description="specialization | constraint")
    snapshot: Optional[Dict[str, Any]] = Field(None, description="Snapshot view of the structure")
    differential: Optional[Dict[str, Any]] = Field(None, description="Differential view of the structure")

class SearchStructureDefinitionInput(BaseModel):
    """Input for searching StructureDefinition resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the structure definition")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    kind: Optional[str] = Field(None, description="primitive-type | complex-type | resource | logical")
    type: Optional[str] = Field(None, description="Type defined or constrained by this structure")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 16. StructureMap - Structure map
class CreateStructureMapInput(BaseModel):
    """Input for creating a StructureMap resource"""
    resourceType: Literal["StructureMap"] = "StructureMap"
    url: str = Field(..., description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: str = Field(..., description="Name for this structure map")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this structure map")
    structure: Optional[List[Dict[str, Any]]] = Field(None, description="Structures used by this map")
    import_: Optional[List[str]] = Field(None, alias="import", description="Other maps used by this map")
    group: List[Dict[str, Any]] = Field(..., description="Named sections for reusable transformation rules")

class SearchStructureMapInput(BaseModel):
    """Input for searching StructureMap resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the structure map")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 17. TerminologyCapabilities - Terminology capabilities
class CreateTerminologyCapabilitiesInput(BaseModel):
    """Input for creating a TerminologyCapabilities resource"""
    resourceType: Literal["TerminologyCapabilities"] = "TerminologyCapabilities"
    url: Optional[str] = Field(None, description="Canonical identifier")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this terminology capabilities")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: str = Field(..., description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this terminology capabilities")
    kind: str = Field(..., description="instance | capability | requirements")
    software: Optional[Dict[str, Any]] = Field(None, description="Software that is covered by this")
    implementation: Optional[Dict[str, Any]] = Field(None, description="If this describes a specific instance")
    lockedDate: Optional[bool] = Field(None, description="Whether lockedDate is supported")
    codeSystem: Optional[List[Dict[str, Any]]] = Field(None, description="Code systems supported")
    expansion: Optional[Dict[str, Any]] = Field(None, description="Value set expansion interaction details")
    codeSearch: Optional[str] = Field(None, description="explicit | all")
    validateCode: Optional[Dict[str, Any]] = Field(None, description="Validation interaction details")
    translation: Optional[Dict[str, Any]] = Field(None, description="Translation interaction details")
    closure: Optional[Dict[str, Any]] = Field(None, description="Closure interaction details")

class SearchTerminologyCapabilitiesInput(BaseModel):
    """Input for searching TerminologyCapabilities resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the terminology capabilities")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")


# 18. ValueSet - Value set (NOTE: ValueSet already exists in foundation.py - this is extended version)
class CreateValueSetInput(BaseModel):
    """Input for creating a ValueSet resource"""
    resourceType: Literal["ValueSet"] = "ValueSet"
    url: Optional[str] = Field(None, description="Canonical identifier")
    identifier: Optional[List[Dict[str, Any]]] = Field(None, description="Additional identifiers")
    version: Optional[str] = Field(None, description="Business version")
    name: Optional[str] = Field(None, description="Name for this value set")
    title: Optional[str] = Field(None, description="Title for human")
    status: str = Field(..., description="draft | active | retired | unknown")
    experimental: Optional[bool] = Field(None, description="For testing purposes")
    date: Optional[str] = Field(None, description="Date last changed")
    publisher: Optional[str] = Field(None, description="Name of the publisher")
    description: Optional[str] = Field(None, description="Natural language description")
    purpose: Optional[str] = Field(None, description="Why this value set")
    immutable: Optional[bool] = Field(None, description="If immutable")
    compose: Optional[Dict[str, Any]] = Field(None, description="Content logical definition of the value set")
    expansion: Optional[Dict[str, Any]] = Field(None, description="Expansion of the value set")

class SearchValueSetInput(BaseModel):
    """Input for searching ValueSet resources"""
    url: Optional[str] = Field(None, description="The uri that identifies the value set")
    version: Optional[str] = Field(None, description="The business version")
    name: Optional[str] = Field(None, description="Computationally friendly name")
    status: Optional[str] = Field(None, description="draft | active | retired | unknown")
    count: Optional[int] = Field(None, alias="_count", description="Number of results per page")
