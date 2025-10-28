"""
Tests for GraphQL Subscriptions.

Tests cover:
- Event broker functionality
- Subscription filtering
- Real-time event delivery
- WebSocket connections
- Patient-specific subscriptions
- Observation events
- Medication events
- Notifications
"""

import pytest
import asyncio
from datetime import datetime
from typing import List, Dict, Any

from fhir_mcp.graphql_subscriptions import (
    EventBroker,
    ResourceEventType,
    get_event_broker,
    publish_resource_created,
    publish_resource_updated,
    publish_resource_deleted,
    publish_notification,
    filter_event
)


class TestEventBroker:
    """Test the event broker pub/sub functionality."""
    
    @pytest.mark.asyncio
    async def test_subscribe_and_publish(self):
        """Test basic subscribe and publish."""
        broker = EventBroker()
        queue = await broker.subscribe("test_channel")
        
        # Publish event
        test_event = {"type": "test", "data": "hello"}
        await broker.publish("test_channel", test_event)
        
        # Receive event
        event = await asyncio.wait_for(queue.get(), timeout=1.0)
        assert event == test_event
        
        await broker.unsubscribe("test_channel", queue)
    
    @pytest.mark.asyncio
    async def test_multiple_subscribers(self):
        """Test multiple subscribers receive same event."""
        broker = EventBroker()
        queue1 = await broker.subscribe("test_channel")
        queue2 = await broker.subscribe("test_channel")
        
        # Publish event
        test_event = {"type": "test", "data": "broadcast"}
        await broker.publish("test_channel", test_event)
        
        # Both receive event
        event1 = await asyncio.wait_for(queue1.get(), timeout=1.0)
        event2 = await asyncio.wait_for(queue2.get(), timeout=1.0)
        
        assert event1 == test_event
        assert event2 == test_event
        
        await broker.unsubscribe("test_channel", queue1)
        await broker.unsubscribe("test_channel", queue2)
    
    @pytest.mark.asyncio
    async def test_channel_isolation(self):
        """Test events are isolated per channel."""
        broker = EventBroker()
        queue1 = await broker.subscribe("channel1")
        queue2 = await broker.subscribe("channel2")
        
        # Publish to channel1
        await broker.publish("channel1", {"channel": 1})
        
        # Only queue1 receives
        event1 = await asyncio.wait_for(queue1.get(), timeout=1.0)
        assert event1["channel"] == 1
        
        # queue2 should be empty
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(queue2.get(), timeout=0.1)
        
        await broker.unsubscribe("channel1", queue1)
        await broker.unsubscribe("channel2", queue2)
    
    @pytest.mark.asyncio
    async def test_resource_event_publishing(self):
        """Test publishing resource events to multiple channels."""
        broker = EventBroker()
        
        # Subscribe to resource-specific and all resources
        patient_queue = await broker.subscribe("patient_events")
        all_queue = await broker.subscribe("all_resources")
        
        # Publish patient event
        await broker.publish_resource_event(
            resource_type="Patient",
            event_type=ResourceEventType.CREATED,
            resource_id="patient-123",
            resource={"resourceType": "Patient", "id": "patient-123"}
        )
        
        # Both queues receive
        patient_event = await asyncio.wait_for(patient_queue.get(), timeout=1.0)
        all_event = await asyncio.wait_for(all_queue.get(), timeout=1.0)
        
        assert patient_event["resourceType"] == "Patient"
        assert all_event["resourceType"] == "Patient"
        assert patient_event["eventType"] == "created"
        
        await broker.unsubscribe("patient_events", patient_queue)
        await broker.unsubscribe("all_resources", all_queue)
    
    @pytest.mark.asyncio
    async def test_patient_specific_channel(self):
        """Test patient-specific event routing."""
        broker = EventBroker()
        patient_queue = await broker.subscribe("patient_patient-123")
        
        # Publish observation for patient
        await broker.publish_resource_event(
            resource_type="Observation",
            event_type=ResourceEventType.CREATED,
            resource_id="obs-456",
            resource={
                "resourceType": "Observation",
                "id": "obs-456",
                "subject": {"reference": "Patient/patient-123"}
            }
        )
        
        # Patient-specific queue receives
        event = await asyncio.wait_for(patient_queue.get(), timeout=1.0)
        assert event["resourceType"] == "Observation"
        assert "patient-123" in event["resource"]["subject"]["reference"]
        
        await broker.unsubscribe("patient_patient-123", patient_queue)


