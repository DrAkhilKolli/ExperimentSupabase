"""FHIR R4B Resource Type Enumerations and Constants."""
from enum import StrEnum
from typing import List

class FHIRResourceType(StrEnum):
    """FHIR R4B Resource Types"""
    # Administrative Resources
    PATIENT = "Patient"
    PRACTITIONER = "Practitioner"
    PRACTITIONER_ROLE = "PractitionerRole"
    ORGANIZATION = "Organization"
    LOCATION = "Location"
    HEALTHCARE_SERVICE = "HealthcareService"
    
    # Clinical Resources
    CONDITION = "Condition"
    OBSERVATION = "Observation"
    PROCEDURE = "Procedure"
    ENCOUNTER = "Encounter"
    DIAGNOSTIC_REPORT = "DiagnosticReport"
    IMAGING_STUDY = "ImagingStudy"
    CARE_PLAN = "CarePlan"
    GOAL = "Goal"
    
    # Medication Resources
    MEDICATION = "Medication"
    MEDICATION_REQUEST = "MedicationRequest"
    MEDICATION_ADMINISTRATION = "MedicationAdministration"
    MEDICATION_DISPENSE = "MedicationDispense"
    MEDICATION_STATEMENT = "MedicationStatement"
    
    # Order Resources
    SERVICE_REQUEST = "ServiceRequest"
    NUTRITION_ORDER = "NutritionOrder"
    DEVICE_REQUEST = "DeviceRequest"
    
    # Workflow Resources
    TASK = "Task"
    APPOINTMENT = "Appointment"
    APPOINTMENT_RESPONSE = "AppointmentResponse"
    SCHEDULE = "Schedule"
    SLOT = "Slot"
    
    # Financial Resources
    CLAIM = "Claim"
    EXPLANATION_OF_BENEFIT = "ExplanationOfBenefit"
    COVERAGE = "Coverage"
    CHARGE_ITEM = "ChargeItem"
    INVOICE = "Invoice"
    PAYMENT_NOTICE = "PaymentNotice"
    
    # Document Resources
    DOCUMENT_REFERENCE = "DocumentReference"
    COMPOSITION = "Composition"
    
    # Device/Supply Resources
    DEVICE = "Device"
    DEVICE_METRIC = "DeviceMetric"
    SUPPLY_DELIVERY = "SupplyDelivery"
    
    # Research/Evidence Resources
    RESEARCH_STUDY = "ResearchStudy"
    RESEARCH_SUBJECT = "ResearchSubject"
    EVIDENCE = "Evidence"
    
    # Security/Privacy Resources
    CONSENT = "Consent"
    PROVENANCE = "Provenance"
    AUDIT_EVENT = "AuditEvent"
    
    # Definition Resources
    ACTIVITY_DEFINITION = "ActivityDefinition"
    PLAN_DEFINITION = "PlanDefinition"
    QUESTIONNAIRE = "Questionnaire"
    VALUE_SET = "ValueSet"

# Group resources by category for better organization
ADMIN_RESOURCES: List[str] = [
    FHIRResourceType.PATIENT,
    FHIRResourceType.PRACTITIONER,
    FHIRResourceType.PRACTITIONER_ROLE,
    FHIRResourceType.ORGANIZATION,
    FHIRResourceType.LOCATION,
    FHIRResourceType.HEALTHCARE_SERVICE
]

CLINICAL_RESOURCES: List[str] = [
    FHIRResourceType.CONDITION,
    FHIRResourceType.OBSERVATION,
    FHIRResourceType.PROCEDURE,
    FHIRResourceType.ENCOUNTER,
    FHIRResourceType.DIAGNOSTIC_REPORT,
    FHIRResourceType.IMAGING_STUDY,
    FHIRResourceType.CARE_PLAN,
    FHIRResourceType.GOAL
]

MEDICATION_RESOURCES: List[str] = [
    FHIRResourceType.MEDICATION,
    FHIRResourceType.MEDICATION_REQUEST,
    FHIRResourceType.MEDICATION_ADMINISTRATION,
    FHIRResourceType.MEDICATION_DISPENSE,
    FHIRResourceType.MEDICATION_STATEMENT
]

ORDER_RESOURCES: List[str] = [
    FHIRResourceType.SERVICE_REQUEST,
    FHIRResourceType.NUTRITION_ORDER,
    FHIRResourceType.DEVICE_REQUEST
]

WORKFLOW_RESOURCES: List[str] = [
    FHIRResourceType.TASK,
    FHIRResourceType.APPOINTMENT,
    FHIRResourceType.APPOINTMENT_RESPONSE,
    FHIRResourceType.SCHEDULE,
    FHIRResourceType.SLOT
]

FINANCIAL_RESOURCES: List[str] = [
    FHIRResourceType.CLAIM,
    FHIRResourceType.EXPLANATION_OF_BENEFIT,
    FHIRResourceType.COVERAGE,
    FHIRResourceType.CHARGE_ITEM,
    FHIRResourceType.INVOICE,
    FHIRResourceType.PAYMENT_NOTICE
]

DOCUMENT_RESOURCES: List[str] = [
    FHIRResourceType.DOCUMENT_REFERENCE,
    FHIRResourceType.COMPOSITION
]

DEVICE_RESOURCES: List[str] = [
    FHIRResourceType.DEVICE,
    FHIRResourceType.DEVICE_METRIC,
    FHIRResourceType.SUPPLY_DELIVERY
]

RESEARCH_RESOURCES: List[str] = [
    FHIRResourceType.RESEARCH_STUDY,
    FHIRResourceType.RESEARCH_SUBJECT,
    FHIRResourceType.EVIDENCE
]

SECURITY_RESOURCES: List[str] = [
    FHIRResourceType.CONSENT,
    FHIRResourceType.PROVENANCE,
    FHIRResourceType.AUDIT_EVENT
]

DEFINITION_RESOURCES: List[str] = [
    FHIRResourceType.ACTIVITY_DEFINITION,
    FHIRResourceType.PLAN_DEFINITION,
    FHIRResourceType.QUESTIONNAIRE,
    FHIRResourceType.VALUE_SET
]