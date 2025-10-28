# FHIR Subscription & Real-Time Event Listening Guide

## Overview

The FHIR-MCP server now supports **real-time event listening** from IBM FHIR Server using FHIR R4B Subscriptions. This enables AI agents to receive immediate notifications when FHIR resources change on the server.

## Architecture

```
┌─────────────────┐         ┌──────────────────────┐         ┌──────────────────┐
│  IBM FHIR       │         │   FHIR-MCP Server    │         │   AI Agents      │
│  Server         │         │                      │         │   (Claude, etc.) │
│                 │         │                      │         │                  │
│  - Patient      │─────────│  Webhook Receiver    │─────────│  GraphQL         │
│  - Observation  │  HTTP   │  (REST Hook)         │WebSocket│  Subscriptions   │
│  - Medication   │ POST    │                      │         │                  │
│  - Encounter    │         │  Event Bridge        │         │  - Patient       │
│                 │         │  (Forwarding)        │         │  - Observation   │
│  Subscription   │         │                      │         │  - Medication    │
│  Resources      │         │  GraphQL Pub/Sub     │         │  - Notifications │
└─────────────────┘         └──────────────────────┘         └──────────────────┘
        │                              │
        │  Creates Subscription        │
        │◄─────────────────────────────│
        │  via FHIR API                │
```

## Components

### 1. FHIR Subscription Manager (`fhir_subscription_manager.py`)
- Creates FHIR Subscription resources on IBM FHIR Server
- Receives webhook notifications
- Validates webhook signatures
- Manages subscription lifecycle

### 2. Event Bridge (`fhir_subscription_bridge.py`)
- Forwards FHIR server events to GraphQL subscriptions
- Enables AI agents to receive real-time updates
- Handles event type mapping

### 3. Webhook Endpoints
- `POST /api/v1/fhir-webhooks/{resource_type}` - Receive FHIR events
- `GET /api/v1/fhir-webhooks/health` - Health check
- `GET /api/v1/fhir-webhooks/subscriptions` - List subscriptions
- `POST /api/v1/fhir-webhooks/subscriptions/setup` - Setup defaults
- `DELETE /api/v1/fhir-webhooks/subscriptions/{id}` - Delete subscription

## Configuration

### Environment Variables

Add to your `.env` file:

```bash
# FHIR Subscription Settings
FHIR_SUBSCRIPTION_ENABLED=true
FHIR_SUBSCRIPTION_AUTO_SETUP=true
FHIR_WEBHOOK_SECRET=your-secure-webhook-secret-here

# Specify which resources to monitor
FHIR_SUBSCRIPTION_RESOURCES=Patient,Observation,MedicationRequest,Encounter

# MCP Base URL (for webhook callbacks)
MCP_BASE_URL=https://your-mcp-server.com
```

### Security Configuration

**Important**: Set a strong webhook secret to validate that webhook calls come from your FHIR server:

```bash
# Generate a secure secret
openssl rand -hex 32

# Add to .env
FHIR_WEBHOOK_SECRET=<generated-secret>
```

## IBM FHIR Server Setup

### Step 1: Check FHIR Server Capabilities

Verify your IBM FHIR Server supports Subscriptions:

```bash
curl https://devfhirsource.docsteth.com/metadata \
  | jq '.rest[0].resource[] | select(.type=="Subscription")'
```

Expected response:
```json
{
  "type": "Subscription",
  "interaction": [
    {"code": "create"},
    {"code": "read"},
    {"code": "update"},
    {"code": "delete"}
  ]
}
```

### Step 2: Configure IBM FHIR Server

Your IBM FHIR Server needs to support **rest-hook** channel type. Check the server configuration:

**For IBM FHIR Server:**

1. Edit `fhir-server-config.json`:
```json
{
  "fhirServer": {
    "notifications": {
      "common": {
        "includeResourceTypes": [
          "Patient",
          "Observation",
          "MedicationRequest",
          "Encounter"
        ]
      },
      "websocket": {
        "enabled": false
      },
      "kafka": {
        "enabled": false
      }
    }
  }
}
```

