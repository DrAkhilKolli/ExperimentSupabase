# GraphQL Mutations Guide

Complete guide to FHIR resource mutations via GraphQL API.

## Table of Contents

- [Overview](#overview)
- [Available Mutations](#available-mutations)
- [Resource-Specific Mutations](#resource-specific-mutations)
- [Generic Mutations](#generic-mutations)
- [Batch Operations](#batch-operations)
- [Examples](#examples)
- [Error Handling](#error-handling)
- [Best Practices](#best-practices)

## Overview

The FHIR-MCP GraphQL API provides comprehensive mutation support for all FHIR resources. Mutations allow you to:

- **Create** new resources
- **Update** existing resources
- **Delete** resources
- **Patch** resources (partial updates using JSON Patch)
- **Batch** operations (multiple operations in a single request)

### Supported Resource Types

- Patient
- Practitioner
- Organization
- Observation
- Condition
- MedicationRequest
- Encounter
- AllergyIntolerance
- **Generic operations for ANY FHIR resource**

## Available Mutations

### Create Operations

```graphql
mutation {
  createPatient(input: {...}) { id, name, ... }
  createPractitioner(input: {...}) { id, name, ... }
  createOrganization(input: {...}) { id, name, ... }
  createObservation(input: {...}) { id, status, code, ... }
  createCondition(input: {...}) { id, code, subject, ... }
  createMedicationRequest(input: {...}) { id, status, medication, ... }
  createEncounter(input: {...}) { id, status, subject, ... }
  createAllergyIntolerance(input: {...}) { id, code, patient, ... }
  createResource(input: {...}) { success, resourceId, ... }
}
```

### Update Operations

```graphql
mutation {
  updatePatient(id: "123", input: {...}) { id, name, ... }
  updatePractitioner(id: "123", input: {...}) { id, name, ... }
  updateOrganization(id: "123", input: {...}) { id, name, ... }
  updateObservation(id: "123", input: {...}) { id, status, ... }
  updateCondition(id: "123", input: {...}) { id, code, ... }
  updateMedicationRequest(id: "123", input: {...}) { id, status, ... }
  updateEncounter(id: "123", input: {...}) { id, status, ... }
  updateAllergyIntolerance(id: "123", input: {...}) { id, code, ... }
  updateResource(resourceType: "Patient", id: "123", input: {...}) { success, ... }
}
```

### Delete Operations

```graphql
mutation {
  deletePatient(id: "123") { success, message, resourceId }
  deletePractitioner(id: "123") { success, message, resourceId }
  deleteOrganization(id: "123") { success, message, resourceId }
  deleteObservation(id: "123") { success, message, resourceId }
  deleteCondition(id: "123") { success, message, resourceId }
  deleteMedicationRequest(id: "123") { success, message, resourceId }
  deleteEncounter(id: "123") { success, message, resourceId }
  deleteAllergyIntolerance(id: "123") { success, message, resourceId }
  deleteResource(resourceType: "Patient", id: "123") { success, message }
}
```

## Resource-Specific Mutations

### Patient Mutations

#### Create Patient

```graphql
mutation CreatePatient {
  createPatient(input: {
    identifier: [
      {
        system: "http://hospital.example.org/patients",
        value: "P12345"
      }
    ],
    active: true,
    name: [
      {
        use: "official",
        family: "Smith",
        given: ["John", "Robert"]
      }
    ],
    gender: "male",
    birthDate: "1980-05-15",
    telecom: [
      {
        system: "phone",
        value: "555-1234",
        use: "home"
      }
    ],
    address: [
      {
        use: "home",
        line: ["123 Main St"],
        city: "Springfield",
        state: "IL",
        postalCode: "62701",
        country: "USA"
      }
    ]
  }) {
    id
    resourceType
    name {
      family
      given
    }
    gender
    birthDate
    raw
  }
}
```

#### Update Patient

```graphql
mutation UpdatePatient {
  updatePatient(id: "patient-123", input: {
    active: false,
    telecom: [
      {
        system: "phone",
        value: "555-9999",
        use: "mobile"
      }
    ]
  }) {
    id
    active
    telecom {
      system
      value
      use
    }
  }
}
```

#### Delete Patient

```graphql
mutation DeletePatient {
  deletePatient(id: "patient-123") {
    success
    message
    resourceType
    resourceId
  }
}
```

### Observation Mutations

#### Create Observation (Vital Signs)

```graphql
mutation CreateVitalSigns {
  createObservation(input: {
    status: "final",
    category: [
      {
        coding: [
          {
            system: "http://terminology.hl7.org/CodeSystem/observation-category",
            code: "vital-signs",
            display: "Vital Signs"
          }
        ]
      }
    ],
    code: {
      coding: [
        {
          system: "http://loinc.org",
          code: "85354-9",
          display: "Blood pressure panel"
        }
      ]
    },
    subject: {
      reference: "Patient/patient-123"
    },
    effectiveDateTime: "2025-10-16T10:30:00Z",
    value: {
      valueQuantity: {
        value: 120,
        unit: "mm[Hg]",
        system: "http://unitsofmeasure.org",
        code: "mm[Hg]"
      }
    }
  }) {
    id
    status
    code {
      text
    }
    value
    effectiveDateTime
  }
}
```

#### Update Observation

```graphql
mutation UpdateObservation {
  updateObservation(id: "obs-123", input: {
    status: "amended",
    note: [
      {
        text: "Corrected value after recalibration"
      }
    ]
  }) {
    id
    status
    note
  }
}
```

### Condition Mutations

#### Create Condition (Diagnosis)

```graphql
mutation CreateCondition {
  createCondition(input: {
    clinicalStatus: {
      coding: [
        {
          system: "http://terminology.hl7.org/CodeSystem/condition-clinical",
          code: "active"
        }
      ]
    },
    verificationStatus: {
      coding: [
        {
          system: "http://terminology.hl7.org/CodeSystem/condition-ver-status",
          code: "confirmed"
        }
      ]
    },
    category: [
      {
        coding: [
          {
            system: "http://terminology.hl7.org/CodeSystem/condition-category",
            code: "encounter-diagnosis"
          }
        ]
      }
    ],
    code: {
      coding: [
        {
          system: "http://snomed.info/sct",
          code: "73211009",
          display: "Diabetes mellitus"
        }
      ]
    },
    subject: {
      reference: "Patient/patient-123"
    },
    onsetDateTime: "2025-01-15",
    recordedDate: "2025-10-16"
  }) {
    id
    code {
      text
    }
    clinicalStatus {
      coding {
        code
      }
    }
    subject {
      reference
    }
  }
}
```

### MedicationRequest Mutations

#### Create Medication Prescription

```graphql
mutation CreatePrescription {
  createMedicationRequest(input: {
    status: "active",
    intent: "order",
    medication: {
      medicationCodeableConcept: {
        coding: [
          {
            system: "http://www.nlm.nih.gov/research/umls/rxnorm",
            code: "213269",
            display: "Metformin 500 MG Oral Tablet"
          }
        ]
      }
    },
    subject: {
      reference: "Patient/patient-123"
    },
    authoredOn: "2025-10-16T10:00:00Z",
    requester: {
      reference: "Practitioner/practitioner-456"
    },
    dosageInstruction: [
      {
        text: "Take one tablet twice daily",
        timing: {
          repeat: {
            frequency: 2,
            period: 1,
            periodUnit: "d"
          }
        },
        doseAndRate: [
          {
            doseQuantity: {
              value: 1,
              unit: "tablet",
              system: "http://terminology.hl7.org/CodeSystem/v3-orderableDrugForm",
              code: "TAB"
            }
          }
        ]
      }
    ]
  }) {
    id
    status
    intent
    medication
    dosageInstruction
  }
}
```

### Encounter Mutations

#### Create Encounter

```graphql
mutation CreateEncounter {
  createEncounter(input: {
    status: "in-progress",
    class_field: {
      system: "http://terminology.hl7.org/CodeSystem/v3-ActCode",
      code: "IMP",
      display: "inpatient encounter"
    },
    type: [
      {
        coding: [
          {
            system: "http://snomed.info/sct",
            code: "185349003",
            display: "Encounter for check up"
          }
        ]
      }
    ],
    subject: {
      reference: "Patient/patient-123"
    },
    participant: [
      {
        individual: {
          reference: "Practitioner/practitioner-456"
        }
      }
    ],
    period: {
      start: "2025-10-16T08:00:00Z"
    }
  }) {
    id
    status
    type {
      text
    }
    subject {
      reference
    }
    period {
      start
      end
    }
  }
}
```

## Generic Mutations

Generic mutations work with ANY FHIR resource type.

### Create Any Resource

```graphql
mutation CreateGenericResource {
  createResource(input: {
    resourceType: "Procedure",
    data: {
      status: "completed",
      code: {
        coding: [
          {
            system: "http://snomed.info/sct",
            code: "80146002",
            display: "Appendectomy"
          }
        ]
      },
      subject: {
        reference: "Patient/patient-123"
      },
      performedDateTime: "2025-10-15T14:30:00Z"
    }
  }) {
    success
    message
    resourceType
    resourceId
    resource
  }
}
```

### Update Any Resource

```graphql
mutation UpdateGenericResource {
  updateResource(
    resourceType: "Procedure",
    id: "procedure-789",
    input: {
      resourceType: "Procedure",
      data: {
        status: "amended",
        note: [
          {
            text: "Additional notes added"
          }
        ]
      }
    }
  ) {
    success
    message
    resource
  }
}
```

### JSON Patch Operations

Apply partial updates using JSON Patch (RFC 6902):

```graphql
mutation PatchResource {
  patchResource(
    resourceType: "Patient",
    id: "patient-123",
    operations: [
      {
        op: "replace",
        path: "/active",
        value: false
      },
      {
        op: "add",
        path: "/telecom/-",
        value: {
          system: "email",
          value: "john.smith@example.com"
        }
      },
      {
        op: "remove",
        path: "/address/0"
      }
    ]
  ) {
    success
    message
    resource
  }
}
```

**Supported Operations:**
- `add`: Add a value
- `remove`: Remove a value
- `replace`: Replace a value
- `move`: Move a value
- `copy`: Copy a value
- `test`: Test a value (validation)

## Batch Operations

Execute multiple operations in a single request.

### Mixed Batch Operations

```graphql
mutation BatchOperations {
  batchOperation(operations: [
    {
      method: "POST",
      url: "Patient",
      resource: {
        resourceType: "Patient",
        name: [
          {
            family: "Doe",
            given: ["Jane"]
          }
        ]
      }
    },
    {
      method: "PUT",
      url: "Patient/patient-123",
      resource: {
        resourceType: "Patient",
        id: "patient-123",
        active: false
      }
    },
    {
      method: "DELETE",
      url: "Observation/obs-456"
    },
    {
      method: "PATCH",
      url: "Condition/condition-789",
      resource: [
        {
          op: "replace",
          path: "/clinicalStatus/coding/0/code",
          value: "resolved"
        }
      ]
    }
  ]) {
    success
    message
    totalCount
    successCount
    failureCount
    results
  }
}
```

### Bulk Create

Create multiple resources of different types:

```graphql
mutation BulkCreate {
  batchOperation(operations: [
    {
      method: "POST",
      url: "Patient",
      resource: {
        resourceType: "Patient",
        name: [{ family: "Smith", given: ["Alice"] }]
      }
    },
    {
      method: "POST",
      url: "Patient",
      resource: {
        resourceType: "Patient",
        name: [{ family: "Jones", given: ["Bob"] }]
      }
    },
    {
      method: "POST",
      url: "Practitioner",
      resource: {
        resourceType: "Practitioner",
        name: [{ family: "Wilson", given: ["Dr. Sarah"] }]
      }
    }
  ]) {
    success
    successCount
    failureCount
    results
  }
}
```

## Error Handling

### GraphQL Error Response

Errors are returned in standard GraphQL format:

```json
{
  "errors": [
    {
      "message": "Failed to create patient: validation error",
      "locations": [
        {
          "line": 2,
          "column": 3
        }
      ],
      "path": ["createPatient"],
      "extensions": {
        "code": "FHIR_OPERATION_ERROR",
        "details": {
          "issue": [
            {
              "severity": "error",
              "code": "required",
              "diagnostics": "Missing required field: name"
            }
          ]
        }
      }
    }
  ],
  "data": {
    "createPatient": null
  }
}
```

### Error Types

- **Validation Errors**: Invalid FHIR resource structure
- **Not Found**: Resource doesn't exist (for updates/deletes)
- **Conflict**: Version mismatch (optimistic locking)
- **Authorization**: Insufficient permissions
- **Server Error**: Internal server issues

### Handling Errors in Code

**JavaScript/TypeScript:**

```javascript
const mutation = `
  mutation {
    createPatient(input: {...}) {
      id
      name { family }
    }
  }
`;

try {
  const response = await fetch('/graphql', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query: mutation })
  });
  
  const result = await response.json();
  
  if (result.errors) {
    console.error('GraphQL errors:', result.errors);
    // Handle errors
  } else {
    console.log('Patient created:', result.data.createPatient);
  }
} catch (error) {
  console.error('Network error:', error);
}
```

**Python:**

```python
import httpx

mutation = """
mutation {
  createPatient(input: {...}) {
    id
    name { family }
  }
}
"""

async with httpx.AsyncClient() as client:
    response = await client.post(
        'http://localhost:8080/graphql',
        json={'query': mutation}
    )
    result = response.json()
    
    if 'errors' in result:
        print('GraphQL errors:', result['errors'])
    else:
        print('Patient created:', result['data']['createPatient'])
```

## Best Practices

### 1. Use Specific Mutations When Available

Prefer resource-specific mutations for better type safety:

```graphql
# ✅ Good - type-safe
mutation {
  createPatient(input: {...}) { id, name }
}

# ⚠️ Less ideal - generic
mutation {
  createResource(input: {resourceType: "Patient", data: {...}}) { resourceId }
}
```

### 2. Request Only Needed Fields

Minimize response size by selecting only required fields:

```graphql
# ✅ Good - minimal response
mutation {
  createPatient(input: {...}) {
    id
    name { family }
  }
}

# ❌ Avoid - unnecessary data
mutation {
  createPatient(input: {...}) {
    raw  # Returns entire resource
  }
}
```

### 3. Use Batch Operations for Multiple Changes

Reduce round trips with batch operations:

```graphql
# ✅ Good - single request
mutation {
  batchOperation(operations: [
    { method: "POST", url: "Patient", resource: {...} },
    { method: "POST", url: "Observation", resource: {...} }
  ]) { successCount }
}

# ❌ Avoid - multiple requests
mutation { createPatient(...) }  # Request 1
mutation { createObservation(...) }  # Request 2
```

### 4. Validate Before Mutation

Use GraphQL queries to validate references:

```graphql
# First, verify patient exists
query {
  patient(id: "patient-123") { id }
}

# Then create related resource
mutation {
  createObservation(input: {
    subject: { reference: "Patient/patient-123" }
    ...
  }) { id }
}
```

### 5. Handle Optimistic Locking

Use version ID (meta.versionId) to prevent concurrent updates:

```graphql
mutation {
  updatePatient(id: "patient-123", input: {
    meta: {
      versionId: "2"  # Current version
    }
    active: false
  }) { id }
}
```

### 6. Use JSON Patch for Partial Updates

For small changes, use patch instead of full update:

```graphql
# ✅ Good - patch single field
mutation {
  patchResource(
    resourceType: "Patient",
    id: "patient-123",
    operations: [{ op: "replace", path: "/active", value: false }]
  ) { success }
}

# ❌ Avoid - full update for single field
mutation {
  updatePatient(id: "patient-123", input: {
    # ... must include all fields ...
    active: false
  }) { id }
}
```

### 7. Transaction Safety

Batch operations are executed as FHIR transactions when supported:

```graphql
mutation {
  batchOperation(operations: [
    { method: "POST", url: "Patient", resource: {...} },
    { method: "POST", url: "Observation", resource: {...} }
  ]) {
    success
    # All succeed or all fail
  }
}
```

## Testing Mutations

### Using GraphiQL Explorer

1. Navigate to `http://localhost:8080/graphql`
2. Use the GraphiQL interface
3. Explore schema with Docs panel
4. Test mutations interactively

### Using cURL

```bash
curl -X POST http://localhost:8080/graphql \
  -H "Content-Type: application/json" \
  -d '{
    "query": "mutation { createPatient(input: {...}) { id } }"
  }'
```

### Using Postman

1. Create POST request to `/graphql`
2. Set header: `Content-Type: application/json`
3. Body (raw JSON):
```json
{
  "query": "mutation { createPatient(input: {...}) { id } }"
}
```

## Performance Considerations

### Mutation Performance

- **Single mutations**: ~50-100ms
- **Batch operations**: ~200-500ms (10 operations)
- **Large payloads**: May take longer for complex resources

### Optimization Tips

1. **Use batch operations** for multiple changes
2. **Minimize response fields** to reduce bandwidth
3. **Implement pagination** for large result sets
4. **Use caching** for frequently accessed data
5. **Monitor performance** with built-in metrics

## Security

### Authentication

Include authentication token in headers:

```javascript
fetch('/graphql', {
  headers: {
    'Authorization': 'Bearer YOUR_TOKEN',
    'Content-Type': 'application/json'
  },
  method: 'POST',
  body: JSON.stringify({ query: mutation })
})
```

### Authorization

Mutations respect RBAC (Role-Based Access Control):

- **Admin**: Full CRUD access
- **Practitioner**: Create/update clinical resources
- **Patient**: Read own data, limited updates
- **Guest**: Read-only (no mutations)

### Audit Logging

All mutations are automatically logged:

```json
{
  "timestamp": "2025-10-16T10:30:00Z",
  "user": "user-123",
  "action": "create",
  "resourceType": "Patient",
  "resourceId": "patient-456",
  "status": "success"
}
```

## Additional Resources

- [FHIR R4B Specification](http://hl7.org/fhir/R4B/)
- [GraphQL Documentation](https://graphql.org/)
- [Strawberry GraphQL](https://strawberry.rocks/)
- [JSON Patch RFC 6902](https://tools.ietf.org/html/rfc6902)
- [FHIR Batch/Transaction](http://hl7.org/fhir/http.html#transaction)

## Support

For issues or questions:
- GitHub Issues: https://github.com/DrAkhilKolli/FHIR-MCP/issues
- Documentation: See README.md and other guides
- FHIR Spec: http://hl7.org/fhir/

---

**Version**: 2.0  
**Last Updated**: October 16, 2025  
**Status**: Production Ready
