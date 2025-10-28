# Backend Integration Guide

## 🔐 Authentication & Authorization

### Keycloak OIDC Integration

CliniDeskUI uses **Keycloak** for secure authentication and authorization via OpenID Connect (OIDC) protocol.

#### Configuration

**Keycloak Server Details:**
```json
{
  "realm": "DocSteth",
  "auth-server-url": "https://devsecure.docsteth.com/",
  "ssl-required": "external",
  "resource": "CD",
  "public-client": true,
  "confidential-port": 0
}
```

**Environment Variables:**
```bash
VITE_KEYCLOAK_URL=https://devsecure.docsteth.com/
VITE_KEYCLOAK_REALM=DocSteth
VITE_KEYCLOAK_CLIENT_ID=CD
```

#### Authentication Flow

1. **Initialization**: `keycloakService.init()` automatically checks SSO
2. **Login**: User redirected to Keycloak login page
3. **Token Management**: Automatic refresh every 60 seconds
4. **Logout**: Clears tokens and redirects to Keycloak logout

#### Usage Example

```typescript
import { useAuth } from '@/contexts/AuthContext';

function MyComponent() {
  const { isAuthenticated, user, login, logout, hasRole } = useAuth();

  return (
    <div>
      {isAuthenticated ? (
        <>
          <p>Welcome, {user?.fullName}!</p>
          <button onClick={logout}>Logout</button>
        </>
      ) : (
        <button onClick={login}>Login</button>
      )}
    </div>
  );
}
```

#### Role-Based Access Control (RBAC)

**Check Roles:**
```typescript
const { hasRole, hasAnyRole, hasAllRoles } = useAuth();

// Single role
if (hasRole('admin')) {
  // Admin-only feature
}

// Any of multiple roles
if (hasAnyRole(['doctor', 'nurse'])) {
  // Medical staff feature
}

// All roles required
if (hasAllRoles(['doctor', 'certified'])) {
  // Certified doctor feature
}
```

**Protected Routes:**
```typescript
import { ProtectedRoute } from '@/components/ProtectedRoute';

<ProtectedRoute requiredRole="admin">
  <AdminDashboard />
</ProtectedRoute>

<ProtectedRoute requiredRoles={['doctor', 'nurse']} requireAllRoles={false}>
  <PatientRecords />
</ProtectedRoute>
```

**Conditional Rendering:**
```typescript
import { RoleGuard } from '@/components/ProtectedRoute';

<RoleGuard requiredRole="admin" fallback={<p>Admins only</p>}>
  <AdminPanel />
</RoleGuard>
```

#### Available Roles

Configure these roles in Keycloak:

**Realm Roles:**
- `admin` - Full system access
- `doctor` / `physician` - Medical practitioners
- `nurse` - Nursing staff
- `receptionist` - Front desk staff
- `patient` - Patient portal access

**Client Roles (CD):**
- `patient_access` - View and manage patients
- `billing_access` - Access billing information
- `workflow_access` - Manage workflows
- `user_management` - Manage users
- `report_access` - View reports

---

## 🏥 IBM FHIR Server Integration

### Overview

CliniDeskUI integrates with **IBM FHIR Server** using the FHIR R4 standard for healthcare data exchange.

### Configuration

```bash
VITE_FHIR_API_URL=https://api.docsteth.com/fhir
```

### FHIR Service

The `fhirService` provides type-safe methods for common FHIR operations.

#### Patient Operations

**Get Patient:**
```typescript
import { fhirService } from '@/services/fhir.service';

const response = await fhirService.getPatient('patient-123');
const patient = response.data;

console.log(patient.name[0].given[0]); // First name
console.log(patient.birthDate); // Date of birth
```

**Search Patients:**
```typescript
const response = await fhirService.searchPatients({
  name: 'John',
  gender: 'male',
  birthdate: 'ge1990-01-01', // Born after 1990
  _count: 20,
  _sort: '-_lastUpdated'
});

const patients = response.data.entry?.map(e => e.resource) || [];
```