2. Ensure webhook notifications are enabled in your server's security policy.

3. If your server has a firewall, whitelist your MCP server IP address.

### Step 3: Expose MCP Webhook Endpoint

Make sure your MCP server webhook endpoint is accessible from the IBM FHIR Server:

**Option A: Public URL (Production)**
```bash
# Use a reverse proxy (Nginx, Caddy) with HTTPS
https://your-mcp-server.com/api/v1/fhir-webhooks/patient
```

**Option B: ngrok (Development)**
```bash
# Start ngrok tunnel
ngrok http 8080

# Use the ngrok URL in your subscription
https://abc123.ngrok.io/api/v1/fhir-webhooks/patient
```

**Option C: Direct IP (if servers on same network)**
```bash
http://10.0.1.100:8080/api/v1/fhir-webhooks/patient
```

## Usage

### Automatic Setup (Recommended)

The MCP server automatically creates subscriptions on startup if configured:

```python
# In .env
FHIR_SUBSCRIPTION_ENABLED=true
FHIR_SUBSCRIPTION_AUTO_SETUP=true
```

Then start the server:
```bash
uvicorn src.fhir_mcp.main:app --reload
```

Check the logs for:
```
✅ FHIR Subscription System initialized
✅ Created subscription for Patient
✅ Created subscription for Observation
...
```

### Manual Subscription Creation

Create subscriptions via API:

```bash
curl -X POST http://localhost:8080/api/v1/fhir-webhooks/subscriptions/setup
```

Or programmatically:

```python
from fhir_mcp.fhir_subscription_manager import (
    FHIRSubscriptionManager,
    FHIRSubscriptionConfig,
    FHIRSubscriptionChannel,
    ChannelType
)

manager = FHIRSubscriptionManager()

config = FHIRSubscriptionConfig(
    resource_type="Patient",
    criteria="Patient?active=true",
    reason="Monitor active patients for real-time updates",
    channel=FHIRSubscriptionChannel(
        type=ChannelType.REST_HOOK,
        endpoint="https://your-mcp-server.com/api/v1/fhir-webhooks/patient"
    )
)

subscription = await manager.create_subscription(config)
print(f"Created subscription: {subscription['id']}")
```

### Verify Subscriptions

Check active subscriptions:

```bash
# Via API
curl http://localhost:8080/api/v1/fhir-webhooks/subscriptions

# Via FHIR Server
curl https://devfhirsource.docsteth.com/Subscription
```

### Monitor Health

Check subscription health:

```bash
curl http://localhost:8080/api/v1/fhir-webhooks/health
```

Response:
```json
{
  "total_subscriptions": 4,
  "healthy": 4,
  "unhealthy": 0,
  "details": [
    {
      "id": "subscription-123",
      "resource_type": "Patient",
      "status": "active",
      "error_count": 0,
      "last_checked": "2025-10-16T12:30:00Z",
      "healthy": true
    }
  ]
}
```

## Event Flow

### 1. Resource Changes on IBM FHIR Server

```bash
# Create a new patient on IBM FHIR Server
curl -X POST https://devfhirsource.docsteth.com/Patient \
  -H "Content-Type: application/fhir+json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "resourceType": "Patient",
    "active": true,
    "name": [{
      "given": ["John"],
      "family": "Doe"
    }]
  }'
```

### 2. IBM FHIR Server Sends Webhook

IBM FHIR Server automatically POSTs to your webhook endpoint:

```http
POST /api/v1/fhir-webhooks/patient HTTP/1.1
Host: your-mcp-server.com
Content-Type: application/fhir+json
X-Webhook-Secret: your-webhook-secret
X-Subscription-Id: subscription-123

{
  "resourceType": "Patient",
  "id": "patient-456",
  "active": true,
  "name": [{
    "given": ["John"],
    "family": "Doe"
  }],
  "meta": {
    "versionId": "1",
    "lastUpdated": "2025-10-16T12:30:00Z"
  }
}
```

