"""
GraphQL Subscriptions for Real-Time FHIR Resource Updates.

This module provides WebSocket-based subscriptions for:
- Resource creation events
- Resource update events
- Resource deletion events
- Resource search notifications
- Custom FHIR events (e.g., patient admission, medication changes)

Features:
- Real-time updates via WebSockets
- Resource type filtering
- Event filtering (create/update/delete)
- Patient-specific subscriptions
- Encounter-based subscriptions
- Custom event channels
"""

from __future__ import annotations

import strawberry
import asyncio
from typing import Optional, List, Dict, Any, AsyncGenerator
from datetime import datetime
from strawberry.types import Info
from enum import Enum

from .fhir_client import FHIRClient
from .error_handling import FHIROperationError
from .graphql_scalars import JSON

# Import these at runtime to avoid issues
def _import_schema_types():
    """Lazy import of schema types to avoid circular dependency."""
    from .graphql_schema import (
        Patient, Practitioner, Organization, Observation, Condition,
        MedicationRequest, Encounter, AllergyIntolerance,
        parse_resource_to_type
    )
    return {
        'Patient': Patient,
        'Practitioner': Practitioner,
        'Organization': Organization,
        'Observation': Observation,
        'Condition': Condition,
        'MedicationRequest': MedicationRequest,
        'Encounter': Encounter,
        'AllergyIntolerance': AllergyIntolerance,
        'parse_resource_to_type': parse_resource_to_type
    }

# Cache the imports
_schema_types_cache = None

def _get_schema_types():
    """Get cached schema types."""
    global _schema_types_cache
    if _schema_types_cache is None:
        _schema_types_cache = _import_schema_types()
    return _schema_types_cache


# Helper to import from graphql_schema at runtime (avoid circular import)
def _get_parse_function():
    """Get parse_resource_to_type function from graphql_schema."""
    return _get_schema_types()['parse_resource_to_type']


# === Event Types ===

@strawberry.enum
class ResourceEventType(Enum):
    """Types of resource events."""
    CREATED = "created"
    UPDATED = "updated"
    DELETED = "deleted"
    ALL = "all"


@strawberry.enum
class SubscriptionChannel(Enum):
    """Subscription channels for different event types."""
    PATIENT_EVENTS = "patient_events"
    ENCOUNTER_EVENTS = "encounter_events"
    OBSERVATION_EVENTS = "observation_events"
    MEDICATION_EVENTS = "medication_events"
    CONDITION_EVENTS = "condition_events"
    ALLERGY_EVENTS = "allergy_events"
    ALL_RESOURCES = "all_resources"
    CUSTOM = "custom"


# === Subscription Response Types ===

@strawberry.type
class ResourceEvent:
    """Represents a resource event (create/update/delete)."""
    eventType: ResourceEventType
    resourceType: str
    resourceId: str
    resource: Optional[JSON] = None
    timestamp: str
    userId: Optional[str] = None
    metadata: Optional[JSON] = None


@strawberry.type
class PatientEvent:
    """Patient-specific event."""
    eventType: ResourceEventType
    patient: Optional[JSON] = None  # Use JSON to avoid circular import
    patientId: str
    timestamp: str
    eventData: Optional[JSON] = None


@strawberry.type
class EncounterEvent:
    """Encounter-specific event."""
    eventType: ResourceEventType
    encounter: Optional[JSON] = None  # Use JSON
    encounterId: str
    patientId: Optional[str] = None
    timestamp: str
    eventData: Optional[JSON] = None


@strawberry.type
class ObservationEvent:
    """Observation-specific event."""
    eventType: ResourceEventType
    observation: Optional[JSON] = None  # Use JSON
    observationId: str
    patientId: Optional[str] = None
    timestamp: str
    critical: bool = False
    eventData: Optional[JSON] = None


@strawberry.type
class MedicationEvent:
    """Medication-specific event."""
    eventType: ResourceEventType
    medication: Optional[JSON] = None  # Use JSON
    medicationId: str
    patientId: Optional[str] = None
    timestamp: str
    status: Optional[str] = None
    eventData: Optional[JSON] = None


@strawberry.type
class NotificationEvent:
    """Generic notification event."""
    eventType: str
    title: str
    message: str
    severity: str  # "info", "warning", "error", "critical"
    resourceType: Optional[str] = None
    resourceId: Optional[str] = None
    timestamp: str
    data: Optional[JSON] = None


# === Event Broker (In-Memory) ===

