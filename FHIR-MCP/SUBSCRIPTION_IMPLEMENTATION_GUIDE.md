# Real-Time Subscription Support Implementation Guide
**Date**: October 15, 2025  
**Feature**: FHIR R5 Subscription Framework  
**Status**: Ready for Implementation

---

## 📋 Overview

This document provides implementation guidance for adding complete FHIR R5 subscription support to FHIR-MCP, enabling real-time notifications for resource changes.

---

## 🎯 Implementation Plan

### Phase 1: Core Subscription Operations (2-3 hours)
Add 10 subscription operations to `src/fhir_mcp/tools/core.py`

### Phase 2: Tool Registration (30 minutes)
Register tools in `src/fhir_mcp/main.py` TOOLS dictionary

### Phase 3: Real-Time Infrastructure (2-3 hours)
Implement WebSocket and SSE endpoints

### Phase 4: Testing (1-2 hours)
Create comprehensive subscription tests

---

## 📝 Phase 1: Core Operations

### File: `src/fhir_mcp/tools/core.py`

Add these imports at the top:

```python
from ..schemas.fhir_schemas import (
    CreateSubscriptionTopicInput,
    SearchSubscriptionTopicInput,
    CreateSubscriptionInput,
    SearchSubscriptionInput
)
```

Add these operations at the end of the file (before the last line):

```python

# =============================================================================
# Subscription Operations (FHIR R5)
# =============================================================================

async def create_subscription_topic(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new SubscriptionTopic resource defining what events can be subscribed to.
    
    SubscriptionTopic defines the triggers and filters for subscriptions.
    """
    data = CreateSubscriptionTopicInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("SubscriptionTopic", resource)


async def search_subscription_topics(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for SubscriptionTopic resources.
    
    Search parameters:
    - url: Canonical URL of the subscription topic
    - status: active | draft | retired
    - resource: Resource type the topic applies to
    """
    data = SearchSubscriptionTopicInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("SubscriptionTopic", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"subscriptionTopics": entries}


async def read_subscription_topic(id: str) -> Dict[str, Any]:
    """Read a SubscriptionTopic resource by ID."""
    return await read_resource("SubscriptionTopic", id)


async def update_subscription_topic(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing SubscriptionTopic resource."""
    return await update_resource("SubscriptionTopic", id, payload)


async def delete_subscription_topic(id: str) -> None:
    """Delete a SubscriptionTopic resource."""
    await delete_resource("SubscriptionTopic", id)


async def create_subscription(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new Subscription resource to receive notifications.
    
    Subscription registers interest in a specific SubscriptionTopic.
    When the topic's criteria are met, notifications are sent to the endpoint.
    
    Args:
        payload: Subscription data including:
            - status: requested | active | error | off
            - topic: Reference to SubscriptionTopic
            - reason: Human description of why subscription created
            - channelType: rest-hook | websocket | email | message
            - endpoint: Where to send notifications
            - content: empty | id-only | full-resource
            - heartbeat: Max time between notifications (seconds)
    """
    data = CreateSubscriptionInput(**payload)
    resource = data.model_dump(exclude_none=True)
    return await fhir_post("Subscription", resource)


async def search_subscriptions(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Search for Subscription resources.
    
    Search parameters:
    - status: requested | active | error | off
    - topic: Reference to SubscriptionTopic
    - type: Channel type (rest-hook, websocket, etc.)
    """
    data = SearchSubscriptionInput(**payload)
    params = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    bundle = await fhir_get("Subscription", params)
    entries = [e.get("resource") for e in bundle.get("entry", [])]
    return {"subscriptions": entries}


async def read_subscription(id: str) -> Dict[str, Any]:
    """Read a Subscription resource by ID."""
    return await read_resource("Subscription", id)


async def update_subscription(id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing Subscription resource.
    
    Common updates:
    - Change status (activate, deactivate, mark as error)
    - Update endpoint
    - Modify notification settings
    """
    return await update_resource("Subscription", id, payload)


async def delete_subscription(id: str) -> None:
    """Delete a Subscription resource (unsubscribe)."""
    await delete_resource("Subscription", id)


async def get_subscription_status(id: str) -> Dict[str, Any]:
    """Get current status of a Subscription using $status operation.
    
    Returns SubscriptionStatus resource with:
    - Current subscription state
    - Error messages if any
    - Event counts (sent, delivered, errors)
    - Latest event information
    """
    return await fhir_get(f"Subscription/{id}/$status", {})


async def get_subscription_events(id: str, count: int = 10) -> Dict[str, Any]:
    """Get recent notification events for a Subscription using $events operation.
    
    Returns Bundle with SubscriptionStatus entries for recent events.
    
    Args:
        id: Subscription ID
        count: Number of recent events to return (default 10)
    """
    return await fhir_get(f"Subscription/{id}/$events", {"_count": count})

```