**Create Patient:**
```typescript
import { FHIRPatient } from '@/services/fhir.service';

const newPatient: FHIRPatient = {
  resourceType: 'Patient',
  name: [{
    use: 'official',
    family: 'Doe',
    given: ['John', 'William']
  }],
  gender: 'male',
  birthDate: '1985-05-15',
  telecom: [{
    system: 'phone',
    value: '+1-555-123-4567',
    use: 'mobile'
  }, {
    system: 'email',
    value: 'john.doe@email.com'
  }],
  address: [{
    use: 'home',
    line: ['123 Main St', 'Apt 4B'],
    city: 'Boston',
    state: 'MA',
    postalCode: '02101',
    country: 'USA'
  }]
};

const response = await fhirService.createPatient(newPatient);
const createdPatient = response.data;
```

**Update Patient:**
```typescript
const updatedPatient = {
  ...existingPatient,
  telecom: [{
    system: 'phone',
    value: '+1-555-999-8888',
    use: 'mobile'
  }]
};

await fhirService.updatePatient('patient-123', updatedPatient);
```

#### Observation Operations

**Get Patient Observations:**
```typescript
const response = await fhirService.getPatientObservations('patient-123', {
  code: 'http://loinc.org|8867-4', // Heart rate
  date: 'ge2024-01-01', // Since 2024
  _sort: '-date'
});

const observations = response.data.entry?.map(e => e.resource) || [];
```

**Create Observation:**
```typescript
import { FHIRObservation } from '@/services/fhir.service';

const observation: FHIRObservation = {
  resourceType: 'Observation',
  status: 'final',
  code: {
    coding: [{
      system: 'http://loinc.org',
      code: '8867-4',
      display: 'Heart rate'
    }],
    text: 'Heart rate'
  },
  subject: {
    reference: 'Patient/patient-123'
  },
  effectiveDateTime: new Date().toISOString(),
  valueQuantity: {
    value: 75,
    unit: 'beats/minute',
    system: 'http://unitsofmeasure.org',
    code: '/min'
  }
};

await fhirService.createObservation(observation);
```

#### Condition Operations

**Get Patient Conditions:**
```typescript
const response = await fhirService.getPatientConditions('patient-123', {
  'clinical-status': 'active',
  _sort: '-recorded-date'
});

const conditions = response.data.entry?.map(e => e.resource) || [];
```

**Create Condition:**
```typescript
import { FHIRCondition } from '@/services/fhir.service';

const condition: FHIRCondition = {
  resourceType: 'Condition',
  clinicalStatus: {
    coding: [{
      system: 'http://terminology.hl7.org/CodeSystem/condition-clinical',
      code: 'active'
    }]
  },
  code: {
    coding: [{
      system: 'http://snomed.info/sct',
      code: '44054006',
      display: 'Type 2 diabetes mellitus'
    }],
    text: 'Type 2 Diabetes'
  },
  subject: {
    reference: 'Patient/patient-123'
  },
  onsetDateTime: '2023-06-15',
  recordedDate: new Date().toISOString()
};

await fhirService.createCondition(condition);
```

#### Appointment Operations

**Get Patient Appointments:**
```typescript
const response = await fhirService.getPatientAppointments('patient-123', {
  status: 'booked',
  date: 'ge2024-01-01', // Future appointments
  _sort: 'date'
});
```

**Create Appointment:**
```typescript
import { FHIRAppointment } from '@/services/fhir.service';

const appointment: FHIRAppointment = {
  resourceType: 'Appointment',
  status: 'booked',
  appointmentType: {
    coding: [{
      system: 'http://terminology.hl7.org/CodeSystem/v2-0276',
      code: 'ROUTINE',
      display: 'Routine appointment'
    }]
  },
  description: 'Annual physical examination',
  start: '2024-02-15T10:00:00Z',
  end: '2024-02-15T11:00:00Z',
  participant: [
    {
      actor: {
        reference: 'Patient/patient-123',
        display: 'John Doe'
      },
      required: 'required',
      status: 'accepted'
    },
    {
      actor: {
        reference: 'Practitioner/prac-456',
        display: 'Dr. Sarah Johnson'
      },
      required: 'required',
      status: 'accepted'
    }
  ]
};

await fhirService.createAppointment(appointment);
```

