"""
FHIR Constants and Enumerations.
This module contains common FHIR constants, code systems, and value sets.
"""

from enum import Enum, StrEnum, auto


class ResourceType(str, Enum):
    """FHIR Resource Types"""
    # Administrative Resources
    PATIENT = "Patient"
    PRACTITIONER = "Practitioner"
    PRACTITIONER_ROLE = "PractitionerRole"
    ORGANIZATION = "Organization"
    HEALTHCARE_SERVICE = "HealthcareService"
    LOCATION = "Location"
    ENDPOINT = "Endpoint"
    RELATED_PERSON = "RelatedPerson"
    GROUP = "Group"
    PERSON = "Person"
    
    # Scheduling Resources
    SCHEDULE = "Schedule"
    SLOT = "Slot"
    APPOINTMENT = "Appointment"
    APPOINTMENT_RESPONSE = "AppointmentResponse"
    
    # Clinical Resources
    OBSERVATION = "Observation"
    DIAGNOSTIC_REPORT = "DiagnosticReport"
    CONDITION = "Condition"
    PROCEDURE = "Procedure"
    CARE_PLAN = "CarePlan"
    CARE_TEAM = "CareTeam"
    GOAL = "Goal"
    SERVICE_REQUEST = "ServiceRequest"
    NUTRITION_ORDER = "NutritionOrder"
    VISION_PRESCRIPTION = "VisionPrescription"
    RISK_ASSESSMENT = "RiskAssessment"
    CLINICAL_IMPRESSION = "ClinicalImpression"
    DETECTED_ISSUE = "DetectedIssue"
    
    # Allergy/Intolerance
    ALLERGY_INTOLERANCE = "AllergyIntolerance"
    
    # Medication Resources
    MEDICATION = "Medication"
    MEDICATION_REQUEST = "MedicationRequest"
    MEDICATION_ADMINISTRATION = "MedicationAdministration"
    MEDICATION_DISPENSE = "MedicationDispense"
    MEDICATION_STATEMENT = "MedicationStatement"
    MEDICATION_KNOWLEDGE = "MedicationKnowledge"
    
    # Immunization Resources
    IMMUNIZATION = "Immunization"
    IMMUNIZATION_EVALUATION = "ImmunizationEvaluation"
    IMMUNIZATION_RECOMMENDATION = "ImmunizationRecommendation"
    
    # Device Resources
    DEVICE = "Device"
    DEVICE_REQUEST = "DeviceRequest"
    DEVICE_USE_STATEMENT = "DeviceUseStatement"
    DEVICE_DEFINITION = "DeviceDefinition"
    
    # Document Resources
    DOCUMENT_REFERENCE = "DocumentReference"
    DOCUMENT_MANIFEST = "DocumentManifest"
    COMPOSITION = "Composition"
    
    # Questionnaire Resources
    QUESTIONNAIRE = "Questionnaire"
    QUESTIONNAIRE_RESPONSE = "QuestionnaireResponse"
    
    # Workflow Resources
    TASK = "Task"
    COMMUNICATION = "Communication"
    COMMUNICATION_REQUEST = "CommunicationRequest"
    
    # Research Resources
    RESEARCH_STUDY = "ResearchStudy"
    RESEARCH_SUBJECT = "ResearchSubject"
    EVIDENCE = "Evidence"
    EVIDENCE_VARIABLE = "EvidenceVariable"
    EVIDENCE_REPORT = "EvidenceReport"
    
    # Financial Resources
    COVERAGE = "Coverage"
    CLAIM = "Claim"
    CLAIM_RESPONSE = "ClaimResponse"
    PAYMENT_NOTICE = "PaymentNotice"
    PAYMENT_RECONCILIATION = "PaymentReconciliation"
    ACCOUNT = "Account"
    INVOICE = "Invoice"
    CONTRACT = "Contract"
    INSURANCE_PLAN = "InsurancePlan"
    
    # Security Resources
    CONSENT = "Consent"
    PROVENANCE = "Provenance"
    AUDIT_EVENT = "AuditEvent"
    
    # Foundation Resources
    BINARY = "Binary"
    BUNDLE = "Bundle"
    BASIC = "Basic"
    OPERATION_OUTCOME = "OperationOutcome"
    PARAMETERS = "Parameters"
    SUBSCRIPTION = "Subscription"
    CAPABILITY_STATEMENT = "CapabilityStatement"
    VALUE_SET = "ValueSet"
    CODE_SYSTEM = "CodeSystem"
    STRUCTURE_DEFINITION = "StructureDefinition"
    IMPLEMENTATION_GUIDE = "ImplementationGuide"
    SEARCH_PARAMETER = "SearchParameter"
    TERMINOLOGY_CAPABILITIES = "TerminologyCapabilities"
    MESSAGE_DEFINITION = "MessageDefinition"
    OPERATION_DEFINITION = "OperationDefinition"
    COMPARTMENT_DEFINITION = "CompartmentDefinition"