class EventBroker:
    """
    In-memory event broker for pub/sub pattern.
    For production, use Redis, RabbitMQ, or Kafka.
    """
    
    def __init__(self):
        self._subscribers: Dict[str, List[asyncio.Queue]] = {}
        self._lock = asyncio.Lock()
    
    async def subscribe(self, channel: str) -> asyncio.Queue:
        """Subscribe to a channel."""
        async with self._lock:
            queue = asyncio.Queue(maxsize=100)
            if channel not in self._subscribers:
                self._subscribers[channel] = []
            self._subscribers[channel].append(queue)
            return queue
    
    async def unsubscribe(self, channel: str, queue: asyncio.Queue):
        """Unsubscribe from a channel."""
        async with self._lock:
            if channel in self._subscribers:
                try:
                    self._subscribers[channel].remove(queue)
                except ValueError:
                    pass
                if not self._subscribers[channel]:
                    del self._subscribers[channel]
    
    async def publish(self, channel: str, event: Dict[str, Any]):
        """Publish event to a channel."""
        async with self._lock:
            if channel in self._subscribers:
                # Send to all subscribers (non-blocking)
                for queue in self._subscribers[channel]:
                    try:
                        queue.put_nowait(event)
                    except asyncio.QueueFull:
                        # Log warning in production
                        pass
    
    async def publish_resource_event(
        self,
        resource_type: str,
        event_type: ResourceEventType,
        resource_id: str,
        resource: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Publish a resource event to relevant channels."""
        event = {
            "eventType": event_type.value,
            "resourceType": resource_type,
            "resourceId": resource_id,
            "resource": resource,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        
        # Publish to resource-specific channel
        await self.publish(f"{resource_type.lower()}_events", event)
        
        # Publish to all resources channel
        await self.publish("all_resources", event)
        
        # Publish to patient-specific channel if applicable
        if resource and "subject" in resource:
            subject = resource.get("subject", {})
            if isinstance(subject, dict) and subject.get("reference"):
                patient_id = subject["reference"].split("/")[-1]
                await self.publish(f"patient_{patient_id}", event)


# Global event broker instance
_event_broker = EventBroker()


def get_event_broker() -> EventBroker:
    """Get the global event broker instance."""
    return _event_broker


# === Helper Functions ===

async def filter_event(
    event: Dict[str, Any],
    resource_types: Optional[List[str]] = None,
    event_types: Optional[List[ResourceEventType]] = None,
    patient_id: Optional[str] = None
) -> bool:
    """Filter events based on criteria."""
    # Resource type filter
    if resource_types and event.get("resourceType") not in resource_types:
        return False
    
    # Event type filter
    if event_types:
        event_type_values = [et.value for et in event_types]
        if event.get("eventType") not in event_type_values:
            return False
    
    # Patient filter
    if patient_id:
        resource = event.get("resource", {})
        if isinstance(resource, dict):
            subject = resource.get("subject", {})
            if isinstance(subject, dict):
                ref = subject.get("reference", "")
                if not ref.endswith(f"Patient/{patient_id}"):
                    return False
    
    return True


# === Subscription Root ===

@strawberry.type
class Subscription:
    """Root GraphQL subscription type."""
    
    @strawberry.subscription
    async def resourceEvents(
        self,
        info: Info,
        resourceTypes: Optional[List[str]] = None,
        eventTypes: Optional[List[ResourceEventType]] = None,
        patientId: Optional[str] = None
    ) -> AsyncGenerator[ResourceEvent, None]:
        """
        Subscribe to resource events with optional filtering.
        
        Args:
            resourceTypes: Filter by resource types (e.g., ["Patient", "Observation"])
            eventTypes: Filter by event types (CREATED, UPDATED, DELETED)
            patientId: Filter events for specific patient
        
        Yields:
            ResourceEvent objects for matching events
        """
        broker = get_event_broker()
        channel = "all_resources"
        
        # Subscribe to patient-specific channel if specified
        if patientId:
            channel = f"patient_{patientId}"
        
        queue = await broker.subscribe(channel)
        
        try:
            while True:
                event = await queue.get()
                
                # Apply filters
                if await filter_event(event, resourceTypes, eventTypes, patientId):
                    yield ResourceEvent(
                        eventType=ResourceEventType(event["eventType"]),
                        resourceType=event["resourceType"],
                        resourceId=event["resourceId"],
                        resource=event.get("resource"),
                        timestamp=event["timestamp"],
                        metadata=event.get("metadata")
                    )
        finally:
            await broker.unsubscribe(channel, queue)
    
    @strawberry.subscription
    async def patientEvents(
        self,
        info: Info,
        patientId: Optional[str] = None,
        eventTypes: Optional[List[ResourceEventType]] = None
    ) -> AsyncGenerator[PatientEvent, None]:
        """
        Subscribe to Patient resource events.
        
        Args:
            patientId: Specific patient ID (optional)
            eventTypes: Filter by event types
        
        Yields:
            PatientEvent objects
        """
        broker = get_event_broker()
        channel = f"patient_{patientId}" if patientId else "patient_events"
        queue = await broker.subscribe(channel)
        
        try:
            while True:
                event = await queue.get()
                
                # Filter by event type
                if eventTypes:
                    event_type_values = [et.value for et in eventTypes]
                    if event.get("eventType") not in event_type_values:
                        continue
                
                # Only process Patient resources
                if event.get("resourceType") != "Patient":
                    continue
                
                patient = None
                resource = event.get("resource")
                if resource and event["eventType"] != "deleted":
                    try:
                        parse_fn = _get_parse_function()
                        patient = parse_fn(resource, "Patient")
                    except Exception:
                        pass
                
                yield PatientEvent(
                    eventType=ResourceEventType(event["eventType"]),
                    patient=patient,
                    patientId=event["resourceId"],
                    timestamp=event["timestamp"],
                    eventData=event.get("metadata")
                )
        finally:
            await broker.unsubscribe(channel, queue)
    
    @strawberry.subscription
    async def observationEvents(
        self,
        info: Info,
        patientId: Optional[str] = None,
        criticalOnly: bool = False
    ) -> AsyncGenerator[ObservationEvent, None]:
        """
        Subscribe to Observation resource events.
        
        Args:
            patientId: Filter by patient ID
            criticalOnly: Only show critical observations
        
        Yields:
            ObservationEvent objects
        """
        broker = get_event_broker()
        channel = f"patient_{patientId}" if patientId else "observation_events"
        queue = await broker.subscribe(channel)
        
        try:
            while True:
                event = await queue.get()
                
                # Only process Observation resources
                if event.get("resourceType") != "Observation":
                    continue
                
                resource = event.get("resource", {})
                
                # Check if critical
                is_critical = False
                if isinstance(resource, dict):
                    interpretation = resource.get("interpretation", [])
                    if isinstance(interpretation, list):
                        for interp in interpretation:
                            if isinstance(interp, dict):
                                coding = interp.get("coding", [])
                                if any(c.get("code") in ["HH", "LL", "AA"] for c in coding):
                                    is_critical = True
                
                # Filter critical if requested
                if criticalOnly and not is_critical:
                    continue
                
                # Get patient ID
                patient_id = None
                if isinstance(resource, dict):
                    subject = resource.get("subject", {})
                    if isinstance(subject, dict) and subject.get("reference"):
                        patient_id = subject["reference"].split("/")[-1]
                
                observation = None
                if resource and event["eventType"] != "deleted":
                    try:
                        observation = _get_parse_function()(resource, "Observation")
                    except Exception:
                        pass
                
                yield ObservationEvent(
                    eventType=ResourceEventType(event["eventType"]),
                    observation=observation,
                    observationId=event["resourceId"],
                    patientId=patient_id,
                    timestamp=event["timestamp"],
                    critical=is_critical,
                    eventData=event.get("metadata")
                )
        finally:
            await broker.unsubscribe(channel, queue)
    
    @strawberry.subscription
    async def medicationEvents(
        self,
        info: Info,
        patientId: Optional[str] = None,
        statuses: Optional[List[str]] = None
    ) -> AsyncGenerator[MedicationEvent, None]:
        """
        Subscribe to MedicationRequest events.
        
        Args:
            patientId: Filter by patient ID
            statuses: Filter by medication status (e.g., ["active", "completed"])
        
        Yields:
            MedicationEvent objects
        """
        broker = get_event_broker()
        channel = f"patient_{patientId}" if patientId else "medicationrequest_events"
        queue = await broker.subscribe(channel)
        
        try:
            while True:
                event = await queue.get()
                
                # Only process MedicationRequest resources
                if event.get("resourceType") != "MedicationRequest":
                    continue
                
                resource = event.get("resource", {})
                status = resource.get("status") if isinstance(resource, dict) else None
                
                # Filter by status
                if statuses and status not in statuses:
                    continue
                
                # Get patient ID
                patient_id = None
                if isinstance(resource, dict):
                    subject = resource.get("subject", {})
                    if isinstance(subject, dict) and subject.get("reference"):
                        patient_id = subject["reference"].split("/")[-1]
                
                medication = None
                if resource and event["eventType"] != "deleted":
                    try:
                        medication = _get_parse_function()(resource, "MedicationRequest")
                    except Exception:
                        pass
                
                yield MedicationEvent(
                    eventType=ResourceEventType(event["eventType"]),
                    medication=medication,
                    medicationId=event["resourceId"],
                    patientId=patient_id,
                    timestamp=event["timestamp"],
                    status=status,
                    eventData=event.get("metadata")
                )
        finally:
            await broker.unsubscribe(channel, queue)
    
    @strawberry.subscription
    async def encounterEvents(
        self,
        info: Info,
        patientId: Optional[str] = None,
        statuses: Optional[List[str]] = None
    ) -> AsyncGenerator[EncounterEvent, None]:
        """
        Subscribe to Encounter events (admissions, discharges, etc.).
        
        Args:
            patientId: Filter by patient ID
            statuses: Filter by encounter status
        
        Yields:
            EncounterEvent objects
        """
        broker = get_event_broker()
        channel = f"patient_{patientId}" if patientId else "encounter_events"
        queue = await broker.subscribe(channel)
        
        try:
            while True:
                event = await queue.get()
                
                # Only process Encounter resources
                if event.get("resourceType") != "Encounter":
                    continue
                
                resource = event.get("resource", {})
                status = resource.get("status") if isinstance(resource, dict) else None
                
                # Filter by status
                if statuses and status not in statuses:
                    continue
                
                # Get patient ID
                patient_id = None
                if isinstance(resource, dict):
                    subject = resource.get("subject", {})
                    if isinstance(subject, dict) and subject.get("reference"):
                        patient_id = subject["reference"].split("/")[-1]
                
                encounter = None
                if resource and event["eventType"] != "deleted":
                    try:
                        encounter = _get_parse_function()(resource, "Encounter")
                    except Exception:
                        pass
                
                yield EncounterEvent(
                    eventType=ResourceEventType(event["eventType"]),
                    encounter=encounter,
                    encounterId=event["resourceId"],
                    patientId=patient_id,
                    timestamp=event["timestamp"],
                    eventData=event.get("metadata")
                )
        finally:
            await broker.unsubscribe(channel, queue)
    
    @strawberry.subscription
    async def notifications(
        self,
        info: Info,
        severities: Optional[List[str]] = None
    ) -> AsyncGenerator[NotificationEvent, None]:
        """
        Subscribe to system notifications and alerts.
        
        Args:
            severities: Filter by severity (info, warning, error, critical)
        
        Yields:
            NotificationEvent objects
        """
        broker = get_event_broker()
        queue = await broker.subscribe("notifications")
        
        try:
            while True:
                event = await queue.get()
                
                # Filter by severity
                if severities and event.get("severity") not in severities:
                    continue
                
                yield NotificationEvent(
                    eventType=event.get("eventType", "notification"),
                    title=event.get("title", ""),
                    message=event.get("message", ""),
                    severity=event.get("severity", "info"),
                    resourceType=event.get("resourceType"),
                    resourceId=event.get("resourceId"),
                    timestamp=event.get("timestamp", datetime.utcnow().isoformat()),
                    data=event.get("data")
                )
        finally:
            await broker.unsubscribe("notifications", queue)


# === Utility Functions for Publishing Events ===

async def publish_resource_created(
    resource_type: str,
    resource_id: str,
    resource: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None
):
    """Publish a resource created event."""
    broker = get_event_broker()
    await broker.publish_resource_event(
        resource_type,
        ResourceEventType.CREATED,
        resource_id,
        resource,
        metadata
    )


async def publish_resource_updated(
    resource_type: str,
    resource_id: str,
    resource: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None
):
    """Publish a resource updated event."""
    broker = get_event_broker()
    await broker.publish_resource_event(
        resource_type,
        ResourceEventType.UPDATED,
        resource_id,
        resource,
        metadata
    )


async def publish_resource_deleted(
    resource_type: str,
    resource_id: str,
    metadata: Optional[Dict[str, Any]] = None
):
    """Publish a resource deleted event."""
    broker = get_event_broker()
    await broker.publish_resource_event(
        resource_type,
        ResourceEventType.DELETED,
        resource_id,
        None,
        metadata
    )


async def publish_notification(
    title: str,
    message: str,
    severity: str = "info",
    resource_type: Optional[str] = None,
    resource_id: Optional[str] = None,
    data: Optional[Dict[str, Any]] = None
):
    """Publish a system notification."""
    broker = get_event_broker()
    event = {
        "eventType": "notification",
        "title": title,
        "message": message,
        "severity": severity,
        "resourceType": resource_type,
        "resourceId": resource_id,
        "timestamp": datetime.utcnow().isoformat(),
        "data": data
    }
    await broker.publish("notifications", event)