class TestEventFiltering:
    """Test event filtering logic."""
    
    @pytest.mark.asyncio
    async def test_filter_by_resource_type(self):
        """Test filtering by resource types."""
        event = {
            "eventType": "created",
            "resourceType": "Patient",
            "resourceId": "patient-123"
        }
        
        # Should pass
        assert await filter_event(event, resource_types=["Patient", "Observation"])
        
        # Should fail
        assert not await filter_event(event, resource_types=["Observation", "Condition"])
    
    @pytest.mark.asyncio
    async def test_filter_by_event_type(self):
        """Test filtering by event types."""
        event = {
            "eventType": "created",
            "resourceType": "Patient",
            "resourceId": "patient-123"
        }
        
        # Should pass
        assert await filter_event(event, event_types=[ResourceEventType.CREATED])
        
        # Should fail
        assert not await filter_event(event, event_types=[ResourceEventType.UPDATED, ResourceEventType.DELETED])
    
    @pytest.mark.asyncio
    async def test_filter_by_patient_id(self):
        """Test filtering by patient ID."""
        event = {
            "eventType": "created",
            "resourceType": "Observation",
            "resourceId": "obs-456",
            "resource": {
                "subject": {"reference": "Patient/patient-123"}
            }
        }
        
        # Should pass
        assert await filter_event(event, patient_id="patient-123")
        
        # Should fail
        assert not await filter_event(event, patient_id="patient-999")
    
    @pytest.mark.asyncio
    async def test_combined_filters(self):
        """Test multiple filters combined."""
        event = {
            "eventType": "created",
            "resourceType": "Observation",
            "resourceId": "obs-456",
            "resource": {
                "subject": {"reference": "Patient/patient-123"}
            }
        }
        
        # Should pass - all filters match
        assert await filter_event(
            event,
            resource_types=["Observation"],
            event_types=[ResourceEventType.CREATED],
            patient_id="patient-123"
        )
        
        # Should fail - resource type doesn't match
        assert not await filter_event(
            event,
            resource_types=["Patient"],
            event_types=[ResourceEventType.CREATED],
            patient_id="patient-123"
        )


class TestPublishingHelpers:
    """Test helper functions for publishing events."""
    
    @pytest.mark.asyncio
    async def test_publish_resource_created(self):
        """Test publish_resource_created helper."""
        broker = get_event_broker()
        queue = await broker.subscribe("patient_events")
        
        await publish_resource_created(
            resource_type="Patient",
            resource_id="patient-123",
            resource={"resourceType": "Patient", "id": "patient-123"}
        )
        
        event = await asyncio.wait_for(queue.get(), timeout=1.0)
        assert event["eventType"] == "created"
        assert event["resourceType"] == "Patient"
        assert event["resourceId"] == "patient-123"
        
        await broker.unsubscribe("patient_events", queue)
    
    @pytest.mark.asyncio
    async def test_publish_resource_updated(self):
        """Test publish_resource_updated helper."""
        broker = get_event_broker()
        queue = await broker.subscribe("observation_events")
        
        await publish_resource_updated(
            resource_type="Observation",
            resource_id="obs-456",
            resource={"resourceType": "Observation", "id": "obs-456", "status": "amended"}
        )
        
        event = await asyncio.wait_for(queue.get(), timeout=1.0)
        assert event["eventType"] == "updated"
        assert event["resource"]["status"] == "amended"
        
        await broker.unsubscribe("observation_events", queue)
    
    @pytest.mark.asyncio
    async def test_publish_resource_deleted(self):
        """Test publish_resource_deleted helper."""
        broker = get_event_broker()
        queue = await broker.subscribe("patient_events")
        
        await publish_resource_deleted(
            resource_type="Patient",
            resource_id="patient-123",
            metadata={"reason": "test deletion"}
        )
        
        event = await asyncio.wait_for(queue.get(), timeout=1.0)
        assert event["eventType"] == "deleted"
        assert event["resource"] is None
        assert event["metadata"]["reason"] == "test deletion"
        
        await broker.unsubscribe("patient_events", queue)
    
    @pytest.mark.asyncio
    async def test_publish_notification(self):
        """Test publish_notification helper."""
        broker = get_event_broker()
        queue = await broker.subscribe("notifications")
        
        await publish_notification(
            title="Test Alert",
            message="This is a test notification",
            severity="warning",
            resource_type="Observation",
            resource_id="obs-456",
            data={"value": 180, "unit": "mmHg"}
        )
        
        event = await asyncio.wait_for(queue.get(), timeout=1.0)
        assert event["title"] == "Test Alert"
        assert event["severity"] == "warning"
        assert event["data"]["value"] == 180
        
        await broker.unsubscribe("notifications", queue)


