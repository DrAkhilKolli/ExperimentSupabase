"""Extended FHIR tool implementations for comprehensive R4B resource coverage.

This module implements tool functions for all major FHIR R4B domains:
- Imaging (ImagingStudy, Media)
- Specimen & Collection
- Device & DeviceMetric
- Immunization & Evaluation
- Genetic Resources
- Goal & Care Coordination
- Nutrition & Supply
- Research & Clinical Trials
- Communication & Messaging
- Coverage & Insurance
- Provenance & Audit
"""

from typing import Any, Dict, Optional
from ..fhir_client import fhir_get, fhir_post, fhir_put, fhir_delete


# ============================================================================
# IMAGING & MEDIA
# ============================================================================

async def create_imaging_study(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an ImagingStudy resource."""
    study_data = {
        "resourceType": "ImagingStudy",
        "status": payload.get("status", "available"),
        "modality": payload.get("modality", []),
        "subject": payload.get("subject"),
        "started": payload.get("started"),
        **{k: v for k, v in payload.items() if k not in ["status", "modality", "subject", "started"]}
    }
    response = await fhir_post("ImagingStudy", study_data)
    return {"imaging_study": response}


async def search_imaging_studies(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ImagingStudy resources."""
    query_params = {}
    if payload.get("patient_id"):
        query_params["subject"] = f"Patient/{payload['patient_id']}"
    if payload.get("modality"):
        query_params["modality"] = payload["modality"]
    if payload.get("started_after"):
        query_params["started"] = f"ge{payload['started_after']}"
    if payload.get("started_before"):
        query_params["started"] = f"le{payload['started_before']}"
    
    limit = payload.get("limit", 50)
    query_params["_count"] = limit
    
    response = await fhir_get("ImagingStudy", query_params)
    return {"imaging_studies": response.get("entry", [])}


async def create_media(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Media resource."""
    media_data = {
        "resourceType": "Media",
        "type": payload.get("type"),
        "content": payload.get("content"),
        "subject": payload.get("subject"),
    }
    response = await fhir_post("Media", media_data)
    return {"media": response}


async def search_media(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Media resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("subject_id"):
        query_params["subject"] = f"Patient/{payload['subject_id']}"
    if payload.get("type"):
        query_params["type"] = payload["type"]
    
    response = await fhir_get("Media", query_params)
    return {"media_list": response.get("entry", [])}


# ============================================================================
# SPECIMEN
# ============================================================================

async def create_specimen(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Specimen resource."""
    specimen_data = {
        "resourceType": "Specimen",
        "status": payload.get("status", "available"),
        "type": payload.get("type"),
        "subject": payload.get("subject"),
        "receivedTime": payload.get("received_time"),
        "collection": payload.get("collection"),
        "container": payload.get("container"),
        "note": [{"text": payload["note"]}] if payload.get("note") else None,
    }
    specimen_data = {k: v for k, v in specimen_data.items() if v is not None}
    response = await fhir_post("Specimen", specimen_data)
    return {"specimen": response}


async def search_specimens(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Specimen resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("subject_id"):
        query_params["subject"] = f"Patient/{payload['subject_id']}"
    if payload.get("specimen_type"):
        query_params["type"] = payload["specimen_type"]
    if payload.get("status"):
        query_params["status"] = payload["status"]
    
    response = await fhir_get("Specimen", query_params)
    return {"specimens": response.get("entry", [])}


# ============================================================================
# DEVICE & DEVICE METRIC
# ============================================================================

async def create_device(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Device resource."""
    device_data = {
        "resourceType": "Device",
        "type": payload.get("type"),
        "manufacturer": payload.get("manufacturer"),
        "modelNumber": payload.get("model_number"),
        "serialNumber": payload.get("serial_number"),
        "status": payload.get("status", "active"),
        "patient": payload.get("patient"),
    }
    device_data = {k: v for k, v in device_data.items() if v is not None}
    response = await fhir_post("Device", device_data)
    return {"device": response}


async def search_devices(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Device resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("device_type"):
        query_params["type"] = payload["device_type"]
    if payload.get("manufacturer"):
        query_params["manufacturer"] = payload["manufacturer"]
    if payload.get("patient_id"):
        query_params["patient"] = f"Patient/{payload['patient_id']}"
    if payload.get("status"):
        query_params["status"] = payload["status"]
    
    response = await fhir_get("Device", query_params)
    return {"devices": response.get("entry", [])}


async def create_device_metric(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a DeviceMetric resource."""
    metric_data = {
        "resourceType": "DeviceMetric",
        "type": payload.get("type"),
        "device": payload.get("device"),
        "operationalStatus": payload.get("operational_status"),
        "color": payload.get("color"),
    }
    metric_data = {k: v for k, v in metric_data.items() if v is not None}
    response = await fhir_post("DeviceMetric", metric_data)
    return {"device_metric": response}


async def search_device_metrics(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for DeviceMetric resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("device_id"):
        query_params["device"] = f"Device/{payload['device_id']}"
    if payload.get("metric_type"):
        query_params["type"] = payload["metric_type"]
    
    response = await fhir_get("DeviceMetric", query_params)
    return {"device_metrics": response.get("entry", [])}


# ============================================================================
# IMMUNIZATION
# ============================================================================

async def create_immunization(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an Immunization resource."""
    immun_data = {
        "resourceType": "Immunization",
        "status": payload.get("status", "completed"),
        "vaccineCode": payload.get("vaccine_code"),
        "patient": payload.get("patient"),
        "occurrenceDateTime": payload.get("occurrence_date") or payload.get("occurrence_datetime"),
        "recorded": payload.get("recorded_date"),
        "performer": payload.get("performer"),
        "location": payload.get("location"),
        "lotNumber": payload.get("lot_number"),
        "expirationDate": payload.get("expiration_date"),
        "note": [{"text": payload["note"]}] if payload.get("note") else None,
    }
    immun_data = {k: v for k, v in immun_data.items() if v is not None}
    response = await fhir_post("Immunization", immun_data)
    return {"immunization": response}


async def search_immunizations(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Immunization resources."""
    query_params = {"patient": f"Patient/{payload['patient_id']}", "_count": payload.get("limit", 50)}
    if payload.get("vaccine_code"):
        query_params["vaccine-code"] = payload["vaccine_code"]
    if payload.get("date_after"):
        query_params["date"] = f"ge{payload['date_after']}"
    if payload.get("date_before"):
        query_params["date"] = f"le{payload['date_before']}"
    
    response = await fhir_get("Immunization", query_params)
    return {"immunizations": response.get("entry", [])}


async def create_immunization_evaluation(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an ImmunizationEvaluation resource."""
    eval_data = {
        "resourceType": "ImmunizationEvaluation",
        "immunizationEvent": payload.get("immunization_event"),
        "targetDisease": payload.get("target_disease"),
        "doseStatus": payload.get("dose_status"),
        "date": payload.get("date"),
    }
    eval_data = {k: v for k, v in eval_data.items() if v is not None}
    response = await fhir_post("ImmunizationEvaluation", eval_data)
    return {"immunization_evaluation": response}


# ============================================================================
# GOAL
# ============================================================================

async def create_goal(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Goal resource."""
    goal_data = {
        "resourceType": "Goal",
        "lifecycleStatus": payload.get("lifecycle_status", "proposed"),
        "description": payload.get("description"),
        "subject": payload.get("subject"),
        "startDate": payload.get("start_date"),
        "target": payload.get("target"),
        "priority": payload.get("priority"),
        "note": [{"text": payload["note"]}] if payload.get("note") else None,
    }
    goal_data = {k: v for k, v in goal_data.items() if v is not None}
    response = await fhir_post("Goal", goal_data)
    return {"goal": response}


async def search_goals(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Goal resources."""
    query_params = {"subject": f"Patient/{payload['patient_id']}", "_count": payload.get("limit", 50)}
    if payload.get("status"):
        query_params["lifecycle-status"] = payload["status"]
    
    response = await fhir_get("Goal", query_params)
    return {"goals": response.get("entry", [])}


# ============================================================================
# NUTRITION ORDER
# ============================================================================

async def create_nutrition_order(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a NutritionOrder resource."""
    order_data = {
        "resourceType": "NutritionOrder",
        "status": payload.get("status", "proposed"),
        "intent": payload.get("intent", "order"),
        "patient": payload.get("patient"),
        "encounter": payload.get("encounter"),
        "orderedDate": payload.get("ordered_date"),
        "orderer": payload.get("orderer"),
        "allergyIntolerance": payload.get("allergy_intolerance"),
        "foodPreferenceModifier": payload.get("food_preference_modifier"),
        "excludeFoodModifier": payload.get("exclude_food_modifier"),
        "oralDiet": payload.get("oral_diet"),
        "supplement": payload.get("supplement"),
        "enteralFormula": payload.get("enteral_formula"),
        "note": [{"text": payload["note"]}] if payload.get("note") else None,
    }
    order_data = {k: v for k, v in order_data.items() if v is not None}
    response = await fhir_post("NutritionOrder", order_data)
    return {"nutrition_order": response}


async def search_nutrition_orders(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for NutritionOrder resources."""
    query_params = {"patient": f"Patient/{payload['patient_id']}", "_count": payload.get("limit", 50)}
    if payload.get("status"):
        query_params["status"] = payload["status"]
    if payload.get("encounter_id"):
        query_params["encounter"] = f"Encounter/{payload['encounter_id']}"
    
    response = await fhir_get("NutritionOrder", query_params)
    return {"nutrition_orders": response.get("entry", [])}


# ============================================================================
# SUPPLY REQUEST & DEVICE REQUEST
# ============================================================================

async def create_supply_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a SupplyRequest resource."""
    request_data = {
        "resourceType": "SupplyRequest",
        "status": payload.get("status", "draft"),
        "item": payload.get("item"),
        "quantity": payload.get("quantity"),
        "priority": payload.get("priority"),
        "reasonCode": payload.get("reason_code"),
        "requester": payload.get("requester"),
    }
    request_data = {k: v for k, v in request_data.items() if v is not None}
    response = await fhir_post("SupplyRequest", request_data)
    return {"supply_request": response}


async def create_device_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a DeviceRequest resource."""
    request_data = {
        "resourceType": "DeviceRequest",
        "status": payload.get("status", "draft"),
        "intent": payload.get("intent", "order"),
        "codeReference": payload.get("code_reference"),
        "subject": payload.get("subject"),
        "encounter": payload.get("encounter"),
        "authoredOn": payload.get("authored_on"),
        "requester": payload.get("requester"),
    }
    request_data = {k: v for k, v in request_data.items() if v is not None}
    response = await fhir_post("DeviceRequest", request_data)
    return {"device_request": response}


# ============================================================================
# MOLECULAR SEQUENCE (Genetic)
# ============================================================================

async def create_molecular_sequence(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a MolecularSequence resource."""
    seq_data = {
        "resourceType": "MolecularSequence",
        "type": payload.get("sequence_type"),
        "patient": payload.get("patient"),
        "specimen": payload.get("specimen"),
        "device": payload.get("device"),
        "performer": payload.get("performer"),
        "quantity": payload.get("quantity"),
        "referenceSeq": payload.get("reference_seq"),
        "variant": payload.get("variant"),
    }
    seq_data = {k: v for k, v in seq_data.items() if v is not None}
    response = await fhir_post("MolecularSequence", seq_data)
    return {"molecular_sequence": response}


async def search_molecular_sequences(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for MolecularSequence resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("patient_id"):
        query_params["patient"] = f"Patient/{payload['patient_id']}"
    if payload.get("specimen_id"):
        query_params["specimen"] = f"Specimen/{payload['specimen_id']}"
    if payload.get("sequence_type"):
        query_params["type"] = payload["sequence_type"]
    
    response = await fhir_get("MolecularSequence", query_params)
    return {"molecular_sequences": response.get("entry", [])}


# ============================================================================
# RESEARCH SUBJECT
# ============================================================================

async def create_research_subject(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a ResearchSubject resource."""
    subject_data = {
        "resourceType": "ResearchSubject",
        "status": payload.get("status", "candidate"),
        "study": payload.get("study"),
        "individual": payload.get("individual"),
        "assignedArm": payload.get("assigned_arm"),
        "consent": payload.get("consent"),
    }
    subject_data = {k: v for k, v in subject_data.items() if v is not None}
    response = await fhir_post("ResearchSubject", subject_data)
    return {"research_subject": response}


async def search_research_subjects(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for ResearchSubject resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("individual_id"):
        query_params["individual"] = f"Patient/{payload['individual_id']}"
    if payload.get("study_id"):
        query_params["study"] = f"ResearchStudy/{payload['study_id']}"
    
    response = await fhir_get("ResearchSubject", query_params)
    return {"research_subjects": response.get("entry", [])}


# ============================================================================
# COMMUNICATION
# ============================================================================

async def create_communication(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Communication resource."""
    comm_data = {
        "resourceType": "Communication",
        "status": payload.get("status", "preparation"),
        "category": payload.get("category"),
        "subject": payload.get("subject"),
        "recipient": payload.get("recipient"),
        "sender": payload.get("sender"),
        "sent": payload.get("sent"),
        "received": payload.get("received"),
        "payload": payload.get("payload"),
        "note": [{"text": payload["note"]}] if payload.get("note") else None,
    }
    comm_data = {k: v for k, v in comm_data.items() if v is not None}
    response = await fhir_post("Communication", comm_data)
    return {"communication": response}


async def search_communications(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Communication resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("subject_id"):
        query_params["subject"] = f"Patient/{payload['subject_id']}"
    if payload.get("status"):
        query_params["status"] = payload["status"]
    if payload.get("sender_id"):
        query_params["sender"] = f"Practitioner/{payload['sender_id']}"
    
    response = await fhir_get("Communication", query_params)
    return {"communications": response.get("entry", [])}


async def create_communication_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a CommunicationRequest resource."""
    req_data = {
        "resourceType": "CommunicationRequest",
        "status": payload.get("status", "draft"),
        "intent": payload.get("intent", "proposal"),
        "subject": payload.get("subject"),
        "recipient": payload.get("recipient"),
        "requester": payload.get("requester"),
        "note": [{"text": payload["note"]}] if payload.get("note") else None,
    }
    req_data = {k: v for k, v in req_data.items() if v is not None}
    response = await fhir_post("CommunicationRequest", req_data)
    return {"communication_request": response}


# ============================================================================
# COVERAGE & INSURANCE
# ============================================================================

async def create_coverage(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Coverage resource."""
    cov_data = {
        "resourceType": "Coverage",
        "status": payload.get("status", "active"),
        "type": payload.get("type"),
        "subscriber": payload.get("subscriber"),
        "dependent": payload.get("dependent"),
        "relationship": payload.get("relationship"),
        "period": payload.get("period"),
        "payor": payload.get("payor"),
        "class": payload.get("class_field"),
        "order": payload.get("order"),
        "network": payload.get("network"),
        "costToBeneficiary": payload.get("costs"),
    }
    cov_data = {k: v for k, v in cov_data.items() if v is not None}
    response = await fhir_post("Coverage", cov_data)
    return {"coverage": response}


async def search_coverages(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Coverage resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("subscriber_id"):
        query_params["subscriber"] = f"Patient/{payload['subscriber_id']}"
    if payload.get("payor_id"):
        query_params["payor"] = f"Organization/{payload['payor_id']}"
    if payload.get("status"):
        query_params["status"] = payload["status"]
    
    response = await fhir_get("Coverage", query_params)
    return {"coverages": response.get("entry", [])}


# ============================================================================
# INSURANCE PLAN
# ============================================================================

async def create_insurance_plan(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an InsurancePlan resource."""
    plan_data = {
        "resourceType": "InsurancePlan",
        "status": payload.get("status", "draft"),
        "type": payload.get("type"),
        "name": payload.get("name"),
        "ownedBy": payload.get("owned_by"),
        "administeredBy": payload.get("administered_by"),
        "coverageArea": payload.get("coverage_area"),
        "contact": payload.get("contact"),
        "endpoint": payload.get("endpoint"),
        "network": payload.get("network"),
        "coverage": payload.get("coverage"),
        "plan": payload.get("plan"),
    }
    plan_data = {k: v for k, v in plan_data.items() if v is not None}
    response = await fhir_post("InsurancePlan", plan_data)
    return {"insurance_plan": response}


# ============================================================================
# SUBSCRIPTION
# ============================================================================

async def create_subscription(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Subscription resource."""
    sub_data = {
        "resourceType": "Subscription",
        "status": payload.get("status", "requested"),
        "end": payload.get("end"),
        "reason": payload.get("reason"),
        "criteria": payload.get("criteria"),
        "error": payload.get("error"),
        "channel": payload.get("channel"),
        "header": payload.get("header"),
    }
    sub_data = {k: v for k, v in sub_data.items() if v is not None}
    response = await fhir_post("Subscription", sub_data)
    return {"subscription": response}


async def search_subscriptions(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Subscription resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("status"):
        query_params["status"] = payload["status"]
    if payload.get("url"):
        query_params["url"] = payload["url"]
    
    response = await fhir_get("Subscription", query_params)
    return {"subscriptions": response.get("entry", [])}


# ============================================================================
# PROVENANCE & AUDIT
# ============================================================================

async def create_provenance(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a Provenance resource."""
    prov_data = {
        "resourceType": "Provenance",
        "target": payload.get("target"),
        "occurred": payload.get("occurred"),
        "recorded": payload.get("recorded"),
        "reason": payload.get("reason"),
        "activity": payload.get("activity"),
        "agent": payload.get("agent"),
        "entity": payload.get("entity"),
        "signature": payload.get("signature"),
    }
    prov_data = {k: v for k, v in prov_data.items() if v is not None}
    response = await fhir_post("Provenance", prov_data)
    return {"provenance": response}


async def search_provenances(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Provenance resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("target_id"):
        query_params["target"] = payload["target_id"]
    if payload.get("agent_id"):
        query_params["agent"] = f"Practitioner/{payload['agent_id']}"
    if payload.get("activity_code"):
        query_params["activity"] = payload["activity_code"]
    
    response = await fhir_get("Provenance", query_params)
    return {"provenances": response.get("entry", [])}


async def create_audit_event(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create an AuditEvent resource."""
    audit_data = {
        "resourceType": "AuditEvent",
        "type": payload.get("type"),
        "subtype": payload.get("subtype"),
        "action": payload.get("action"),
        "recorded": payload.get("recorded"),
        "outcome": payload.get("outcome"),
        "outcomeDesc": payload.get("outcome_desc"),
        "purposeOfUse": payload.get("purpose_of_use"),
        "agent": payload.get("agent"),
        "source": payload.get("source"),
        "entity": payload.get("entity"),
    }
    audit_data = {k: v for k, v in audit_data.items() if v is not None}
    response = await fhir_post("AuditEvent", audit_data)
    return {"audit_event": response}


async def search_audit_events(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for AuditEvent resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("entity_id"):
        query_params["entity"] = payload["entity_id"]
    if payload.get("agent_id"):
        query_params["agent"] = f"Practitioner/{payload['agent_id']}"
    if payload.get("action"):
        query_params["action"] = payload["action"]
    if payload.get("outcome"):
        query_params["outcome"] = payload["outcome"]
    
    response = await fhir_get("AuditEvent", query_params)
    return {"audit_events": response.get("entry", [])}


# ============================================================================
# HEALTHCARE SERVICE
# ============================================================================

async def create_healthcare_service(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a HealthcareService resource."""
    service_data = {
        "resourceType": "HealthcareService",
        "active": payload.get("active", True),
        "providedBy": payload.get("provided_by"),
        "category": payload.get("category"),
        "type": payload.get("type"),
        "specialty": payload.get("specialty"),
        "location": payload.get("location"),
        "name": payload.get("name"),
        "comment": payload.get("comment"),
    }
    service_data = {k: v for k, v in service_data.items() if v is not None}
    response = await fhir_post("HealthcareService", service_data)
    return {"healthcare_service": response}


async def search_healthcare_services(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for HealthcareService resources."""
    query_params = {"_count": payload.get("limit", 50)}
    if payload.get("organization_id"):
        query_params["organization"] = f"Organization/{payload['organization_id']}"
    if payload.get("service_type"):
        query_params["service-type"] = payload["service_type"]
    
    response = await fhir_get("HealthcareService", query_params)
    return {"healthcare_services": response.get("entry", [])}
