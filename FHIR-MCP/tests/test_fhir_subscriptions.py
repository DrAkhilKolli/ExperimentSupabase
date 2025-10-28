"""
Tests for FHIR Subscription Manager and Event Bridge.

This module tests:
- FHIR Subscription creation and management
- Webhook signature verification
- Event forwarding to GraphQL subscriptions
- Health monitoring
- Subscription lifecycle management
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime, timedelta
import hmac
import hashlib
import json

from src.fhir_mcp.fhir_subscription_manager import (
    FHIRSubscriptionManager,
    FHIRSubscriptionConfig,
    FHIRSubscriptionChannel,
    WebhookEvent,
    SubscriptionStatus,
    ChannelType,
    SubscriptionEventType
)
from src.fhir_mcp.fhir_subscription_bridge import (
    forward_fhir_event_to_graphql,
    setup_fhir_to_graphql_bridge,
    initialize_fhir_subscriptions
)
from src.fhir_mcp.config import settings


@pytest.fixture
def mock_fhir_client():
    """Mock FHIR client for testing."""
    client = AsyncMock()
    client.create_resource = AsyncMock()
    client.update_resource = AsyncMock()
    client.delete_resource = AsyncMock()
    client.get_resource = AsyncMock()
    return client


@pytest.fixture
def subscription_manager(mock_fhir_client):
    """Create a subscription manager instance."""
    with patch('src.fhir_mcp.fhir_subscription_manager.FHIRClient', return_value=mock_fhir_client):
        manager = FHIRSubscriptionManager()
        manager.client = mock_fhir_client
        return manager


@pytest.fixture
def sample_subscription_config():
    """Sample subscription configuration."""
    return FHIRSubscriptionConfig(
        resource_type="Patient",
        criteria="Patient?active=true",
        reason="Monitor active patients",
        channel=FHIRSubscriptionChannel(
            type=ChannelType.REST_HOOK,
            endpoint="https://mcp-server.com/api/v1/fhir-webhooks/patient"
        )
    )


@pytest.fixture
def sample_webhook_event():
    """Sample webhook event."""
    return {
        "resourceType": "Patient",
        "id": "patient-123",
        "active": True,
        "name": [{
            "given": ["John"],
            "family": "Doe"
        }],
        "meta": {
            "versionId": "1",
            "lastUpdated": "2025-10-16T12:30:00Z"
        }
    }


class TestFHIRSubscriptionConfig:
    """Tests for subscription configuration models."""
    
    def test_config_creation(self):
        """Test creating a subscription configuration."""
        config = FHIRSubscriptionConfig(
            resource_type="Patient",
            criteria="Patient?active=true",
            reason="Test subscription"
        )
        
        assert config.resource_type == "Patient"
        assert config.criteria == "Patient?active=true"
        assert config.reason == "Test subscription"
        assert config.status == SubscriptionStatus.REQUESTED
    
    def test_channel_configuration(self):
        """Test webhook channel configuration."""
        channel = FHIRSubscriptionChannel(
            type=ChannelType.REST_HOOK,
            endpoint="https://test.com/webhook"
        )
        
        assert channel.type == ChannelType.REST_HOOK
        assert channel.endpoint == "https://test.com/webhook"
        assert "application/fhir+json" in channel.payload_content


class TestFHIRSubscriptionManager:
    """Tests for FHIR Subscription Manager."""
    
    @pytest.mark.asyncio
    async def test_create_subscription(
        self,
        subscription_manager,
        sample_subscription_config,
        mock_fhir_client
    ):
        """Test creating a FHIR subscription."""
        # Mock FHIR server response
        mock_response = {
            "resourceType": "Subscription",
            "id": "subscription-123",
            "status": "active",
            "criteria": sample_subscription_config.criteria,
            "channel": {
                "type": "rest-hook",
                "endpoint": sample_subscription_config.channel.endpoint
            }
        }
        mock_fhir_client.create_resource.return_value = mock_response
        
        # Create subscription
        result = await subscription_manager.create_subscription(sample_subscription_config)
        
        # Verify
        assert result["id"] == "subscription-123"
        assert result["status"] == "active"
        assert "subscription-123" in subscription_manager.active_subscriptions
        mock_fhir_client.create_resource.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_subscription_status(
        self,
        subscription_manager,
        mock_fhir_client
    ):
        """Test updating subscription status."""
        subscription_id = "subscription-123"
        subscription_manager.active_subscriptions[subscription_id] = {
            "id": subscription_id,
            "status": "active"
        }
        
        mock_response = {
            "id": subscription_id,
            "status": "off"
        }
        mock_fhir_client.update_resource.return_value = mock_response
        
        # Update status
        result = await subscription_manager.update_subscription_status(
            subscription_id,
            SubscriptionStatus.OFF
        )
        
        # Verify
        assert result["status"] == "off"
        assert subscription_manager.active_subscriptions[subscription_id]["status"] == "off"
    
    @pytest.mark.asyncio
    async def test_delete_subscription(
        self,
        subscription_manager,
        mock_fhir_client
    ):
        """Test deleting a subscription."""
        subscription_id = "subscription-123"
        subscription_manager.active_subscriptions[subscription_id] = {
            "id": subscription_id
        }
        
        # Delete subscription
        await subscription_manager.delete_subscription(subscription_id)
        
        # Verify
        assert subscription_id not in subscription_manager.active_subscriptions
        mock_fhir_client.delete_resource.assert_called_once_with(
            "Subscription",
            subscription_id
        )
    
    def test_verify_webhook_signature_valid(self, subscription_manager):
        """Test webhook signature verification with valid signature."""
        payload = '{"test": "data"}'
        secret = "test-secret"
        
        # Generate valid signature
        signature = hmac.new(
            secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        # Verify
        assert subscription_manager.verify_webhook_signature(
            payload,
            signature,
            secret
        ) is True
    
    def test_verify_webhook_signature_invalid(self, subscription_manager):
        """Test webhook signature verification with invalid signature."""
        payload = '{"test": "data"}'
        secret = "test-secret"
        invalid_signature = "invalid-signature"
        
        # Verify
        assert subscription_manager.verify_webhook_signature(
            payload,
            invalid_signature,
            secret
        ) is False
    
    @pytest.mark.asyncio
    async def test_handle_webhook_event(
        self,
        subscription_manager,
        sample_webhook_event
    ):
        """Test handling webhook events."""
        callback_called = False
        received_event = None
        
        def test_callback(event):
            nonlocal callback_called, received_event
            callback_called = True
            received_event = event
        
        subscription_manager.register_event_callback(test_callback)
        
        # Handle event
        webhook_event = WebhookEvent(
            subscription_id="subscription-123",
            resource_type="Patient",
            resource_id="patient-123",
            resource=sample_webhook_event,
            event_type=SubscriptionEventType.CREATE
        )
        
        await subscription_manager.handle_webhook_event(webhook_event)
        
        # Verify callback was called
        assert callback_called
        assert received_event.resource_id == "patient-123"
    
    @pytest.mark.asyncio
    async def test_health_check(self, subscription_manager):
        """Test subscription health monitoring."""
        # Add active subscriptions
        subscription_manager.active_subscriptions["sub-1"] = {
            "id": "sub-1",
            "status": "active",
            "resource_type": "Patient",
            "error_count": 0
        }
        subscription_manager.active_subscriptions["sub-2"] = {
            "id": "sub-2",
            "status": "active",
            "resource_type": "Observation",
            "error_count": 5  # Unhealthy
        }
        
        # Run health check
        health = await subscription_manager.health_check()
        
        # Verify
        assert health["total_subscriptions"] == 2
        assert health["healthy"] == 1
        assert health["unhealthy"] == 1
        assert len(health["details"]) == 2
    
    @pytest.mark.asyncio
    async def test_setup_default_subscriptions(
        self,
        subscription_manager,
        mock_fhir_client
    ):
        """Test setting up default subscriptions."""
        resource_types = ["Patient", "Observation"]
        base_url = "https://test.com"
        
        mock_fhir_client.create_resource.return_value = {
            "resourceType": "Subscription",
            "id": "sub-123",
            "status": "active"
        }
        
        # Setup defaults
        subscriptions = await subscription_manager.setup_default_subscriptions(
            resource_types,
            base_url
        )
        
        # Verify
        assert len(subscriptions) == 2
        assert mock_fhir_client.create_resource.call_count == 2


class TestEventBridge:
    """Tests for FHIR to GraphQL event bridge."""
    
    @pytest.mark.asyncio
    async def test_forward_create_event(self, sample_webhook_event):
        """Test forwarding CREATE event to GraphQL."""
        with patch('src.fhir_mcp.fhir_subscription_bridge.publish_resource_created') as mock_publish:
            mock_publish.return_value = asyncio.Future()
            mock_publish.return_value.set_result(None)
            
            webhook_event = WebhookEvent(
                subscription_id="sub-123",
                resource_type="Patient",
                resource_id="patient-123",
                resource=sample_webhook_event,
                event_type=SubscriptionEventType.CREATE
            )
            
            await forward_fhir_event_to_graphql(webhook_event)
            
            # Verify
            mock_publish.assert_called_once_with(
                "Patient",
                "patient-123",
                sample_webhook_event
            )
    
    @pytest.mark.asyncio
    async def test_forward_update_event(self, sample_webhook_event):
        """Test forwarding UPDATE event to GraphQL."""
        with patch('src.fhir_mcp.fhir_subscription_bridge.publish_resource_updated') as mock_publish:
            mock_publish.return_value = asyncio.Future()
            mock_publish.return_value.set_result(None)
            
            webhook_event = WebhookEvent(
                subscription_id="sub-123",
                resource_type="Patient",
                resource_id="patient-123",
                resource=sample_webhook_event,
                event_type=SubscriptionEventType.UPDATE
            )
            
            await forward_fhir_event_to_graphql(webhook_event)
            
            # Verify
            mock_publish.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_forward_delete_event(self):
        """Test forwarding DELETE event to GraphQL."""
        with patch('src.fhir_mcp.fhir_subscription_bridge.publish_resource_deleted') as mock_publish:
            mock_publish.return_value = asyncio.Future()
            mock_publish.return_value.set_result(None)
            
            webhook_event = WebhookEvent(
                subscription_id="sub-123",
                resource_type="Patient",
                resource_id="patient-123",
                resource={},
                event_type=SubscriptionEventType.DELETE
            )
            
            await forward_fhir_event_to_graphql(webhook_event)
            
            # Verify
            mock_publish.assert_called_once_with("Patient", "patient-123")
    
    @pytest.mark.asyncio
    async def test_forward_critical_observation(self):
        """Test forwarding critical observation with notification."""
        critical_observation = {
            "resourceType": "Observation",
            "id": "obs-123",
            "status": "final",
            "valueQuantity": {
                "value": 180,
                "unit": "mmHg"
            },
            "code": {
                "coding": [{
                    "system": "http://loinc.org",
                    "code": "85354-9",
                    "display": "Blood pressure"
                }]
            }
        }
        
        with patch('src.fhir_mcp.fhir_subscription_bridge.publish_resource_created') as mock_publish, \
             patch('src.fhir_mcp.fhir_subscription_bridge.publish_notification') as mock_notify:
            
            mock_publish.return_value = asyncio.Future()
            mock_publish.return_value.set_result(None)
            mock_notify.return_value = asyncio.Future()
            mock_notify.return_value.set_result(None)
            
            webhook_event = WebhookEvent(
                subscription_id="sub-123",
                resource_type="Observation",
                resource_id="obs-123",
                resource=critical_observation,
                event_type=SubscriptionEventType.CREATE
            )
            
            await forward_fhir_event_to_graphql(webhook_event)
            
            # Verify notification was sent for critical value
            mock_notify.assert_called_once()
            call_args = mock_notify.call_args[1]
            assert call_args["type"] == "critical_observation"
            assert call_args["severity"] == "high"
    
    @pytest.mark.asyncio
    async def test_setup_bridge(self, subscription_manager):
        """Test setting up the event bridge."""
        setup_fhir_to_graphql_bridge(subscription_manager)
        
        # Verify callback was registered
        assert len(subscription_manager._event_callbacks) > 0


class TestWebhookEndpoints:
    """Tests for webhook API endpoints."""
    
    @pytest.mark.asyncio
    async def test_webhook_endpoint_success(self, sample_webhook_event):
        """Test webhook endpoint with valid payload."""
        from fastapi.testclient import TestClient
        from src.fhir_mcp.fhir_subscription_manager import webhook_router
        from fastapi import FastAPI
        
        app = FastAPI()
        app.include_router(webhook_router)
        client = TestClient(app)
        
        # Mock configuration
        with patch('src.fhir_mcp.fhir_subscription_manager.settings') as mock_settings:
            mock_settings.FHIR_WEBHOOK_SECRET = "test-secret"
            
            # Generate signature
            payload_str = json.dumps(sample_webhook_event)
            signature = hmac.new(
                "test-secret".encode(),
                payload_str.encode(),
                hashlib.sha256
            ).hexdigest()
            
            # Send request
            response = client.post(
                "/api/v1/fhir-webhooks/patient",
                json=sample_webhook_event,
                headers={
                    "X-Webhook-Signature": signature,
                    "X-Subscription-Id": "sub-123"
                }
            )
            
            # Verify
            assert response.status_code == 202
            assert response.json()["status"] == "accepted"
    
    @pytest.mark.asyncio
    async def test_webhook_endpoint_invalid_signature(self, sample_webhook_event):
        """Test webhook endpoint with invalid signature."""
        from fastapi.testclient import TestClient
        from src.fhir_mcp.fhir_subscription_manager import webhook_router
        from fastapi import FastAPI
        
        app = FastAPI()
        app.include_router(webhook_router)
        client = TestClient(app)
        
        with patch('src.fhir_mcp.fhir_subscription_manager.settings') as mock_settings:
            mock_settings.FHIR_WEBHOOK_SECRET = "test-secret"
            
            # Send request with invalid signature
            response = client.post(
                "/api/v1/fhir-webhooks/patient",
                json=sample_webhook_event,
                headers={
                    "X-Webhook-Signature": "invalid-signature",
                    "X-Subscription-Id": "sub-123"
                }
            )
            
            # Verify rejection
            assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_health_endpoint(self):
        """Test health check endpoint."""
        from fastapi.testclient import TestClient
        from src.fhir_mcp.fhir_subscription_manager import webhook_router
        from fastapi import FastAPI
        
        app = FastAPI()
        app.include_router(webhook_router)
        client = TestClient(app)
        
        response = client.get("/api/v1/fhir-webhooks/health")
        
        # Verify
        assert response.status_code == 200
        assert "total_subscriptions" in response.json()
    
    @pytest.mark.asyncio
    async def test_list_subscriptions_endpoint(self):
        """Test listing subscriptions endpoint."""
        from fastapi.testclient import TestClient
        from src.fhir_mcp.fhir_subscription_manager import webhook_router
        from fastapi import FastAPI
        
        app = FastAPI()
        app.include_router(webhook_router)
        client = TestClient(app)
        
        response = client.get("/api/v1/fhir-webhooks/subscriptions")
        
        # Verify
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestIntegration:
    """Integration tests for complete event flow."""
    
    @pytest.mark.asyncio
    async def test_end_to_end_event_flow(
        self,
        subscription_manager,
        sample_webhook_event,
        mock_fhir_client
    ):
        """Test complete event flow from webhook to GraphQL subscription."""
        graphql_events = []
        
        # Mock GraphQL publish
        async def mock_publish(resource_type, resource_id, resource):
            graphql_events.append({
                "type": "created",
                "resource_type": resource_type,
                "resource_id": resource_id
            })
        
        with patch('src.fhir_mcp.fhir_subscription_bridge.publish_resource_created', mock_publish):
            # Setup bridge
            setup_fhir_to_graphql_bridge(subscription_manager)
            
            # Create webhook event
            webhook_event = WebhookEvent(
                subscription_id="sub-123",
                resource_type="Patient",
                resource_id="patient-123",
                resource=sample_webhook_event,
                event_type=SubscriptionEventType.CREATE
            )
            
            # Handle event
            await subscription_manager.handle_webhook_event(webhook_event)
            
            # Give async tasks time to complete
            await asyncio.sleep(0.1)
            
            # Verify event reached GraphQL
            assert len(graphql_events) == 1
            assert graphql_events[0]["resource_type"] == "Patient"
            assert graphql_events[0]["resource_id"] == "patient-123"
    
    @pytest.mark.asyncio
    async def test_multiple_callbacks(self, subscription_manager, sample_webhook_event):
        """Test multiple callbacks receive events."""
        callback1_called = False
        callback2_called = False
        
        def callback1(event):
            nonlocal callback1_called
            callback1_called = True
        
        def callback2(event):
            nonlocal callback2_called
            callback2_called = True
        
        subscription_manager.register_event_callback(callback1)
        subscription_manager.register_event_callback(callback2)
        
        webhook_event = WebhookEvent(
            subscription_id="sub-123",
            resource_type="Patient",
            resource_id="patient-123",
            resource=sample_webhook_event,
            event_type=SubscriptionEventType.CREATE
        )
        
        await subscription_manager.handle_webhook_event(webhook_event)
        
        # Verify both callbacks were called
        assert callback1_called
        assert callback2_called


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
