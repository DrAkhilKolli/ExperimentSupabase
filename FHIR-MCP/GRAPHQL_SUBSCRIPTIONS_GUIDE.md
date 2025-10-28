# GraphQL Subscriptions Guide

## Overview

FHIR-MCP provides real-time WebSocket-based subscriptions for monitoring FHIR resource changes. This enables building reactive applications that respond instantly to data updates.

## Features

- **Real-Time Updates**: WebSocket-based subscriptions for instant notifications
- **Resource Events**: Monitor create, update, and delete operations
- **Filtering**: Filter by resource type, event type, patient ID, and more
- **Multiple Channels**: Subscribe to specific resources or all changes
- **Custom Notifications**: System-wide alerts and notifications
- **Production-Ready**: In-memory broker with Redis/Kafka support ready

## Architecture

```
┌─────────────────┐
│   GraphQL       │
│   Mutations     │◄─── Create/Update/Delete
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Event Broker   │◄─── Publish Events
│  (Pub/Sub)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Subscriptions  │───► WebSocket
│   (Clients)     │     Connections
└─────────────────┘
```

## Quick Start

### 1. Connect to GraphQL WebSocket

```javascript
// Using graphql-ws client
import { createClient } from 'graphql-ws';

const client = createClient({
  url: 'ws://localhost:8080/graphql',
  connectionParams: {
    authorization: 'Bearer YOUR_JWT_TOKEN',
  },
});
```

### 2. Subscribe to Patient Events

```graphql
subscription {
  patientEvents(
    patientId: "patient-123"
    eventTypes: [CREATED, UPDATED]
  ) {
    eventType
    patient {
      id
      name {
        given
        family
      }
    }
    patientId
    timestamp
  }
}
```

### 3. Subscribe to All Resource Events

```graphql
subscription {
  resourceEvents(
    resourceTypes: ["Patient", "Observation"]
    eventTypes: [CREATED, UPDATED, DELETED]
  ) {
    eventType
    resourceType
    resourceId
    resource
    timestamp
  }
}
```

## Available Subscriptions

### 1. `resourceEvents`

Subscribe to events for any FHIR resource with flexible filtering.

**Parameters:**
- `resourceTypes: [String!]` - Filter by resource types (e.g., ["Patient", "Observation"])
- `eventTypes: [ResourceEventType!]` - Filter by event types (CREATED, UPDATED, DELETED, ALL)
- `patientId: String` - Filter events for a specific patient

**Example:**

```graphql
subscription WatchPatientData {
  resourceEvents(
    resourceTypes: ["Observation", "Condition", "MedicationRequest"]
    eventTypes: [CREATED, UPDATED]
    patientId: "patient-123"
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

**Response:**

```json
{
  "eventType": "CREATED",
  "resourceType": "Observation",
  "resourceId": "obs-456",
  "resource": {
    "resourceType": "Observation",
    "id": "obs-456",
    "status": "final",
    "code": {
      "coding": [{
        "system": "http://loinc.org",
        "code": "8867-4",
        "display": "Heart rate"
      }]
    },
    "valueQuantity": {
      "value": 120,
      "unit": "bpm"
    }
  },
  "timestamp": "2025-10-16T12:30:45Z"
}
```

### 2. `patientEvents`

Subscribe specifically to Patient resource changes.

**Parameters:**
- `patientId: String` - Specific patient ID (optional)
- `eventTypes: [ResourceEventType!]` - Filter by event types

**Example:**

```graphql
subscription WatchPatient {
  patientEvents(
    patientId: "patient-123"
    eventTypes: [UPDATED]
  ) {
    eventType
    patient {
      id
      name {
        given
        family
      }
      birthDate
      gender
    }
    timestamp
    eventData
  }
}
```

### 3. `observationEvents`

Subscribe to Observation events with critical value filtering.

**Parameters:**
- `patientId: String` - Filter by patient ID
- `criticalOnly: Boolean` - Only show critical observations

**Example:**

```graphql
subscription WatchCriticalVitals {
  observationEvents(
    patientId: "patient-123"
    criticalOnly: true
  ) {
    eventType
    observation {
      id
      code {
        text
      }
      valueQuantity {
        value
        unit
      }
      interpretation {
        text
      }
    }
    critical
    timestamp
  }
}
```

### 4. `medicationEvents`

Subscribe to MedicationRequest changes.

**Parameters:**
- `patientId: String` - Filter by patient ID
- `statuses: [String!]` - Filter by medication status (e.g., ["active", "completed"])

**Example:**

```graphql
subscription WatchMedications {
  medicationEvents(
    patientId: "patient-123"
    statuses: ["active", "on-hold"]
  ) {
    eventType
    medication {
      id
      status
      medicationCodeableConcept {
        text
      }
      dosageInstruction {
        text
      }
    }
    status
    timestamp
  }
}
```

### 5. `encounterEvents`

Subscribe to Encounter events (admissions, discharges).

**Parameters:**
- `patientId: String` - Filter by patient ID
- `statuses: [String!]` - Filter by encounter status

**Example:**

```graphql
subscription WatchAdmissions {
  encounterEvents(
    statuses: ["in-progress", "finished"]
  ) {
    eventType
    encounter {
      id
      status
      class_field {
        code
        display
      }
      period {
        start
        end
      }
    }
    patientId
    timestamp
  }
}
```

### 6. `notifications`

Subscribe to system notifications and alerts.

**Parameters:**
- `severities: [String!]` - Filter by severity (info, warning, error, critical)

**Example:**

```graphql
subscription SystemAlerts {
  notifications(severities: ["warning", "error", "critical"]) {
    eventType
    title
    message
    severity
    resourceType
    resourceId
    timestamp
    data
  }
}
```

## Client Implementation Examples

### JavaScript/TypeScript (React)

```typescript
import { useSubscription } from '@apollo/client';
import { gql } from '@apollo/client';

