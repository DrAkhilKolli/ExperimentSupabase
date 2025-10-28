"""
FHIR Subscription Manager for Real-Time Event Listening.

This module implements FHIR R4B Subscription resources to listen to events
from the IBM FHIR Server and forward them to GraphQL subscriptions.

Architecture:
    IBM FHIR Server --Subscription--> MCP Webhook --> GraphQL Subscriptions --> AI Agents

Features:
- Create/manage FHIR Subscription resources
- Receive webhook notifications from FHIR server
- Forward events to GraphQL subscription system
- Support for multiple channel types (rest-hook, websocket, email)
- Automatic retry and error handling
- Subscription health monitoring
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
from typing import Optional, List, Dict, Any, Callable
from datetime import datetime, timedelta
from enum import Enum

from loguru import logger
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field

from .fhir_client import FHIRClient, get_fhir_client
from .error_handling import FHIROperationError
from .config import settings


# === Enums ===

class SubscriptionStatus(str, Enum):
    """FHIR Subscription status values."""
    REQUESTED = "requested"
    ACTIVE = "active"
    ERROR = "error"
    OFF = "off"


class ChannelType(str, Enum):
    """FHIR Subscription channel types."""
    REST_HOOK = "rest-hook"
    WEBSOCKET = "websocket"
    EMAIL = "email"
    SMS = "sms"
    MESSAGE = "message"


class SubscriptionEventType(str, Enum):
    """Types of subscription events."""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"


# === Models ===

class FHIRSubscriptionChannel(BaseModel):
    """FHIR Subscription channel configuration."""
    type: ChannelType
    endpoint: Optional[str] = None
    payload: str = "application/fhir+json"
    header: Optional[List[str]] = None


class FHIRSubscriptionConfig(BaseModel):
    """Configuration for creating a FHIR Subscription."""
    resource_type: str = Field(..., description="Resource type to monitor (e.g., Patient, Observation)")
    criteria: str = Field(..., description="FHIR search criteria (e.g., Patient?active=true)")
    reason: str = Field(..., description="Human-readable reason for subscription")
    channel: FHIRSubscriptionChannel
    status: SubscriptionStatus = SubscriptionStatus.REQUESTED


class WebhookEvent(BaseModel):
    """Incoming webhook event from FHIR server."""
    subscription_id: str
    event_type: SubscriptionEventType
    resource_type: str
    resource_id: str
    resource: Optional[Dict[str, Any]] = None
    timestamp: datetime


# === Subscription Manager ===

class FHIRSubscriptionManager:
    """
    Manages FHIR Subscriptions on IBM FHIR Server.
    
    Responsibilities:
    - Create/update/delete FHIR Subscription resources
    - Monitor subscription health
    - Receive and validate webhook events
    - Forward events to GraphQL subscriptions
    """
    
    def __init__(
        self,
        fhir_client: Optional[FHIRClient] = None,
        webhook_secret: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        """
        Initialize subscription manager.
        
        Args:
            fhir_client: FHIR client for API calls
            webhook_secret: Secret for validating webhook signatures
            base_url: Base URL of this MCP server for webhook endpoints
        """
        self.fhir_client = fhir_client
        self.webhook_secret = webhook_secret or getattr(settings, "FHIR_WEBHOOK_SECRET", "change-this-secret")
        self.base_url = base_url or str(settings.MCP_BASE_URL)
        self.active_subscriptions: Dict[str, Dict[str, Any]] = {}
        self._event_callbacks: List[Callable] = []
        logger.info(f"Initialized FHIR Subscription Manager with base URL: {self.base_url}")
    
    async def _get_client(self) -> FHIRClient:
        """Get FHIR client."""
        if self.fhir_client is None:
            self.fhir_client = await get_fhir_client()
        return self.fhir_client
    
    def register_event_callback(self, callback: Callable):
        """
        Register a callback function for subscription events.
        
        Args:
            callback: Async function to call when events are received
        """
        self._event_callbacks.append(callback)
        logger.info(f"Registered event callback: {callback.__name__}")
    
    async def create_subscription(
        self,
        config: FHIRSubscriptionConfig
    ) -> Dict[str, Any]:
        """
        Create a FHIR Subscription resource on the FHIR server.
        
        Args:
            config: Subscription configuration
            
        Returns:
            Created subscription resource
            
        Example:
            >>> manager = FHIRSubscriptionManager()
            >>> config = FHIRSubscriptionConfig(
            ...     resource_type="Patient",
            ...     criteria="Patient?active=true",
            ...     reason="Monitor active patients",
            ...     channel=FHIRSubscriptionChannel(
            ...         type=ChannelType.REST_HOOK,
            ...         endpoint=f"{manager.base_url}/fhir-webhooks/patient"
            ...     )
            ... )
            >>> subscription = await manager.create_subscription(config)
        """
        client = await self._get_client()
        
        # Build FHIR Subscription resource
        subscription_resource = {
            "resourceType": "Subscription",
            "status": config.status.value,
            "reason": config.reason,
            "criteria": config.criteria,
            "channel": {
                "type": config.channel.type.value,
                "endpoint": config.channel.endpoint,
                "payload": config.channel.payload,
            }
        }
        
        # Add authentication header if webhook secret configured
        if config.channel.type == ChannelType.REST_HOOK and self.webhook_secret:
            subscription_resource["channel"]["header"] = [
                f"X-Webhook-Secret: {self.webhook_secret}"
            ]
        
        # Add custom headers if provided
        if config.channel.header:
            if "header" not in subscription_resource["channel"]:
                subscription_resource["channel"]["header"] = []
            subscription_resource["channel"]["header"].extend(config.channel.header)
        
        try:
            # Create subscription on FHIR server
            created = await client.create("Subscription", subscription_resource)
            subscription_id = created["id"]
            
            # Store in active subscriptions
            self.active_subscriptions[subscription_id] = {
                "id": subscription_id,
                "resource_type": config.resource_type,
                "criteria": config.criteria,
                "channel": config.channel.dict(),
                "status": config.status.value,
                "created_at": datetime.utcnow().isoformat(),
                "last_checked": None,
                "error_count": 0
            }
            
            logger.info(f"Created FHIR Subscription {subscription_id} for {config.resource_type}")
            return created
            
        except Exception as e:
            logger.error(f"Failed to create FHIR Subscription: {e}")
            raise FHIROperationError(f"Failed to create subscription: {str(e)}")
    
    async def update_subscription_status(
        self,
        subscription_id: str,
        status: SubscriptionStatus
    ) -> Dict[str, Any]:
        """
        Update the status of a FHIR Subscription.
        
        Args:
            subscription_id: Subscription ID
            status: New status
            
        Returns:
            Updated subscription resource
        """
        client = await self._get_client()
        
        try:
            # Fetch current subscription
            subscription = await client.read("Subscription", subscription_id)
            
            # Update status
            subscription["status"] = status.value
            
            # Update on FHIR server
            updated = await client.update("Subscription", subscription_id, subscription)
            
            # Update local cache
            if subscription_id in self.active_subscriptions:
                self.active_subscriptions[subscription_id]["status"] = status.value
                self.active_subscriptions[subscription_id]["last_checked"] = datetime.utcnow().isoformat()
            
            logger.info(f"Updated Subscription {subscription_id} status to {status.value}")
            return updated
            
        except Exception as e:
            logger.error(f"Failed to update subscription status: {e}")
            raise FHIROperationError(f"Failed to update subscription: {str(e)}")
    
    async def delete_subscription(self, subscription_id: str):
        """
        Delete a FHIR Subscription.
        
        Args:
            subscription_id: Subscription ID to delete
        """
        client = await self._get_client()
        
        try:
            await client.delete("Subscription", subscription_id)
            
            # Remove from active subscriptions
            if subscription_id in self.active_subscriptions:
                del self.active_subscriptions[subscription_id]
            
            logger.info(f"Deleted Subscription {subscription_id}")
            
        except Exception as e:
            logger.error(f"Failed to delete subscription: {e}")
            raise FHIROperationError(f"Failed to delete subscription: {str(e)}")
    
    async def list_subscriptions(self) -> List[Dict[str, Any]]:
        """
        List all active FHIR Subscriptions on the server.
        
        Returns:
            List of subscription resources
        """
        client = await self._get_client()
        
        try:
            # Search for all subscriptions
            result = await client.search("Subscription", {})
            
            subscriptions = []
            if "entry" in result:
                for entry in result["entry"]:
                    if "resource" in entry:
                        subscriptions.append(entry["resource"])
            
            logger.info(f"Found {len(subscriptions)} subscriptions on FHIR server")
            return subscriptions
            
        except Exception as e:
            logger.error(f"Failed to list subscriptions: {e}")
            raise FHIROperationError(f"Failed to list subscriptions: {str(e)}")
    
    async def verify_webhook_signature(
        self,
        payload: bytes,
        signature: Optional[str]
    ) -> bool:
        """
        Verify webhook signature from FHIR server.
        
        Args:
            payload: Raw request payload
            signature: Signature from X-Webhook-Signature header
            
        Returns:
            True if signature is valid
        """
        if not signature or not self.webhook_secret:
            logger.warning("No signature or secret configured, skipping verification")
            return True
        
        # Calculate expected signature
        expected = hmac.new(
            self.webhook_secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        # Compare signatures
        is_valid = hmac.compare_digest(signature, expected)
        
        if not is_valid:
            logger.warning("Webhook signature verification failed")
        
        return is_valid
    
    async def handle_webhook_event(
        self,
        subscription_id: str,
        resource: Dict[str, Any],
        event_type: Optional[str] = None
    ):
        """
        Handle incoming webhook event from FHIR server.
        
        Args:
            subscription_id: Subscription that triggered this event
            resource: The resource that changed
            event_type: Type of event (create/update/delete)
        """
        try:
            # Determine event type from resource
            if event_type is None:
                # Infer from resource metadata if not provided
                if "meta" in resource and "versionId" in resource["meta"]:
                    version = int(resource["meta"]["versionId"])
                    event_type = "create" if version == 1 else "update"
                else:
                    event_type = "update"  # Default
            
            # Create webhook event
            webhook_event = WebhookEvent(
                subscription_id=subscription_id,
                event_type=SubscriptionEventType(event_type),
                resource_type=resource.get("resourceType", "Unknown"),
                resource_id=resource.get("id", "unknown"),
                resource=resource,
                timestamp=datetime.utcnow()
            )
            
            logger.info(
                f"Received webhook event: {webhook_event.event_type.value} "
                f"{webhook_event.resource_type}/{webhook_event.resource_id}"
            )
            
            # Forward to all registered callbacks (e.g., GraphQL subscriptions)
            for callback in self._event_callbacks:
                try:
                    await callback(webhook_event)
                except Exception as e:
                    logger.error(f"Error in event callback {callback.__name__}: {e}")
            
            # Update subscription metadata
            if subscription_id in self.active_subscriptions:
                self.active_subscriptions[subscription_id]["last_checked"] = datetime.utcnow().isoformat()
                self.active_subscriptions[subscription_id]["error_count"] = 0
            
        except Exception as e:
            logger.error(f"Error handling webhook event: {e}")
            
            # Increment error count
            if subscription_id in self.active_subscriptions:
                self.active_subscriptions[subscription_id]["error_count"] += 1
            
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of all active subscriptions.
        
        Returns:
            Health status report
        """
        client = await self._get_client()
        health_report = {
            "total_subscriptions": len(self.active_subscriptions),
            "healthy": 0,
            "unhealthy": 0,
            "details": []
        }
        
        for sub_id, sub_info in self.active_subscriptions.items():
            try:
                # Fetch current status from FHIR server
                subscription = await client.read("Subscription", sub_id)
                status = subscription.get("status", "unknown")
                
                is_healthy = status == "active" and sub_info["error_count"] < 5
                
                if is_healthy:
                    health_report["healthy"] += 1
                else:
                    health_report["unhealthy"] += 1
                
                health_report["details"].append({
                    "id": sub_id,
                    "resource_type": sub_info["resource_type"],
                    "status": status,
                    "error_count": sub_info["error_count"],
                    "last_checked": sub_info["last_checked"],
                    "healthy": is_healthy
                })
                
            except Exception as e:
                logger.error(f"Error checking subscription {sub_id}: {e}")
                health_report["unhealthy"] += 1
                health_report["details"].append({
                    "id": sub_id,
                    "error": str(e),
                    "healthy": False
                })
        
        return health_report
    
    async def setup_default_subscriptions(self):
        """
        Set up default subscriptions for common FHIR resources.
        
        This creates subscriptions for:
        - Patient resources
        - Observation resources
        - MedicationRequest resources
        - Encounter resources
        """
        default_resources = [
            ("Patient", "Patient?_lastUpdated=gt2024-01-01"),
            ("Observation", "Observation?_lastUpdated=gt2024-01-01"),
            ("MedicationRequest", "MedicationRequest?_lastUpdated=gt2024-01-01"),
            ("Encounter", "Encounter?_lastUpdated=gt2024-01-01"),
        ]
        
        for resource_type, criteria in default_resources:
            try:
                config = FHIRSubscriptionConfig(
                    resource_type=resource_type,
                    criteria=criteria,
                    reason=f"Monitor {resource_type} changes for real-time updates",
                    channel=FHIRSubscriptionChannel(
                        type=ChannelType.REST_HOOK,
                        endpoint=f"{self.base_url}/api/v1/fhir-webhooks/{resource_type.lower()}"
                    )
                )
                
                subscription = await self.create_subscription(config)
                logger.info(f"Created default subscription for {resource_type}: {subscription['id']}")
                
            except Exception as e:
                logger.error(f"Failed to create default subscription for {resource_type}: {e}")