### 3. MCP Server Forwards to GraphQL Subscriptions

The event is automatically forwarded to GraphQL subscribers:

```graphql
# AI Agent's subscription receives the event
subscription {
  patientEvents {
    eventType  # "CREATED"
    patient {
      id       # "patient-456"
      name {
        given  # ["John"]
        family # "Doe"
      }
    }
    timestamp  # "2025-10-16T12:30:00Z"
  }
}
```

### 4. AI Agent Responds

The AI agent can now react to the event in real-time:

```python
# AI Agent code
async for event in graphql_client.subscribe(patient_events_subscription):
    patient = event.data.patientEvents.patient
    
    # AI agent logic
    if patient.name.family == "Doe":
        await send_notification(f"New patient {patient.name.given[0]} registered")
        await perform_onboarding_workflow(patient.id)
```

## Testing

### Test Webhook Locally

Use a test script to simulate FHIR server webhooks:

```python
import httpx
import json

async def test_webhook():
    payload = {
        "resourceType": "Patient",
        "id": "test-patient-123",
        "active": true,
        "name": [{"given": ["Test"], "family": "Patient"}]
    }
    
    response = await httpx.post(
        "http://localhost:8080/api/v1/fhir-webhooks/patient",
        json=payload,
        headers={
            "X-Subscription-Id": "test-subscription",
            "X-Webhook-Secret": "your-webhook-secret"
        }
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

asyncio.run(test_webhook())
```

### Test with GraphQL Subscription

Open GraphiQL at `http://localhost:8080/graphql` and run:

```graphql
subscription {
  resourceEvents(
    resourceTypes: ["Patient"]
    eventTypes: [CREATED, UPDATED]
  ) {
    eventType
    resourceType
    resourceId
    resource
    timestamp
    metadata
  }
}
```

Then create a patient on IBM FHIR Server and watch the event arrive in real-time!

## Troubleshooting

### Problem: No Events Received

**Check:**
1. Subscription is active on FHIR server:
   ```bash
   curl https://devfhirsource.docsteth.com/Subscription/{id}
   ```

2. Webhook endpoint is accessible:
   ```bash
   curl -X POST http://your-mcp-server.com/api/v1/fhir-webhooks/patient \
     -H "Content-Type: application/json" \
     -d '{"test": "data"}'
   ```

3. Firewall allows connections from FHIR server IP

4. Check MCP server logs:
   ```bash
   tail -f fhir-mcp.log | grep webhook
   ```

### Problem: Webhook Signature Verification Failed

**Solution:**
- Ensure `FHIR_WEBHOOK_SECRET` matches on both servers
- Check that IBM FHIR Server is sending the signature header
- Verify the signature algorithm matches (SHA-256)

### Problem: Subscription Creation Failed

**Check:**
1. FHIR server supports Subscriptions:
   ```bash
   curl https://devfhirsource.docsteth.com/metadata | jq '.rest[0].resource[] | select(.type=="Subscription")'
   ```

2. Authentication token has permission to create Subscriptions

3. MCP_BASE_URL is correctly configured

4. Check FHIR server logs for errors

### Problem: Too Many Events

**Solution:**
Refine subscription criteria:

```python
# Instead of all patients
criteria="Patient"  # ❌ Too broad

# Filter by active status
criteria="Patient?active=true"  # ✅ Better

# Filter by last updated
criteria="Patient?_lastUpdated=gt2025-10-15"  # ✅ Even better

# Combine filters
criteria="Patient?active=true&_lastUpdated=gt2025-10-15"  # ✅ Most specific
```

## Advanced Configuration

### Custom Subscription Criteria