---

## 🔧 Phase 2: Tool Registration

### File: `src/fhir_mcp/main.py`

Add these imports at the top (with other imports):

```python
from .tools.core import (
    # ... existing imports ...
    create_subscription_topic, search_subscription_topics, read_subscription_topic, 
    update_subscription_topic, delete_subscription_topic,
    create_subscription, search_subscriptions, read_subscription, 
    update_subscription, delete_subscription,
    get_subscription_status, get_subscription_events
)
from .schemas import fhir_schemas
```

Add to TOOLS dictionary (after ChargeItem tools):

```python
    # SubscriptionTopic Operations
    "createSubscriptionTopic": {
        "func": create_subscription_topic,
        "description": "Create a new SubscriptionTopic defining events that can be subscribed to",
        "input_schema": fhir_schemas.CreateSubscriptionTopicInput.model_json_schema()
    },
    "searchSubscriptionTopics": {
        "func": search_subscription_topics,
        "description": "Search for SubscriptionTopic resources",
        "input_schema": fhir_schemas.SearchSubscriptionTopicInput.model_json_schema()
    },
    "readSubscriptionTopic": {
        "func": lambda p: read_subscription_topic(p["id"]),
        "description": "Read a SubscriptionTopic by ID",
        "input_schema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}
    },
    "updateSubscriptionTopic": {
        "func": lambda p: update_subscription_topic(p["id"], p["data"]),
        "description": "Update an existing SubscriptionTopic",
        "input_schema": {"type": "object", "properties": {"id": {"type": "string"}, "data": {"type": "object"}}, "required": ["id", "data"]}
    },
    "deleteSubscriptionTopic": {
        "func": lambda p: delete_subscription_topic(p["id"]),
        "description": "Delete a SubscriptionTopic",
        "input_schema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}
    },

    # Subscription Operations
    "createSubscription": {
        "func": create_subscription,
        "description": "Create a new Subscription to receive real-time notifications",
        "input_schema": fhir_schemas.CreateSubscriptionInput.model_json_schema()
    },
    "searchSubscriptions": {
        "func": search_subscriptions,
        "description": "Search for Subscription resources",
        "input_schema": fhir_schemas.SearchSubscriptionInput.model_json_schema()
    },
    "readSubscription": {
        "func": lambda p: read_subscription(p["id"]),
        "description": "Read a Subscription by ID",
        "input_schema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}
    },
    "updateSubscription": {
        "func": lambda p: update_subscription(p["id"], p["data"]),
        "description": "Update an existing Subscription (e.g., change status, endpoint)",
        "input_schema": {"type": "object", "properties": {"id": {"type": "string"}, "data": {"type": "object"}}, "required": ["id", "data"]}
    },
    "deleteSubscription": {
        "func": lambda p: delete_subscription(p["id"]),
        "description": "Delete a Subscription (unsubscribe from notifications)",
        "input_schema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}
    },
    "getSubscriptionStatus": {
        "func": lambda p: get_subscription_status(p["id"]),
        "description": "Get current status and error information for a Subscription",
        "input_schema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}
    },
    "getSubscriptionEvents": {
        "func": lambda p: get_subscription_events(p["id"], p.get("count", 10)),
        "description": "Get recent notification events for a Subscription",
        "input_schema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "count": {"type": "integer", "default": 10, "description": "Number of recent events"}
            },
            "required": ["id"]
        }
    },
```