class FHIRStatus(StrEnum):
    """Common FHIR Resource Status Values"""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    INACTIVE = "inactive"
    ENTERED_IN_ERROR = "entered-in-error"


class FHIREncounterStatus(StrEnum):
    """FHIR Encounter Status Values"""
    PLANNED = "planned"
    ARRIVED = "arrived"
    IN_PROGRESS = "in-progress"
    ONLEAVE = "onleave"
    FINISHED = "finished"
    CANCELLED = "cancelled"


class FHIRIntent(StrEnum):
    """FHIR Resource Intent Values"""
    PROPOSAL = "proposal"
    PLAN = "plan"
    ORDER = "order"
    ORIGINAL_ORDER = "original-order"
    REFLEX_ORDER = "reflex-order"
    INSTANCE_ORDER = "instance-order"
    OPTION = "option"
    PRACTITIONER = "Practitioner"
    ORGANIZATION = "Organization"
    LOCATION = "Location"
    OBSERVATION = "Observation"
    CONDITION = "Condition"
    PROCEDURE = "Procedure"
    MEDICATION = "Medication"
    MEDICATIONREQUEST = "MedicationRequest"
    IMMUNIZATION = "Immunization"
    APPOINTMENT = "Appointment"
    SCHEDULE = "Schedule"
    SLOT = "Slot"
    GROUP = "Group"
    PERSON = "Person"
    ENDPOINT = "Endpoint"
    IMAGINGSTUDY = "ImagingStudy"
    MEDIA = "Media"
    SPECIMEN = "Specimen"
    # Add other resource types...

class FHIRVersion(str, Enum):
    """FHIR Version Strings"""
    DSTU2 = "DSTU2"
    STU3 = "STU3"
    R4 = "R4"
    R4B = "R4B"
    R5 = "R5"

class AdministrativeGender(str, Enum):
    """Administrative Gender"""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    UNKNOWN = "unknown"


class ResourceStatus(str, Enum):
    """Resource Status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ENTERED_IN_ERROR = "entered-in-error"
    DRAFT = "draft"
    RETIRED = "retired"
    UNKNOWN = "unknown"


class IdentifierUse(str, Enum):
    """Identifier Use"""
    USUAL = "usual"
    OFFICIAL = "official"
    TEMP = "temp"
    SECONDARY = "secondary"


class ContactPointSystem(str, Enum):
    """Contact Point System"""
    PHONE = "phone"
    FAX = "fax"
    EMAIL = "email"
    PAGER = "pager"
    URL = "url"
    SMS = "sms"
    OTHER = "other"


class AddressUse(str, Enum):
    """Address Use"""
    HOME = "home"
    WORK = "work"
    TEMP = "temp"
    OLD = "old"
    BILLING = "billing"


class AddressType(str, Enum):
    """Address Type"""
    POSTAL = "postal"
    PHYSICAL = "physical"
    BOTH = "both"


class ContactPointUse(str, Enum):
    """Contact Point Use"""
    HOME = "home"
    WORK = "work"
    TEMP = "temp"
    OLD = "old"
    MOBILE = "mobile"

class NameUse(str, Enum):
    """Name Use"""
    USUAL = "usual"
    OFFICIAL = "official"
    TEMP = "temp"
    NICKNAME = "nickname"
    ANONYMOUS = "anonymous"
    OLD = "old"
    MAIDEN = "maiden"


class DaysOfWeek(str, Enum):
    """Days of Week"""
    MON = "mon"
    TUE = "tue"
    WED = "wed"
    THU = "thu"
    FRI = "fri"
    SAT = "sat"
    SUN = "sun"


# Common Code Systems and Units
SNOMED_CT = "http://snomed.info/sct"
LOINC = "http://loinc.org"
RXNORM = "http://www.nlm.nih.gov/research/umls/rxnorm"
ICD10 = "http://hl7.org/fhir/sid/icd-10"
CVX = "http://hl7.org/fhir/sid/cvx"
UCUM = "http://unitsofmeasure.org"


class HTTPMethod(str, Enum):
    """HTTP Methods for FHIR Operations"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"


class SearchParam(str, Enum):
    """Common FHIR Search Parameter Types"""
    NUMBER = "number"
    DATE = "date"
    STRING = "string"
    TOKEN = "token"
    REFERENCE = "reference"
    COMPOSITE = "composite"
    QUANTITY = "quantity"
    URI = "uri"
    SPECIAL = "special"