```python
# Monitor high-risk observations
config = FHIRSubscriptionConfig(
    resource_type="Observation",
    criteria="Observation?code=http://loinc.org|29463-7&value-quantity=gt140",
    reason="Alert on high blood pressure readings"
)

# Monitor specific patient
config = FHIRSubscriptionConfig(
    resource_type="Observation",
    criteria="Observation?subject=Patient/12345",
    reason="Monitor all observations for patient 12345"
)

# Monitor recent encounters
config = FHIRSubscriptionConfig(
    resource_type="Encounter",
    criteria="Encounter?status=in-progress&_lastUpdated=gt2025-10-16",
    reason="Track active encounters"
)
```

### Custom Event Processing

Register custom callbacks:

```python
from fhir_mcp.fhir_subscription_manager import get_subscription_manager

async def my_custom_handler(webhook_event):
    """Custom handler for FHIR events."""
    print(f"Received: {webhook_event.resource_type}/{webhook_event.resource_id}")
    
    # Your custom logic
    if webhook_event.resource_type == "Observation":
        await check_for_critical_values(webhook_event.resource)

manager = get_subscription_manager()
manager.register_event_callback(my_custom_handler)
```

### WebSocket Channel (Alternative to REST Hook)

If your IBM FHIR Server supports WebSocket subscriptions:

```python
config = FHIRSubscriptionConfig(
    resource_type="Patient",
    criteria="Patient?active=true",
    reason="Monitor via WebSocket",
    channel=FHIRSubscriptionChannel(
        type=ChannelType.WEBSOCKET,
        endpoint="wss://your-mcp-server.com/fhir-websocket"
    )
)
```

## Production Deployment

### HTTPS Configuration

Always use HTTPS in production:

```nginx
# Nginx configuration
server {
    listen 443 ssl;
    server_name your-mcp-server.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location /api/v1/fhir-webhooks/ {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Load Balancing

For high availability:

```yaml
# docker-compose.yml
version: '3.8'
services:
  mcp-server-1:
    image: fhir-mcp:latest
    environment:
      - MCP_BASE_URL=https://mcp1.example.com
  
  mcp-server-2:
    image: fhir-mcp:latest
    environment:
      - MCP_BASE_URL=https://mcp2.example.com
  
  load-balancer:
    image: nginx:latest
    ports:
      - "443:443"
```

### Monitoring

Set up monitoring for:
- Subscription health endpoint
- Webhook error rates
- Event processing latency
- Queue depths

```python
# Add Prometheus metrics
from prometheus_client import Counter, Histogram

webhook_events_received = Counter(
    'fhir_webhook_events_received_total',
    'Total FHIR webhook events received',
    ['resource_type', 'event_type']
)

webhook_processing_duration = Histogram(
    'fhir_webhook_processing_seconds',
    'Time spent processing webhook events'
)
```

## Summary

The FHIR Subscription system provides **real-time event streaming** from IBM FHIR Server to AI agents:

✅ **Real-Time**: Events delivered immediately when resources change  
✅ **Secure**: Webhook signature validation  
✅ **Scalable**: Handles high event volumes  
✅ **Flexible**: Custom subscription criteria  
✅ **Integrated**: Seamlessly forwards to GraphQL subscriptions  
✅ **Monitored**: Health checks and error tracking  

**Result**: AI agents get instant notifications of FHIR resource changes, enabling real-time clinical decision support and automated workflows.

## Next Steps

1. ✅ Configure environment variables
2. ✅ Set up IBM FHIR Server subscriptions
3. ✅ Test webhook endpoint
4. ✅ Monitor subscription health
5. ✅ Build AI agent workflows using real-time events

For more information, see:
- [GraphQL Subscriptions Guide](./GRAPHQL_SUBSCRIPTIONS_GUIDE.md)
- [FHIR R4B Subscription Specification](https://hl7.org/fhir/R4B/subscription.html)
- [IBM FHIR Server Documentation](https://ibm.github.io/FHIR/)