const PATIENT_EVENTS_SUBSCRIPTION = gql`
  subscription OnPatientChange($patientId: String!) {
    patientEvents(patientId: $patientId, eventTypes: [UPDATED]) {
      eventType
      patient {
        id
        name {
          given
          family
        }
      }
      timestamp
    }
  }
`;

function PatientMonitor({ patientId }) {
  const { data, loading } = useSubscription(
    PATIENT_EVENTS_SUBSCRIPTION,
    { variables: { patientId } }
  );

  if (data?.patientEvents) {
    console.log('Patient updated:', data.patientEvents);
  }

  return <div>{/* Your UI */}</div>;
}
```

### Python (using gql)

```python
from gql import gql, Client
from gql.transport.websockets import WebsocketsTransport

transport = WebsocketsTransport(
    url="ws://localhost:8080/graphql",
    headers={"Authorization": "Bearer YOUR_TOKEN"}
)

client = Client(transport=transport)

subscription = gql("""
    subscription {
        observationEvents(criticalOnly: true) {
            eventType
            observation {
                id
                code { text }
                valueQuantity { value unit }
            }
            critical
            timestamp
        }
    }
""")

async for result in client.subscribe_async(subscription):
    print(f"Critical observation: {result}")
```

### cURL/WebSocket CLI

```bash
# Install websocat
brew install websocat

# Connect and subscribe
websocat ws://localhost:8080/graphql \
  --header "Authorization: Bearer YOUR_TOKEN"

# Send subscription
{"type":"connection_init","payload":{}}
{"id":"1","type":"subscribe","payload":{"query":"subscription { patientEvents { eventType patientId timestamp } }"}}
```

## Event Publishing

### Automatic Publishing

All GraphQL mutations automatically publish events:

```graphql
mutation CreatePatient {
  createPatient(input: {
    name: [{
      given: ["John"]
      family: "Doe"
    }]
    gender: "male"
  }) {
    id
    name { given family }
  }
}

# This automatically publishes a CREATED event to:
# - patient_events channel
# - all_resources channel
```

### Manual Publishing (Python)

```python
from fhir_mcp.graphql_subscriptions import (
    publish_resource_created,
    publish_resource_updated,
    publish_resource_deleted,
    publish_notification
)

# Publish resource event
await publish_resource_created(
    resource_type="Observation",
    resource_id="obs-789",
    resource={
        "resourceType": "Observation",
        "id": "obs-789",
        "status": "final",
        ...
    }
)

# Publish notification
await publish_notification(
    title="Critical Value Alert",
    message="Patient has critically high blood pressure",
    severity="critical",
    resource_type="Observation",
    resource_id="obs-789",
    data={"value": 180, "unit": "mmHg"}
)
```

## Filtering and Performance

### Best Practices

1. **Use Specific Filters**: Always filter by `resourceTypes` and `patientId` when possible
2. **Limit Event Types**: Subscribe only to events you need (CREATED, UPDATED, or DELETED)
3. **Patient-Specific**: Use patient-specific subscriptions for patient-centric apps
4. **Critical Only**: Use `criticalOnly` for observations to reduce noise

### Performance Tips

```graphql
# ✅ GOOD: Specific filtering
subscription {
  observationEvents(
    patientId: "patient-123"
    criticalOnly: true
  ) {
    eventType
    observationId
    critical
  }
}

# ❌ AVOID: Subscribing to everything
subscription {
  resourceEvents {
    eventType
    resource  # Heavy data
  }
}
```

## Production Deployment

### Redis Backend (Recommended)

Replace the in-memory event broker with Redis for production:

```python
# In graphql_subscriptions.py
import aioredis

class RedisEventBroker(EventBroker):
    def __init__(self, redis_url: str):
        self.redis = aioredis.from_url(redis_url)
    
    async def publish(self, channel: str, event: Dict[str, Any]):
        await self.redis.publish(channel, json.dumps(event))
    
    async def subscribe(self, channel: str) -> AsyncIterator:
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(channel)
        async for message in pubsub.listen():
            if message['type'] == 'message':
                yield json.loads(message['data'])