#### Advanced Operations

**Patient Everything (Comprehensive Record):**
```typescript
const response = await fhirService.getPatientEverything('patient-123');

// Returns Bundle with all patient-related resources:
// - Patient demographics
// - Conditions
// - Observations
// - Medications
// - Procedures
// - Encounters
// - etc.
```

**Generic Search:**
```typescript
const response = await fhirService.search('Medication', {
  code: 'http://www.nlm.nih.gov/research/umls/rxnorm|197361', // Metformin
  status: 'active'
});
```

**Custom Operations:**
```typescript
const response = await fhirService.executeOperation(
  '/Patient/$validate',
  { resource: patientResource }
);
```

### FHIR Resource Types

Supported resource types:
- `Patient` - Patient demographics
- `Practitioner` - Healthcare providers
- `Observation` - Measurements and findings
- `Condition` - Diagnoses and health conditions
- `Medication` - Medication information
- `MedicationRequest` - Prescriptions
- `Appointment` - Scheduled appointments
- `Encounter` - Patient visits
- `DiagnosticReport` - Lab and imaging reports
- `AllergyIntolerance` - Allergies
- `Immunization` - Vaccination records
- `Procedure` - Medical procedures
- `CarePlan` - Care plans

---

## 🤖 Model Context Protocol (MCP) Integration

### Overview

MCP server manages context and communication with AI models, providing structured conversation history and context management.

### Configuration

```bash
VITE_MCP_API_URL=https://api.docsteth.com/mcp
```

### MCP Service

#### Session Management

**Create Session:**
```typescript
import { mcpService, MCPContext } from '@/services/mcp.service';

const initialContext: MCPContext[] = [{
  id: 'ctx-1',
  type: 'patient',
  data: {
    patientId: 'patient-123',
    age: 45,
    gender: 'male',
    conditions: ['Type 2 Diabetes', 'Hypertension']
  },
  metadata: {
    patientId: 'patient-123',
    timestamp: new Date().toISOString()
  }
}];

const response = await mcpService.createSession('user-456', initialContext);
const session = response.data;
```

**Get Session:**
```typescript
const response = await mcpService.getSession('session-789');
const session = response.data;

console.log(session.messages); // Conversation history
console.log(session.context); // Session context
```

**List Sessions:**
```typescript
const response = await mcpService.listSessions('user-456', {
  status: 'active',
  limit: 10
});

const sessions = response.data.sessions;
```

#### Context Management

**Add Context:**
```typescript
await mcpService.addContext('session-789', {
  type: 'clinical',
  data: {
    labResults: {
      glucose: 145,
      hba1c: 7.2
    }
  }
});
```

**Update Context:**
```typescript
await mcpService.updateContext('session-789', 'ctx-1', {
  data: {
    ...existingData,
    newMedication: 'Metformin 500mg'
  }
});
```

**Remove Context:**
```typescript
await mcpService.removeContext('session-789', 'ctx-1');
```

#### Messaging

**Send Message:**
```typescript
import { MCPCompletionRequest } from '@/services/mcp.service';

const request: MCPCompletionRequest = {
  sessionId: 'session-789',
  messages: [{
    role: 'user',
    content: 'What are the recommended treatment options?'
  }],
  temperature: 0.7,
  maxTokens: 500
};

const response = await mcpService.sendMessage(request);
const completion = response.data;

console.log(completion.message.content); // AI response
console.log(completion.usage); // Token usage
```

**Stream Message:**
```typescript
await mcpService.streamMessage(request, (chunk) => {
  // Update UI with each chunk
  setResponse(prev => prev + chunk);
});
```

#### Tool Management

**Get Available Tools:**
```typescript
const response = await mcpService.getAvailableTools('session-789');
const tools = response.data;
```