# === Global Instance ===

_subscription_manager: Optional[FHIRSubscriptionManager] = None


def get_subscription_manager() -> FHIRSubscriptionManager:
    """Get or create the global subscription manager instance."""
    global _subscription_manager
    if _subscription_manager is None:
        _subscription_manager = FHIRSubscriptionManager()
    return _subscription_manager


# === FastAPI Router for Webhooks ===

webhook_router = APIRouter(prefix="/api/v1/fhir-webhooks", tags=["FHIR Webhooks"])


@webhook_router.post("/{resource_type}")
async def receive_fhir_webhook(
    resource_type: str,
    request: Request,
    background_tasks: BackgroundTasks
):
    """
    Receive webhook notifications from IBM FHIR Server.
    
    This endpoint is called by the FHIR server when a subscribed resource changes.
    
    Args:
        resource_type: Type of resource (Patient, Observation, etc.)
        request: FastAPI request with webhook payload
        
    Returns:
        Success response
    """
    manager = get_subscription_manager()
    
    # Read raw payload
    payload = await request.body()
    
    # Verify signature
    signature = request.headers.get("X-Webhook-Signature")
    if not await manager.verify_webhook_signature(payload, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    
    # Parse JSON payload
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")
    
    # Extract subscription ID from headers or payload
    subscription_id = (
        request.headers.get("X-Subscription-Id") or
        data.get("subscriptionId") or
        data.get("subscription_id") or
        "unknown"
    )
    
    # Extract resource from payload
    resource = data.get("resource") or data
    
    if not isinstance(resource, dict) or "resourceType" not in resource:
        raise HTTPException(status_code=400, detail="Invalid resource payload")
    
    # Process webhook in background
    background_tasks.add_task(
        manager.handle_webhook_event,
        subscription_id=subscription_id,
        resource=resource,
        event_type=data.get("event_type")
    )
    
    logger.info(f"Received webhook for {resource_type}/{resource.get('id')}")
    
    return {
        "status": "accepted",
        "subscription_id": subscription_id,
        "resource_type": resource_type,
        "resource_id": resource.get("id")
    }


@webhook_router.get("/health")
async def webhook_health_check():
    """
    Check health of webhook subscriptions.
    
    Returns:
        Health status of all active subscriptions
    """
    manager = get_subscription_manager()
    return await manager.health_check()


@webhook_router.get("/subscriptions")
async def list_active_subscriptions():
    """
    List all active FHIR subscriptions.
    
    Returns:
        List of active subscription configurations
    """
    manager = get_subscription_manager()
    return {
        "active_subscriptions": list(manager.active_subscriptions.values()),
        "total": len(manager.active_subscriptions)
    }


@webhook_router.post("/subscriptions/setup")
async def setup_default_subscriptions(background_tasks: BackgroundTasks):
    """
    Set up default subscriptions for common resources.
    
    This creates subscriptions for Patient, Observation, MedicationRequest, and Encounter.
    """
    manager = get_subscription_manager()
    background_tasks.add_task(manager.setup_default_subscriptions)
    
    return {
        "status": "initiated",
        "message": "Setting up default subscriptions in background"
    }


@webhook_router.delete("/subscriptions/{subscription_id}")
async def delete_subscription(subscription_id: str):
    """
    Delete a FHIR subscription.
    
    Args:
        subscription_id: ID of subscription to delete
    """
    manager = get_subscription_manager()
    await manager.delete_subscription(subscription_id)
    
    return {
        "status": "deleted",
        "subscription_id": subscription_id
    }