```

### Environment Configuration

```bash
# .env
REDIS_URL=redis://localhost:6379/0
SUBSCRIPTION_BROKER=redis  # Options: memory, redis, kafka
MAX_SUBSCRIPTIONS_PER_CLIENT=10
SUBSCRIPTION_TIMEOUT=3600  # 1 hour
```

### Nginx Configuration

```nginx
location /graphql {
    proxy_pass http://localhost:8080;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_cache_bypass $http_upgrade;
    proxy_read_timeout 3600s;
    proxy_send_timeout 3600s;
}
```

## Security Considerations

### Authentication

All subscriptions require valid JWT tokens:

```javascript
const client = createClient({
  url: 'ws://localhost:8080/graphql',
  connectionParams: async () => {
    return {
      authorization: `Bearer ${await getToken()}`,
    };
  },
});
```

### Authorization

Subscriptions respect RBAC rules:

```python
# Only users with patient read access receive patient events
# Only users with observation access receive observation events
```

### Rate Limiting

Configure subscription limits:

```bash
MAX_SUBSCRIPTIONS_PER_CLIENT=10
MAX_EVENT_RATE=100  # Events per second per client
```

## Monitoring and Debugging

### Enable Debug Logging

```python
import logging
logging.getLogger('fhir_mcp.graphql_subscriptions').setLevel(logging.DEBUG)
```

### Monitor Active Subscriptions

```graphql
query {
  subscriptionStats {
    activeSubscriptions
    totalEvents
    eventsPerSecond
    topChannels {
      name
      subscribers
    }
  }
}
```

### Test Subscriptions

```bash
# Run test script
python tests/test_graphql_subscriptions.py

# Validate WebSocket connection
python scripts/validate_subscriptions.py
```

## Troubleshooting

### Connection Issues

**Problem**: WebSocket connection fails
**Solution**:
```bash
# Check server is running
curl http://localhost:8080/health

# Test WebSocket endpoint
websocat ws://localhost:8080/graphql

# Check firewall/proxy settings
```

### No Events Received

**Problem**: Subscription active but no events
**Solution**:
```graphql
# Verify mutation triggers event
mutation {
  createPatient(input: {...}) { id }
}

# Check event broker
# Check filters are not too restrictive
# Verify authentication token is valid
```

### High Memory Usage

**Problem**: Memory usage increases over time
**Solution**:
```bash
# Switch to Redis broker
SUBSCRIPTION_BROKER=redis

# Set max queue size
MAX_EVENT_QUEUE_SIZE=100

# Implement queue cleanup
SUBSCRIPTION_TIMEOUT=3600
```

## Examples Repository

Complete working examples:
- React + Apollo Client: `examples/react-subscriptions/`
- Vue + GraphQL: `examples/vue-subscriptions/`
- Python CLI: `examples/python-subscription-client.py`
- Real-time Dashboard: `examples/dashboard/`

## API Reference

### Types

```graphql
enum ResourceEventType {
  CREATED
  UPDATED
  DELETED
  ALL
}

type ResourceEvent {
  eventType: ResourceEventType!
  resourceType: String!
  resourceId: String!
  resource: JSON
  timestamp: String!
  userId: String
  metadata: JSON
}

type PatientEvent {
  eventType: ResourceEventType!
  patient: Patient
  patientId: String!
  timestamp: String!
  eventData: JSON
}

type ObservationEvent {
  eventType: ResourceEventType!
  observation: Observation
  observationId: String!
  patientId: String
  timestamp: String!
  critical: Boolean!
  eventData: JSON
}

type MedicationEvent {
  eventType: ResourceEventType!
  medication: MedicationRequest
  medicationId: String!
  patientId: String
  timestamp: String!
  status: String
  eventData: JSON
}

type EncounterEvent {
  eventType: ResourceEventType!
  encounter: Encounter
  encounterId: String!
  patientId: String
  timestamp: String!
  eventData: JSON
}

type NotificationEvent {
  eventType: String!
  title: String!
  message: String!
  severity: String!
  resourceType: String
  resourceId: String
  timestamp: String!
  data: JSON
}
```

## Next Steps

1. ✅ Try the [Quick Start](#quick-start) example
2. 📖 Read the [Client Implementation](#client-implementation-examples)
3. 🚀 Deploy with [Redis Backend](#redis-backend-recommended)
4. 🔒 Configure [Security](#security-considerations)
5. 📊 Monitor with [Debugging Tools](#monitoring-and-debugging)

For more information, see:
- [GraphQL Documentation](./GRAPHQL_GUIDE.md)
- [Mutation Guide](./GRAPHQL_MUTATIONS.md)
- [API Reference](./API_REFERENCE.md)