**Register Custom Tool:**
```typescript
import { MCPTool } from '@/services/mcp.service';

const tool: MCPTool = {
  name: 'calculate_bmi',
  description: 'Calculate Body Mass Index',
  parameters: {
    type: 'object',
    properties: {
      weight: {
        type: 'number',
        description: 'Weight in kilograms'
      },
      height: {
        type: 'number',
        description: 'Height in meters'
      }
    },
    required: ['weight', 'height']
  }
};

await mcpService.registerTool('session-789', tool);
```

**Execute Tool:**
```typescript
const response = await mcpService.executeTool('session-789', {
  id: 'tool-call-1',
  type: 'function',
  function: {
    name: 'calculate_bmi',
    arguments: JSON.stringify({ weight: 80, height: 1.75 })
  }
});

const result = response.data.result;
```

#### Session Operations

**Get History:**
```typescript
const response = await mcpService.getSessionHistory('session-789', {
  limit: 50,
  offset: 0
});

const messages = response.data.messages;
```

**Clear History:**
```typescript
await mcpService.clearSessionHistory('session-789');
```

**Export Session:**
```typescript
const response = await mcpService.exportSession('session-789', 'pdf');
const downloadUrl = response.data.url;
```

**Search Sessions:**
```typescript
const response = await mcpService.searchSessions('user-456', 'diabetes', {
  contextType: 'clinical',
  dateFrom: '2024-01-01',
  limit: 20
});
```

**Get Analytics:**
```typescript
const response = await mcpService.getSessionAnalytics('session-789');
const analytics = response.data;

console.log(analytics.totalMessages);
console.log(analytics.totalTokens);
console.log(analytics.averageResponseTime);
```

---

## 🧠 LangChain AI Agent Integration

### Overview

LangChain AI agents provide intelligent assistance for various healthcare workflows.

### Configuration

```bash
VITE_AI_API_URL=https://api.docsteth.com/ai
```

### AI Agent Service

#### Agent Types

- `diagnostic_assistant` - Diagnostic suggestions
- `clinical_documentation` - Generate clinical notes
- `patient_education` - Patient education materials
- `medical_coding` - ICD-10, CPT coding
- `drug_interaction` - Drug interaction analysis
- `treatment_planning` - Treatment plan creation

#### Execute AI Chain

**Basic Usage:**
```typescript
import { aiAgentService, AIChainRequest } from '@/services/ai-agent.service';

const request: AIChainRequest = {
  agentType: 'diagnostic_assistant',
  input: 'Patient presents with fever, cough, and fatigue',
  context: {
    patientAge: 45,
    patientGender: 'male',
    vitalSigns: {
      temperature: 101.5,
      heartRate: 95
    }
  },
  config: {
    temperature: 0.7,
    maxTokens: 1000
  }
};

const response = await aiAgentService.executeChain(request);
console.log(response.data.output);
console.log(response.data.intermediateSteps);
```

**Streaming:**
```typescript
await aiAgentService.streamChain(request, (chunk) => {
  setOutput(prev => prev + chunk);
});
```

#### Diagnostic Assistant

**Get Diagnostic Suggestions:**
```typescript
const response = await aiAgentService.getDiagnosticSuggestions(
  ['fever', 'cough', 'fatigue', 'muscle aches'],
  {
    age: 45,
    gender: 'male',
    medicalHistory: ['hypertension']
  }
);

const suggestions = response.data;
suggestions.forEach(suggestion => {
  console.log(suggestion.condition); // e.g., "Influenza"
  console.log(suggestion.icd10Code); // e.g., "J10.1"
  console.log(suggestion.confidence); // e.g., 0.85
  console.log(suggestion.reasoning);
  console.log(suggestion.recommendedTests);
});
```

**Differential Diagnosis:**
```typescript
const response = await aiAgentService.getDifferentialDiagnosis(
  'Chest pain',
  ['shortness of breath', 'radiating pain to left arm'],
  { heartRate: 110, bloodPressure: '150/95' },
  { troponin: 'elevated' }
);

const differentials = response.data;
differentials.forEach(diff => {
  console.log(diff.diagnosis);
  console.log(diff.probability);
  console.log(diff.supportingFindings);
  console.log(diff.nextSteps);
});
```

