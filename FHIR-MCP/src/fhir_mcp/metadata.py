"""FHIR Metadata Module

This module provides FHIR capability statement and metadata information about
the MCP server's supported features, operations, and resources.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List

# All supported FHIR resources (auto-generated from tool registry)
# Total: 147 resources (All Phases 1-5 complete)
# Coverage: 100% of FHIR R4B (144/144 official resources + 3 legacy)
SUPPORTED_RESOURCES = [
    'Account',
    'ActivityDefinition',
    'AdministrableProductDefinition',
    'AdverseEvent',
    'AllergyIntolerance',
    'Appointment',
    'AppointmentResponse',
    'AuditEvent',
    'Basic',
    'Binary',
    'BiologicallyDerivedProduct',
    'BodyStructure',
    'Bundle',
    'CapabilityStatement',
    'CarePlan',
    'CareTeam',
    'ChargeItem',
    'ChargeItemDefinition',
    'Citation',
    'Claim',
    'ClaimResponse',
    'ClinicalImpression',
    'ClinicalUseDefinition',
    'CodeSystem',
    'Communication',
    'CommunicationRequest',
    'CompartmentDefinition',
    'Composition',
    'ConceptMap',
    'Condition',
    'Consent',
    'Contract',
    'Coverage',
    'CoverageEligibilityRequest',
    'CoverageEligibilityResponse',
    'DetectedIssue',
    'Device',
    'DeviceDefinition',
    'DeviceMetric',
    'DeviceRequest',
    'DeviceUseStatement',
    'DiagnosticReport',
    'DocumentManifest',
    'DocumentReference',
    'EligibilityRequest',
    'EligibilityResponse',
    'Encounter',
    'Endpoint',
    'EnrollmentRequest',
    'EnrollmentResponse',
    'EpisodeOfCare',
    'EventDefinition',
    'Evidence',
    'EvidenceReport',
    'EvidenceVariable',
    'ExampleScenario',
    'ExplanationOfBenefit',
    'FamilyMemberHistory',
    'Flag',
    'Goal',
    'GraphDefinition',
    'Group',
    'GuidanceResponse',
    'HealthcareService',
    'ImagingStudy',
    'Immunization',
    'ImmunizationEvaluation',
    'ImmunizationRecommendation',
    'ImplementationGuide',
    'Ingredient',
    'InsurancePlan',
    'Invoice',
    'Library',
    'Linkage',
    'List',
    'Location',
    'ManufacturedItemDefinition',
    'Measure',
    'MeasureReport',
    'Media',
    'Medication',
    'MedicationAdministration',
    'MedicationDispense',
    'MedicationKnowledge',
    'MedicationRequest',
    'MedicationStatement',
    'MedicinalProductDefinition',
    'MessageDefinition',
    'MessageHeader',
    'MolecularSequence',
    'NamingSystem',
    'NutritionOrder',
    'NutritionProduct',
    'Observation',
    'ObservationDefinition',
    'OperationDefinition',
    'OperationOutcome',
    'Organization',
    'OrganizationAffiliation',
    'PackagedProductDefinition',
    'Parameter',
    'Patient',
    'PaymentNotice',
    'PaymentReconciliation',
    'Person',
    'PlanDefinition',
    'Practitioner',
    'PractitionerRole',
    'Procedure',
    'Provenance',
    'Questionnaire',
    'QuestionnaireResponse',
    'RegulatedAuthorization',
    'RelatedPerson',
    'RequestGroup',
    'ResearchDefinition',
    'ResearchElementDefinition',
    'ResearchStudy',
    'ResearchSubject',
    'RiskAssessment',
    'Schedule',
    'SearchParameter',
    'ServiceRequest',
    'Slot',
    'Specimen',
    'SpecimenDefinition',
    'StructureDefinition',
    'StructureMap',
    'Subscription',
    'SubscriptionStatus',
    'SubscriptionTopic',
    'Substance',
    'SubstanceDefinition',
    'SubstanceNucleicAcid',
    'SubstancePolymer',
    'SubstanceProtein',
    'SubstanceReferenceInformation',
    'SubstanceSourceMaterial',
    'SupplyDelivery',
    'SupplyRequest',
    'Task',
    'TerminologyCapabilities',
    'TestReport',
    'TestScript',
    'ValueSet',
    'VerificationResult',
    'VisionPrescription'
]


def generate_capability_statement() -> Dict[str, Any]:
    """Generate FHIR capability statement showing supported features"""
    now = datetime.now(timezone.utc).isoformat()
    
    resource_interactions = [
        {"code": "read"},
        {"code": "update"},
        {"code": "delete"},
        {"code": "history"},
        {"code": "search-type"}
    ]
    
    def make_resource(type_name: str) -> Dict[str, Any]:
        return {
            "type": type_name,
            "interaction": resource_interactions,
            "searchParam": get_search_params(type_name),
            "versioning": "versioned",
            "readHistory": True,
            "updateCreate": False,
            "conditionalCreate": False,
            "conditionalRead": "not-supported",
            "conditionalUpdate": False,
            "conditionalDelete": "not-supported"
        }
    
    capability = {
        "resourceType": "CapabilityStatement",
        "status": "active",
        "date": now,
        "publisher": "FHIR-MCP Project",
        "kind": "instance",
        "implementation": {
            "description": "FHIR Model Context Protocol (MCP) Server with R4B Support",
            "url": "http://localhost:8000"  # TODO: Configure from env
        },
        "fhirVersion": "4.3.0",  # R4B
        "format": [
            "application/fhir+json",
            "application/fhir+xml"
        ],
        "rest": [{
            "mode": "server",
            "security": {
                "cors": True,
                "service": [{
                    "coding": [{
                        "system": "http://terminology.hl7.org/CodeSystem/restful-security-service",
                        "code": "OAuth",
                        "display": "OAuth"
                    }],
                    "text": "OAuth2 with Keycloak JWT"
                }],
                "description": "OAuth2 authentication via Keycloak with JWT tokens"
            },
            "resource": [make_resource(r) for r in SUPPORTED_RESOURCES],
            "interaction": [
                {"code": "transaction"},
                {"code": "batch"},
                {"code": "search-system"},
                {"code": "history-system"}
            ],
            "operation": [
                {
                    "name": "bulk-export",
                    "definition": "http://hl7.org/fhir/uv/bulkdata/OperationDefinition/export"
                },
                {
                    "name": "everything",
                    "definition": "http://hl7.org/fhir/OperationDefinition/Patient-everything"
                }
            ]
        }]
    }
    
    return capability

def get_search_params(resource_type: str) -> List[Dict[str, Any]]:
    """Get supported search parameters for a resource type"""
    common_params = [
        {
            "name": "_id",
            "type": "token",
            "documentation": "Resource identifier"
        },
        {
            "name": "_lastUpdated",
            "type": "date",
            "documentation": "When the resource version was last updated"
        }
    ]
    
    resource_params = {
        "Patient": [
            {"name": "name", "type": "string", "documentation": "Patient name"},
            {"name": "identifier", "type": "token", "documentation": "Patient identifier"},
            {"name": "birthdate", "type": "date", "documentation": "Patient birth date"},
            {"name": "gender", "type": "token", "documentation": "Patient gender"}
        ],
        "Practitioner": [
            {"name": "name", "type": "string", "documentation": "Practitioner name"},
            {"name": "identifier", "type": "token", "documentation": "Practitioner identifier"},
            {"name": "specialty", "type": "token", "documentation": "Practitioner specialty"}
        ],
        "Organization": [
            {"name": "name", "type": "string", "documentation": "Organization name"},
            {"name": "identifier", "type": "token", "documentation": "Organization identifier"},
            {"name": "type", "type": "token", "documentation": "Organization type"}
        ],
        "Observation": [
            {"name": "patient", "type": "reference", "documentation": "The subject of the observation"},
            {"name": "code", "type": "token", "documentation": "The code of the observation type"},
            {"name": "date", "type": "date", "documentation": "Obtained date/time"}
        ],
        "Condition": [
            {"name": "patient", "type": "reference", "documentation": "Who has the condition?"},
            {"name": "code", "type": "token", "documentation": "Code for the condition"},
            {"name": "category", "type": "token", "documentation": "The category of the condition"},
            {"name": "clinical-status", "type": "token", "documentation": "The clinical status of the condition"}
        ],
        "Encounter": [
            {"name": "patient", "type": "reference", "documentation": "The patient present at the encounter"},
            {"name": "date", "type": "date", "documentation": "A date within the period the Encounter happened"},
            {"name": "type", "type": "token", "documentation": "Specific type of encounter"},
            {"name": "status", "type": "token", "documentation": "planned | arrived | triaged | in-progress | finished | cancelled"}
        ],
        "MedicationRequest": [
            {"name": "patient", "type": "reference", "documentation": "Returns prescriptions for a specific patient"},
            {"name": "status", "type": "token", "documentation": "Status of the prescription"},
            {"name": "intent", "type": "token", "documentation": "Returns prescriptions with a specific intent"},
            {"name": "medication", "type": "reference", "documentation": "Return prescriptions for a specific medication"}
        ],
        "Composition": [
            {"name": "patient", "type": "reference", "documentation": "Who and/or what the composition is about"},
            {"name": "subject", "type": "reference", "documentation": "Who and/or what the composition is about"},
            {"name": "type", "type": "token", "documentation": "Kind of composition (LOINC if possible)"},
            {"name": "date", "type": "date", "documentation": "Composition editing time"},
            {"name": "author", "type": "reference", "documentation": "Who and/or what authored the composition"},
            {"name": "title", "type": "string", "documentation": "Human readable label for the composition"},
            {"name": "status", "type": "token", "documentation": "preliminary | final | amended | entered-in-error"}
        ],
        "MedicationDispense": [
            {"name": "patient", "type": "reference", "documentation": "The identity of a patient to list dispenses for"},
            {"name": "subject", "type": "reference", "documentation": "The identity of a patient to list dispenses for"},
            {"name": "medication", "type": "reference", "documentation": "Returns dispenses of this medicine code"},
            {"name": "code", "type": "token", "documentation": "Returns dispenses of this medicine code"},
            {"name": "prescription", "type": "reference", "documentation": "The identity of a prescription to list dispenses from"},
            {"name": "status", "type": "token", "documentation": "preparation | in-progress | on-hold | completed | cancelled"},
            {"name": "type", "type": "token", "documentation": "Returns dispenses of a specific type"}
        ],
        "MedicationStatement": [
            {"name": "patient", "type": "reference", "documentation": "Returns statements for a specific patient"},
            {"name": "subject", "type": "reference", "documentation": "The identity of a patient, animal or group to list statements for"},
            {"name": "medication", "type": "reference", "documentation": "Return statements of this medication code"},
            {"name": "code", "type": "token", "documentation": "Return statements of this medication code"},
            {"name": "status", "type": "token", "documentation": "active | completed | entered-in-error | intended | stopped"},
            {"name": "effective", "type": "date", "documentation": "Date when patient was taking (or not taking) the medication"}
        ],
        "EvidenceReport": [
            {"name": "url", "type": "uri", "documentation": "The uri that identifies the evidence report"},
            {"name": "identifier", "type": "token", "documentation": "External identifier for the evidence report"},
            {"name": "version", "type": "token", "documentation": "The business version of the evidence report"},
            {"name": "title", "type": "string", "documentation": "The human-friendly name of the evidence report"},
            {"name": "status", "type": "token", "documentation": "draft | active | retired | unknown"},
            {"name": "publisher", "type": "string", "documentation": "Name of the publisher of the evidence report"}
        ],
        "RiskAssessment": [
            {"name": "patient", "type": "reference", "documentation": "Who/what does assessment apply to?"},
            {"name": "subject", "type": "reference", "documentation": "Who/what does assessment apply to?"},
            {"name": "encounter", "type": "reference", "documentation": "Where was assessment performed?"},
            {"name": "condition", "type": "reference", "documentation": "Condition assessed"},
            {"name": "method", "type": "token", "documentation": "Evaluation mechanism"},
            {"name": "performer", "type": "reference", "documentation": "Who did assessment?"},
            {"name": "date", "type": "date", "documentation": "When was assessment made?"}
        ],
        "Invoice": [
            {"name": "account", "type": "reference", "documentation": "Account that is being balanced"},
            {"name": "date", "type": "date", "documentation": "Invoice date / posting date"},
            {"name": "identifier", "type": "token", "documentation": "Business Identifier for item"},
            {"name": "issuer", "type": "reference", "documentation": "Issuing Organization of Invoice"},
            {"name": "participant", "type": "reference", "documentation": "Individual who was involved"},
            {"name": "patient", "type": "reference", "documentation": "Recipient(s) of goods and services"},
            {"name": "recipient", "type": "reference", "documentation": "Recipient of this invoice"},
            {"name": "status", "type": "token", "documentation": "draft | issued | balanced | cancelled | entered-in-error"},
            {"name": "subject", "type": "reference", "documentation": "Recipient(s) of goods and services"}
        ],
        "ChargeItem": [
            {"name": "account", "type": "reference", "documentation": "Account to place this charge"},
            {"name": "code", "type": "token", "documentation": "A code that identifies the charge"},
            {"name": "subject", "type": "reference", "documentation": "Individual service was done for/to"},
            {"name": "patient", "type": "reference", "documentation": "Individual service was done for/to"},
            {"name": "context", "type": "reference", "documentation": "Encounter / Episode associated with event"},
            {"name": "entered-date", "type": "date", "documentation": "Date the charge item was entered"},
            {"name": "enterer", "type": "reference", "documentation": "Individual who was entering"},
            {"name": "performer-actor", "type": "reference", "documentation": "Individual who was performing"},
            {"name": "performer-function", "type": "token", "documentation": "What type of performance was done"},
            {"name": "service", "type": "reference", "documentation": "Which rendered service is being charged?"}
        ]
    }
    
    params = resource_params.get(resource_type, [])
    return common_params + params