---

## 🌐 Phase 3: Real-Time Infrastructure (Optional but Recommended)

### WebSocket Endpoint

Add to `main.py`:

```python
from fastapi import WebSocket, WebSocketDisconnect
import asyncio
import json

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.subscriptions: Dict[str, List[str]] = {}  # subscription_id -> [client_ids]

    async def connect(self, client_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        self.active_connections.pop(client_id, None)
        # Remove client from all subscriptions
        for sub_id in self.subscriptions:
            if client_id in self.subscriptions[sub_id]:
                self.subscriptions[sub_id].remove(client_id)

    async def send_notification(self, client_id: str, message: dict):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)

    async def broadcast_to_subscription(self, subscription_id: str, notification: dict):
        if subscription_id in self.subscriptions:
            for client_id in self.subscriptions[subscription_id]:
                await self.send_notification(client_id, notification)

manager = ConnectionManager()

@app.websocket("/ws/subscriptions/{client_id}")
async def websocket_subscription_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time subscription notifications."""
    await manager.connect(client_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # Handle subscription registration
            if data.get("action") == "subscribe":
                subscription_id = data.get("subscription_id")
                if subscription_id:
                    if subscription_id not in manager.subscriptions:
                        manager.subscriptions[subscription_id] = []
                    manager.subscriptions[subscription_id].append(client_id)
                    await websocket.send_json({
                        "type": "subscribed",
                        "subscription_id": subscription_id
                    })
            elif data.get("action") == "unsubscribe":
                subscription_id = data.get("subscription_id")
                if subscription_id and subscription_id in manager.subscriptions:
                    if client_id in manager.subscriptions[subscription_id]:
                        manager.subscriptions[subscription_id].remove(client_id)
                    await websocket.send_json({
                        "type": "unsubscribed",
                        "subscription_id": subscription_id
                    })
    except WebSocketDisconnect:
        manager.disconnect(client_id)
```

### Server-Sent Events (SSE) Endpoint

```python
from fastapi.responses import StreamingResponse
import asyncio

@app.get("/sse/subscriptions/{subscription_id}")
async def sse_subscription_endpoint(subscription_id: str):
    """Server-Sent Events endpoint for subscription notifications."""
    
    async def event_stream():
        try:
            while True:
                # Check for new events (implement your logic here)
                # For now, send heartbeat every 30 seconds
                await asyncio.sleep(30)
                yield f"event: heartbeat\ndata: {json.dumps({'timestamp': datetime.now().isoformat()})}\n\n"
        except asyncio.CancelledError:
            yield "event: close\ndata: Connection closed\n\n"
    
    return StreamingResponse(event_stream(), media_type="text/event-stream")
```

---

## 🧪 Phase 4: Testing

### File: `tests/test_subscriptions.py`