#### Clinical Documentation

**Generate Documentation:**
```typescript
const response = await aiAgentService.generateClinicalDocumentation({
  patientComplaint: 'Persistent headache for 3 days',
  symptoms: ['headache', 'photophobia', 'nausea'],
  physicalExam: 'Alert and oriented, no focal deficits',
  diagnosis: 'Migraine without aura'
});

const documentation = response.data;
console.log(documentation.chiefComplaint);
console.log(documentation.historyOfPresentIllness);
console.log(documentation.assessment);
console.log(documentation.plan);
console.log(documentation.soap); // SOAP format if available
```

#### Drug Interaction Analysis

```typescript
const response = await aiAgentService.analyzeDrugInteractions([
  { name: 'Warfarin', dosage: '5mg', frequency: 'daily' },
  { name: 'Aspirin', dosage: '81mg', frequency: 'daily' }
]);

const analysis = response.data;
console.log(analysis.severity); // 'major'
analysis.interactions.forEach(interaction => {
  console.log(interaction.drug1, interaction.drug2);
  console.log(interaction.description);
  console.log(interaction.recommendations);
});
console.log(analysis.safeAlternatives);
```

#### Medical Coding

```typescript
const response = await aiAgentService.generateMedicalCodes(
  'Patient diagnosed with Type 2 diabetes mellitus with diabetic retinopathy',
  ['icd10', 'cpt']
);

const codes = response.data;
codes.icd10Codes.forEach(code => {
  console.log(code.code); // e.g., "E11.319"
  console.log(code.description);
  console.log(code.confidence);
});
```

#### Patient Education

```typescript
const response = await aiAgentService.generatePatientEducation(
  'Type 2 Diabetes',
  'middle_school'
);

const material = response.data;
console.log(material.title);
console.log(material.content);
console.log(material.readingLevel);
console.log(material.resources); // Additional resources
```

#### Treatment Planning

```typescript
const response = await aiAgentService.createTreatmentPlan(
  'Type 2 Diabetes Mellitus',
  {
    age: 55,
    gender: 'female',
    conditions: ['Hypertension', 'Obesity'],
    medications: ['Lisinopril 10mg'],
    allergies: ['Penicillin']
  }
);

const plan = response.data;
console.log(plan.diagnosis);
console.log(plan.goals);
plan.interventions.forEach(intervention => {
  console.log(intervention.type);
  console.log(intervention.description);
  console.log(intervention.priority);
});
console.log(plan.followUp);
console.log(plan.patientInstructions);
```

#### Additional Features

**Medical Q&A:**
```typescript
const response = await aiAgentService.askMedicalQuestion(
  'What is the mechanism of action of Metformin?'
);

console.log(response.data.answer);
console.log(response.data.sources);
```

**Summarize Text:**
```typescript
const response = await aiAgentService.summarizeMedicalText(
  longClinicalText,
  200
);

console.log(response.data.summary);
```

**Extract Entities:**
```typescript
const response = await aiAgentService.extractMedicalEntities(
  'Patient has diabetes, takes metformin, complains of headache'
);

const entities = response.data;
console.log(entities.conditions); // ['diabetes']
console.log(entities.medications); // ['metformin']
console.log(entities.symptoms); // ['headache']
```

**Validate Clinical Decision:**
```typescript
const response = await aiAgentService.validateClinicalDecision({
  diagnosis: 'Acute Myocardial Infarction',
  treatment: 'Aspirin 325mg, Clopidogrel 300mg',
  patientProfile: {
    age: 65,
    allergies: [],
    medications: ['Warfarin']
  }
});

const validation = response.data;
console.log(validation.isValid);
console.log(validation.warnings);
console.log(validation.contraindications);
```