class TestSubscriptionScenarios:
    """Test real-world subscription scenarios."""
    
    @pytest.mark.asyncio
    async def test_patient_monitoring_scenario(self):
        """Test monitoring all resources for a patient."""
        broker = get_event_broker()
        patient_queue = await broker.subscribe("patient_patient-123")
        
        # Create observation
        await publish_resource_created(
            resource_type="Observation",
            resource_id="obs-1",
            resource={
                "resourceType": "Observation",
                "id": "obs-1",
                "subject": {"reference": "Patient/patient-123"},
                "code": {"text": "Blood Pressure"}
            }
        )
        
        # Update medication
        await publish_resource_updated(
            resource_type="MedicationRequest",
            resource_id="med-1",
            resource={
                "resourceType": "MedicationRequest",
                "id": "med-1",
                "subject": {"reference": "Patient/patient-123"},
                "status": "active"
            }
        )
        
        # Receive both events
        event1 = await asyncio.wait_for(patient_queue.get(), timeout=1.0)
        event2 = await asyncio.wait_for(patient_queue.get(), timeout=1.0)
        
        assert event1["resourceType"] == "Observation"
        assert event2["resourceType"] == "MedicationRequest"
        
        await broker.unsubscribe("patient_patient-123", patient_queue)
    
    @pytest.mark.asyncio
    async def test_critical_observation_scenario(self):
        """Test critical observation alerting."""
        broker = get_event_broker()
        obs_queue = await broker.subscribe("observation_events")
        notif_queue = await broker.subscribe("notifications")
        
        # Create critical observation
        critical_obs = {
            "resourceType": "Observation",
            "id": "obs-critical",
            "subject": {"reference": "Patient/patient-123"},
            "interpretation": [{
                "coding": [{"code": "HH", "display": "Critical high"}]
            }],
            "valueQuantity": {"value": 180, "unit": "mmHg"}
        }
        
        await publish_resource_created(
            resource_type="Observation",
            resource_id="obs-critical",
            resource=critical_obs
        )
        
        # Publish notification
        await publish_notification(
            title="Critical Value Alert",
            message="Blood pressure critically high",
            severity="critical",
            resource_type="Observation",
            resource_id="obs-critical"
        )
        
        # Receive events
        obs_event = await asyncio.wait_for(obs_queue.get(), timeout=1.0)
        notif_event = await asyncio.wait_for(notif_queue.get(), timeout=1.0)
        
        assert obs_event["resourceId"] == "obs-critical"
        assert notif_event["severity"] == "critical"
        assert notif_event["title"] == "Critical Value Alert"
        
        await broker.unsubscribe("observation_events", obs_queue)
        await broker.unsubscribe("notifications", notif_queue)
    
    @pytest.mark.asyncio
    async def test_encounter_workflow_scenario(self):
        """Test encounter lifecycle events."""
        broker = get_event_broker()
        encounter_queue = await broker.subscribe("encounter_events")
        patient_queue = await broker.subscribe("patient_patient-123")
        
        # Patient arrives
        await publish_resource_created(
            resource_type="Encounter",
            resource_id="enc-1",
            resource={
                "resourceType": "Encounter",
                "id": "enc-1",
                "subject": {"reference": "Patient/patient-123"},
                "status": "arrived"
            }
        )
        
        # Encounter starts
        await publish_resource_updated(
            resource_type="Encounter",
            resource_id="enc-1",
            resource={
                "resourceType": "Encounter",
                "id": "enc-1",
                "subject": {"reference": "Patient/patient-123"},
                "status": "in-progress"
            }
        )
        
        # Encounter finishes
        await publish_resource_updated(
            resource_type="Encounter",
            resource_id="enc-1",
            resource={
                "resourceType": "Encounter",
                "id": "enc-1",
                "subject": {"reference": "Patient/patient-123"},
                "status": "finished"
            }
        )
        
        # Collect events
        events = []
        for _ in range(3):
            event = await asyncio.wait_for(encounter_queue.get(), timeout=1.0)
            events.append(event)
        
        # Verify workflow
        assert events[0]["eventType"] == "created"
        assert events[0]["resource"]["status"] == "arrived"
        assert events[1]["eventType"] == "updated"
        assert events[1]["resource"]["status"] == "in-progress"
        assert events[2]["eventType"] == "updated"
        assert events[2]["resource"]["status"] == "finished"
        
        await broker.unsubscribe("encounter_events", encounter_queue)
        await broker.unsubscribe("patient_patient-123", patient_queue)