```python
"""Unit tests for Subscription operations."""

import pytest
from unittest.mock import AsyncMock, patch
from src.fhir_mcp.tools.core import (
    create_subscription_topic, search_subscription_topics,
    create_subscription, search_subscriptions,
    get_subscription_status, get_subscription_events
)


class TestSubscriptionTopicOperations:
    """Test SubscriptionTopic operations."""

    @pytest.mark.asyncio
    async def test_create_subscription_topic(self):
        """Test creating a SubscriptionTopic."""
        payload = {
            "url": "http://example.org/topics/patient-update",
            "title": "Patient Update Notifications",
            "status": "active",
            "resourceTrigger": [{
                "resource": "Patient",
                "fhirPathCriteria": "Patient.birthDate.exists()"
            }]
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "SubscriptionTopic", "id": "topic-1", **payload}
            result = await create_subscription_topic(payload)
            
            assert result["resourceType"] == "SubscriptionTopic"
            assert result["id"] == "topic-1"

    @pytest.mark.asyncio
    async def test_search_subscription_topics(self):
        """Test searching SubscriptionTopic resources."""
        payload = {"status": "active"}
        
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [{"resource": {"resourceType": "SubscriptionTopic", "id": "topic-1"}}]
            }
            result = await search_subscription_topics(payload)
            
            assert "subscriptionTopics" in result
            assert len(result["subscriptionTopics"]) == 1


class TestSubscriptionOperations:
    """Test Subscription operations."""

    @pytest.mark.asyncio
    async def test_create_subscription(self):
        """Test creating a Subscription."""
        payload = {
            "status": "requested",
            "reason": "Monitor patient updates",
            "topic": "http://example.org/topics/patient-update",
            "channelType": "rest-hook",
            "endpoint": "https://my-app.com/notifications",
            "content": "full-resource"
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "Subscription", "id": "sub-1", **payload}
            result = await create_subscription(payload)
            
            assert result["resourceType"] == "Subscription"
            assert result["channelType"] == "rest-hook"

    @pytest.mark.asyncio
    async def test_get_subscription_status(self):
        """Test getting subscription status."""
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "SubscriptionStatus",
                "status": "active",
                "eventsInNotification": 42
            }
            result = await get_subscription_status("sub-1")
            
            assert result["resourceType"] == "SubscriptionStatus"
            assert result["status"] == "active"

    @pytest.mark.asyncio
    async def test_get_subscription_events(self):
        """Test getting subscription events."""
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [
                    {"resource": {"resourceType": "SubscriptionStatus", "eventsSinceSubscriptionStart": 5}}
                ]
            }
            result = await get_subscription_events("sub-1", count=5)
            
            assert result["resourceType"] == "Bundle"
            assert len(result["entry"]) > 0
```

---

## 📊 Expected Tool Count After Implementation

**Current**: 82 tools  
**After Adding Subscriptions**: **94 tools**

New Tools (12):
- createSubscriptionTopic
- searchSubscriptionTopics
- readSubscriptionTopic
- updateSubscriptionTopic
- deleteSubscriptionTopic
- createSubscription
- searchSubscriptions
- readSubscription
- updateSubscription
- deleteSubscription
- getSubscriptionStatus
- getSubscriptionEvents

---

## ✅ Verification Checklist

After implementation, verify:

```bash
# 1. Check tool count
curl -s http://localhost:8000/.well-known/mcp | jq '.tools | length'
# Expected: 94

# 2. Verify subscription tools
curl -s http://localhost:8000/.well-known/mcp | jq '.tools | keys | map(select(. | contains("Subscription")))'
# Expected: 12 tools

# 3. Run tests
python3 -m pytest tests/test_subscriptions.py -v

# 4. Test creating a subscription
curl -X POST http://localhost:8000/mcp/createSubscription \
  -H "Content-Type: application/json" \
  -d '{
    "status": "requested",
    "reason": "Test subscription",
    "topic": "http://example.org/topics/test",
    "channelType": "rest-hook",
    "endpoint": "https://example.com/notify"
  }'
```

---

## 🚀 Benefits of Full Subscription Support

1. **Real-Time Notifications**: Clients receive immediate updates when resources change
2. **Reduced Polling**: Eliminates need for constant polling, reducing server load
3. **FHIR R5 Compliance**: Implements latest subscription framework
4. **Flexible Delivery**: Supports multiple channel types (REST hooks, WebSocket, SSE)
5. **Event History**: Track and retrieve notification history
6. **Status Monitoring**: Real-time subscription health and error reporting

---

## 📚 References

- [FHIR R5 Subscriptions](https://hl7.org/fhir/R5/subscription.html)
- [FHIR R5 SubscriptionTopic](https://hl7.org/fhir/R5/subscriptiontopic.html)
- [WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
- [Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)

