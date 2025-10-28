# CDS Hooks Integration Guide

## Overview

FHIR-MCP includes a comprehensive Clinical Decision Support (CDS) integration based on the [CDS Hooks specification](https://cds-hooks.org/). This enables real-time clinical decision support seamlessly integrated into EHR workflows.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Available Hooks](#available-hooks)
- [Clinical Rules Engine](#clinical-rules-engine)
- [API Endpoints](#api-endpoints)
- [Usage Examples](#usage-examples)
- [Custom Rules](#custom-rules)
- [Integration Guide](#integration-guide)
- [Testing](#testing)

## Features

✅ **CDS Hooks Specification Compliant**
- Discovery endpoint
- Standard hook types (patient-view, medication-prescribe, etc.)
- Card-based responses
- Feedback mechanism

✅ **Clinical Rules Engine**
- Condition-based rule evaluation
- Priority-based execution
- Extensible rule system
- Custom rule registration

✅ **Risk Assessment**
- Patient risk scoring (0-100 scale)
- Multiple risk assessment types
- Factor-based analysis
- Automated recommendations

✅ **Default Rules Included**
- High blood pressure alerts
- Drug-allergy checking
- Duplicate therapy detection

## Architecture

```
┌─────────────┐
│ EHR System  │
│   (Client)  │
└──────┬──────┘
       │ POST /cds-services/{hook_id}
       ▼
┌─────────────────────────────────────┐
│     CDS Hooks API Router            │
│  (FastAPI Endpoints)                │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│         CDS Service                 │
│  • Hook registration                │
│  • Rule evaluation engine           │
│  • Risk assessment                  │
│  • Card generation                  │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│      FHIR Client                    │
│  • Patient data retrieval           │
│  • Resource queries                 │
│  • Observation lookups              │
└─────────────────────────────────────┘
```

## Available Hooks

### Standard CDS Hooks

| Hook Type | Trigger | Use Cases |
|-----------|---------|-----------|
| `patient-view` | Chart opened | Risk alerts, preventive care reminders |
| `medication-prescribe` | Prescribing medication | Drug interactions, allergies, contraindications |
| `order-select` | Order selected | Duplicate orders, appropriateness checking |
| `order-sign` | Before signing orders | Final safety checks |
| `encounter-start` | Encounter starts | Protocol reminders, documentation alerts |
| `encounter-discharge` | Discharge planning | Discharge planning, follow-up recommendations |
| `appointment-book` | Booking appointment | Scheduling conflicts, prep instructions |
| `order-dispatch` | Order dispatch | Lab collection instructions |

### Hook Context

Each hook receives context data:

```json
{
  "hook": "patient-view",
  "hookInstance": "unique-id-123",
  "context": {
    "userId": "Practitioner/123",
    "patientId": "Patient/456",
    "encounterId": "Encounter/789"
  },
  "prefetch": {
    "patient": { "resourceType": "Patient", "id": "456" },
    "conditions": { "resourceType": "Bundle", "entry": [...] }
  }
}
```

## Clinical Rules Engine

### Rule Structure

```python
from fhir_mcp.cds_service import ClinicalRule, RuleCondition

rule = ClinicalRule(
    id="high-bp-alert",
    name="High Blood Pressure Alert",
    description="Alert when systolic BP > 140",
    conditions=[
        RuleCondition(
            resource_type="Observation",
            code="85354-9",  # Blood pressure LOINC code
            system="http://loinc.org",
            operator=">",
            value=140,
            component="systolic"
        )
    ],
    card_template={
        "summary": "Elevated Blood Pressure",
        "detail": "Patient has high blood pressure readings",
        "indicator": "warning",
        "source": {"label": "Clinical Guidelines"}
    },
    priority=10
)
```

### Condition Operators

- **Comparison**: `>`, `<`, `>=`, `<=`, `==`, `!=`
- **Existence**: `exists`, `not_exists`
- **Text**: `contains`, `matches` (regex)
- **Time**: `recent` (within timeframe)

### Rule Evaluation

Rules are evaluated in priority order (higher = more urgent):

1. **Critical** (priority 15+): Life-threatening conditions
2. **High** (priority 10-14): Important safety alerts
3. **Medium** (priority 5-9): Clinical recommendations
4. **Low** (priority 1-4): Informational notices

## API Endpoints

### Discovery

**GET** `/cds-services`

Returns list of available CDS services.

```bash
curl https://api.example.com/cds-services
```

Response:
```json
{
  "services": [
    {
      "hook": "patient-view",
      "title": "Patient View",
      "description": "Invoked when patient chart is opened",
      "id": "patient-view",
      "prefetch": {
        "patient": "Patient/{{context.patientId}}",
        "conditions": "Condition?patient={{context.patientId}}"
      }
    }
  ]
}
```

### Invoke Hook

**POST** `/cds-services/{service_id}`

Invoke a CDS Hook to get clinical decision support.

```bash
curl -X POST https://api.example.com/cds-services/patient-view \
  -H "Content-Type: application/json" \
  -d '{
    "hook": "patient-view",
    "hookInstance": "abc123",
    "context": {
      "userId": "Practitioner/123",
      "patientId": "Patient/456"
    }
  }'
```

Response:
```json
{
  "cards": [
    {
      "uuid": "card-123",
      "summary": "Elevated Blood Pressure Detected",
      "detail": "Patient has systolic BP of 150 mmHg (threshold: 140 mmHg)",
      "indicator": "warning",
      "source": {
        "label": "Clinical Guidelines",
        "url": "https://www.heart.org/..."
      },
      "suggestions": [
        {
          "label": "Start antihypertensive therapy",
          "actions": [
            {
              "type": "create",
              "description": "Prescribe lisinopril 10mg daily",
              "resource": {
                "resourceType": "MedicationRequest",
                "medicationCodeableConcept": {
                  "coding": [
                    {
                      "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                      "code": "314076",
                      "display": "lisinopril 10 MG"
                    }
                  ]
                }
              }
            }
          ]
        }
      ],
      "links": [
        {
          "label": "Hypertension Guidelines",
          "url": "https://www.heart.org/...",
          "type": "absolute"
        }
      ]
    }
  ]
}
```

### Feedback

**POST** `/cds-services/{service_id}/feedback`

Send feedback on CDS cards (acceptance, override, etc.).

```bash
curl -X POST https://api.example.com/cds-services/patient-view/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "card": "card-123",
    "outcome": "accepted",
    "outcomeTimestamp": "2025-10-15T12:00:00Z"
  }'
```

### Risk Assessment

**GET** `/cds-services/risk-assessment/{patient_id}`

Get comprehensive risk assessment for a patient.

```bash
curl "https://api.example.com/cds-services/risk-assessment/Patient/456?risk_type=general"
```

Response:
```json
{
  "patientId": "Patient/456",
  "riskType": "general",
  "score": 65,
  "level": "high",
  "factors": [
    {
      "factor": "Age > 65 years",
      "weight": 10,
      "value": "72 years"
    },
    {
      "factor": "Chronic conditions",
      "weight": 20,
      "value": "Hypertension, Diabetes"
    },
    {
      "factor": "Recent hospitalizations",
      "weight": 15,
      "value": "2 in past year"
    }
  ],
  "assessmentDate": "2025-10-15T12:00:00Z",
  "recommendations": [
    "Schedule regular follow-up appointments",
    "Monitor vital signs closely",
    "Review medication adherence"
  ]
}
```

## Usage Examples

### Python Client

```python
import httpx
from typing import Dict, Any

async def invoke_cds_hook(
    hook_id: str,
    patient_id: str,
    user_id: str
) -> Dict[str, Any]:
    """Invoke a CDS Hook."""
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"https://api.example.com/cds-services/{hook_id}",
            json={
                "hook": hook_id,
                "hookInstance": "unique-id",
                "context": {
                    "userId": user_id,
                    "patientId": patient_id
                }
            }
        )
        response.raise_for_status()
        return response.json()

# Usage
cards = await invoke_cds_hook(
    hook_id="patient-view",
    patient_id="Patient/456",
    user_id="Practitioner/123"
)

# Display cards
for card in cards.get("cards", []):
    print(f"[{card['indicator']}] {card['summary']}")
    print(f"  {card['detail']}")
```

### JavaScript/TypeScript

```typescript
interface CDSResponse {
  cards: CDSCard[];
}

interface CDSCard {
  uuid: string;
  summary: string;
  detail?: string;
  indicator: 'info' | 'warning' | 'critical' | 'error';
  source: {
    label: string;
    url?: string;
  };
  suggestions?: CDSSuggestion[];
  links?: CDSLink[];
}

async function invokeCDSHook(
  hookId: string,
  patientId: string,
  userId: string
): Promise<CDSResponse> {
  const response = await fetch(
    `https://api.example.com/cds-services/${hookId}`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        hook: hookId,
        hookInstance: crypto.randomUUID(),
        context: {
          userId,
          patientId
        }
      })
    }
  );
  
  return response.json();
}

// Usage
const result = await invokeCDSHook(
  'patient-view',
  'Patient/456',
  'Practitioner/123'
);

// Display cards
result.cards.forEach(card => {
  console.log(`[${card.indicator}] ${card.summary}`);
  if (card.detail) {
    console.log(`  ${card.detail}`);
  }
});
```

## Custom Rules

### Registering Custom Rules

```python
from fhir_mcp.cds_service import (
    get_cds_service,
    ClinicalRule,
    RuleCondition,
    IndicatorType
)

# Get CDS service instance
cds_service = await get_cds_service()

# Define custom rule
sepsis_rule = ClinicalRule(
    id="sepsis-screening",
    name="Sepsis Screening Alert",
    description="Screen for sepsis based on vital signs and lab values",
    conditions=[
        RuleCondition(
            resource_type="Observation",
            code="8310-5",  # Body temperature
            system="http://loinc.org",
            operator=">",
            value=38.3,
            unit="Cel"
        ),
        RuleCondition(
            resource_type="Observation",
            code="8867-4",  # Heart rate
            system="http://loinc.org",
            operator=">",
            value=90,
            unit="/min"
        ),
        RuleCondition(
            resource_type="Observation",
            code="33756-8",  # WBC count
            system="http://loinc.org",
            operator=">",
            value=12000,
            unit="/mm3"
        )
    ],
    card_template={
        "summary": "Possible Sepsis - Immediate Attention Required",
        "detail": "Patient meets criteria for sepsis screening. Consider immediate evaluation.",
        "indicator": IndicatorType.CRITICAL,
        "source": {
            "label": "Surviving Sepsis Campaign",
            "url": "https://www.sccm.org/..."
        }
    },
    priority=20  # Highest priority
)

# Register the rule
cds_service.register_rule(sepsis_rule)
```

### Custom Hook Handlers

```python
from fhir_mcp.cds_service import CDSRequest, CDSResponse, CDSCard

async def custom_patient_view_handler(
    context: Dict[str, Any],
    prefetch: Dict[str, Any]
) -> List[CDSCard]:
    """Custom handler for patient-view hook."""
    
    patient_id = context.get("patientId")
    
    # Custom logic
    cards = []
    
    # Check for missing vaccinations
    vaccinations = await check_vaccination_status(patient_id)
    if vaccinations.get("missing"):
        cards.append(CDSCard(
            uuid=str(uuid.uuid4()),
            summary="Vaccination Due",
            detail=f"Patient is due for: {', '.join(vaccinations['missing'])}",
            indicator=IndicatorType.INFO,
            source={"label": "Immunization Registry"}
        ))
    
    return cards

# Register custom handler
cds_service.register_custom_handler(
    hook_id="patient-view",
    handler=custom_patient_view_handler
)
```

## Integration Guide

### EHR Integration

#### 1. Discovery

When your EHR initializes, query the discovery endpoint:

```javascript
const services = await fetch('https://api.example.com/cds-services')
  .then(r => r.json());

// Store available services
services.services.forEach(service => {
  registerCDSService(service.id, service.hook);
});
```

#### 2. Hook Invocation

When a hook is triggered in your workflow:

```javascript
// Example: Patient chart opened
async function onPatientChartOpen(patientId, userId) {
  const response = await invokeCDSHook(
    'patient-view',
    patientId,
    userId
  );
  
  // Display cards in UI
  displayCDSCards(response.cards);
}
```

#### 3. Card Display

Render cards based on indicator:

```javascript
function displayCDSCards(cards) {
  cards.forEach(card => {
    const cardElement = createCardElement(card);
    
    // Style based on indicator
    switch (card.indicator) {
      case 'critical':
        cardElement.classList.add('alert-danger');
        break;
      case 'warning':
        cardElement.classList.add('alert-warning');
        break;
      case 'info':
        cardElement.classList.add('alert-info');
        break;
    }
    
    // Add to UI
    document.getElementById('cds-cards').appendChild(cardElement);
  });
}
```

#### 4. User Actions

Handle user interactions:

```javascript
function onCardAction(card, action) {
  if (action.type === 'create') {
    // Create suggested resource
    createResource(action.resource);
  } else if (action.type === 'update') {
    // Update existing resource
    updateResource(action.resourceId, action.resource);
  }
  
  // Send feedback
  sendFeedback(card.uuid, 'accepted');
}
```

### Configuration

Add to your `config.py`:

```python
# CDS Hooks Configuration
CDS_ENABLED = True
CDS_DEFAULT_RULES_ENABLED = True
CDS_CUSTOM_RULES_PATH = "/etc/fhir-mcp/cds-rules/"
CDS_RISK_THRESHOLDS = {
    "low": 30,
    "moderate": 60,
    "high": 80
}
```

## Testing

### Unit Tests

```python
import pytest
from fhir_mcp.cds_service import CDSService, CDSRequest

@pytest.mark.asyncio
async def test_patient_view_hook():
    """Test patient-view hook invocation."""
    
    cds_service = CDSService()
    
    request = CDSRequest(
        hook="patient-view",
        hookInstance="test-123",
        context={
            "userId": "Practitioner/123",
            "patientId": "Patient/456"
        }
    )
    
    response = await cds_service.invoke_hook("patient-view", request)
    
    assert response is not None
    assert isinstance(response.cards, list)

@pytest.mark.asyncio
async def test_high_bp_rule():
    """Test high blood pressure rule."""
    
    cds_service = CDSService()
    
    # Create test request with high BP reading
    request = CDSRequest(
        hook="patient-view",
        hookInstance="test-123",
        context={"patientId": "Patient/456"},
        prefetch={
            "observations": {
                "resourceType": "Bundle",
                "entry": [
                    {
                        "resource": {
                            "resourceType": "Observation",
                            "code": {
                                "coding": [{
                                    "system": "http://loinc.org",
                                    "code": "85354-9"
                                }]
                            },
                            "component": [
                                {
                                    "code": {"text": "systolic"},
                                    "valueQuantity": {"value": 160}
                                }
                            ]
                        }
                    }
                ]
            }
        }
    )
    
    response = await cds_service.invoke_hook("patient-view", request)
    
    # Should have warning card for high BP
    assert len(response.cards) > 0
    assert any("pressure" in card.summary.lower() for card in response.cards)
```

### Integration Tests

```bash
# Start FHIR-MCP server
python -m fhir_mcp.main

# Test discovery endpoint
curl http://localhost:8000/cds-services | jq

# Test hook invocation
curl -X POST http://localhost:8000/cds-services/patient-view \
  -H "Content-Type: application/json" \
  -d @test-request.json | jq
```

## Performance Considerations

### Prefetch Optimization

Request only necessary data:

```json
{
  "prefetch": {
    "patient": "Patient/{{context.patientId}}",
    "recentObs": "Observation?patient={{context.patientId}}&date=gt2025-01-01&_count=10"
  }
}
```

### Caching

Enable caching for frequently evaluated rules:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
async def evaluate_rule_cached(rule_id: str, patient_id: str):
    return await evaluate_rule(rule_id, patient_id)
```

### Async Processing

For non-urgent cards, use async processing:

```python
import asyncio

async def invoke_hook_async(hook_id: str, request: CDSRequest):
    """Invoke hook asynchronously."""
    return await asyncio.create_task(
        cds_service.invoke_hook(hook_id, request)
    )
```

## Troubleshooting

### Common Issues

**Cards not appearing**
- Check that hook is registered: `GET /cds-services`
- Verify context data includes required fields
- Check server logs for rule evaluation errors

**Incorrect card priority**
- Verify rule priority values (higher = more urgent)
- Check indicator type matches severity

**Performance issues**
- Enable prefetching to reduce API calls
- Use caching for frequently evaluated rules
- Optimize rule conditions

### Debug Mode

Enable debug logging:

```python
import logging

logging.getLogger("fhir_mcp.cds_service").setLevel(logging.DEBUG)
```

## Resources

- [CDS Hooks Specification](https://cds-hooks.org/specification/current/)
- [HL7 CDS Hooks](https://cds-hooks.hl7.org/)
- [SMART on FHIR](https://docs.smarthealthit.org/)
- [FHIR Clinical Guidelines](http://hl7.org/fhir/clinicalreasoning-module.html)

## Support

For issues or questions:
- GitHub Issues: https://github.com/your-org/fhir-mcp/issues
- Documentation: https://docs.example.com/fhir-mcp
- Email: support@example.com