class TestConcurrency:
    """Test concurrent subscription handling."""
    
    @pytest.mark.asyncio
    async def test_many_concurrent_subscribers(self):
        """Test handling many concurrent subscribers."""
        broker = EventBroker()
        
        # Create 50 subscribers
        queues = []
        for i in range(50):
            queue = await broker.subscribe("test_channel")
            queues.append(queue)
        
        # Publish event
        test_event = {"id": 123, "data": "concurrent"}
        await broker.publish("test_channel", test_event)
        
        # All should receive
        for queue in queues:
            event = await asyncio.wait_for(queue.get(), timeout=2.0)
            assert event["id"] == 123
        
        # Cleanup
        for queue in queues:
            await broker.unsubscribe("test_channel", queue)
    
    @pytest.mark.asyncio
    async def test_rapid_publishing(self):
        """Test rapid event publishing."""
        broker = EventBroker()
        queue = await broker.subscribe("test_channel")
        
        # Publish 100 events rapidly
        for i in range(100):
            await broker.publish("test_channel", {"seq": i})
        
        # Receive all events
        received = []
        for _ in range(100):
            event = await asyncio.wait_for(queue.get(), timeout=2.0)
            received.append(event["seq"])
        
        # Verify all received in order
        assert received == list(range(100))
        
        await broker.unsubscribe("test_channel", queue)


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    @pytest.mark.asyncio
    async def test_queue_overflow(self):
        """Test queue overflow handling."""
        broker = EventBroker()
        queue = await broker.subscribe("test_channel")
        
        # Fill queue beyond maxsize (100)
        for i in range(150):
            await broker.publish("test_channel", {"seq": i})
        
        # Should have received up to queue size
        received = []
        while not queue.empty():
            event = queue.get_nowait()
            received.append(event["seq"])
        
        # Some events may be dropped
        assert len(received) <= 100
        
        await broker.unsubscribe("test_channel", queue)
    
    @pytest.mark.asyncio
    async def test_unsubscribe_nonexistent(self):
        """Test unsubscribing from nonexistent channel."""
        broker = EventBroker()
        queue = asyncio.Queue()
        
        # Should not raise error
        await broker.unsubscribe("nonexistent", queue)
    
    @pytest.mark.asyncio
    async def test_publish_no_subscribers(self):
        """Test publishing when no subscribers."""
        broker = EventBroker()
        
        # Should not raise error
        await broker.publish("empty_channel", {"data": "test"})


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--asyncio-mode=auto"])