**Risk Prediction:**
```typescript
const response = await aiAgentService.predictPatientRisk(
  {
    age: 75,
    comorbidities: ['CHF', 'COPD'],
    labValues: { creatinine: 2.1 }
  },
  'readmission'
);

const risk = response.data;
console.log(risk.riskLevel); // 'high'
console.log(risk.riskScore);
console.log(risk.riskFactors);
console.log(risk.recommendations);
```

**Agent Health Check:**
```typescript
const response = await aiAgentService.getAgentHealth();
const health = response.data;

console.log(health.status);
Object.entries(health.agents).forEach(([agent, metrics]) => {
  console.log(agent, metrics.available, metrics.responseTime);
});
```

---

## 🔒 Security Best Practices

### JWT Token Handling

- ✅ Tokens automatically injected in API requests
- ✅ Automatic token refresh before expiration
- ✅ Failed refresh triggers re-authentication
- ✅ Tokens stored securely (not in localStorage)

### PHI Protection

All API services automatically:
- ✅ Mask PHI in error messages
- ✅ Sanitize PHI before logging
- ✅ Log PHI access for HIPAA compliance
- ✅ Capture errors without exposing PHI

### Error Handling

```typescript
try {
  const response = await fhirService.getPatient('patient-123');
  // Handle success
} catch (error) {
  // Error already logged with PHI masked
  console.error('Operation failed:', error.message);
  // Show user-friendly error message
}
```

---

## 🧪 Testing API Integration

### Using API Services

```typescript
import { fhirService, mcpService, aiAgentService } from '@/services';

// FHIR
const patient = await fhirService.getPatient('test-123');

// MCP
const session = await mcpService.createSession('user-456');

// AI Agent
const diagnosis = await aiAgentService.getDiagnosticSuggestions(['fever']);
```

### Mock Mode

For development without backend:

```bash
# .env.local
VITE_ENABLE_MOCK_DATA=true
```

---

## 📋 Quick Reference

### Import Services

```typescript
// Authentication
import { useAuth } from '@/contexts/AuthContext';
import keycloakService from '@/services/keycloak.service';

// API Clients
import { fhirApiClient, mcpApiClient, aiApiClient } from '@/services/api.client';

// Services
import fhirService from '@/services/fhir.service';
import mcpService from '@/services/mcp.service';
import aiAgentService from '@/services/ai-agent.service';

// Protected Routes
import { ProtectedRoute, RoleGuard, useRoleCheck } from '@/components/ProtectedRoute';
```

### Environment Variables

```bash
# Required
VITE_KEYCLOAK_URL=https://devsecure.docsteth.com/
VITE_KEYCLOAK_REALM=DocSteth
VITE_KEYCLOAK_CLIENT_ID=CD
VITE_FHIR_API_URL=https://api.docsteth.com/fhir
VITE_MCP_API_URL=https://api.docsteth.com/mcp
VITE_AI_API_URL=https://api.docsteth.com/ai
VITE_ENCRYPTION_KEY=<32+ character key>
```

---

## 🐛 Troubleshooting

### Keycloak Issues

**Problem:** "Keycloak not initialized"
**Solution:** Ensure Keycloak URL and realm are correct in `.env.local`

**Problem:** Token refresh fails
**Solution:** Check network connectivity and Keycloak server status

### API Issues

**Problem:** 401 Unauthorized
**Solution:** Token may be expired. Try logging out and back in.

**Problem:** CORS errors
**Solution:** Backend must allow origin: `http://localhost:3000`

**Problem:** Network timeout
**Solution:** Check `VITE_API_TIMEOUT` value and backend availability

### FHIR Issues

**Problem:** Invalid FHIR resource
**Solution:** Validate against FHIR R4 specification

**Problem:** Resource not found
**Solution:** Verify resource ID and existence on FHIR server

---

## 📚 Additional Resources

- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [FHIR R4 Specification](https://hl7.org/fhir/R4/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [LangChain Documentation](https://python.langchain.com/)
- [IBM FHIR Server](https://ibm.github.io/FHIR/)

---

**Document Version**: 1.0  
**Last Updated**: 2025-10-27  
**Maintainer**: Development Team
