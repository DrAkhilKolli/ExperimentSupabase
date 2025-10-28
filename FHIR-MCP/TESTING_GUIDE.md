# FHIR-MCP Quick Start Testing Guide

## Current Status Summary
**Status**: ⚠️ **In Development - Not Production Ready**  
**Test Results**: 10/24 tests passing (import errors in 14 test modules)  
**Critical Issues**: Schema import conflicts between central registry and domain modules

## What Works ✅
1. Core schema definitions in `fhir_schemas.py` (900+ lines of schemas)
2. Dynamic schema validation (partial)
3. Basic FHIR resource schemas for:
   - Patient, Practitioner, Organization, Location
   - Observation, Condition, Procedure, CarePlan
   - Medication resources
   - Encounter, Appointment workflows
4. Authentication framework (auth.py, rbac.py)
5. FHIR client operations (fhir_client.py)
6. Error handling framework

## What Needs Fixing 🔧
1. **Schema import conflicts** - Domain modules vs central registry
2. **Test imports** - 14 test modules have import errors
3. **Missing Search schemas** - Many Create schemas lack corresponding Search schemas
4. **Keycloak integration testing** - Not yet tested with real Keycloak
5. **IBM FHIR Server testing** - Not yet tested with IBM FHIR Server

## Quick Test Commands

### Test Individual Components
```bash
# Test dynamic schemas (partially working)
pytest tests/test_dynamic_schemas.py -v

# Test error handling
pytest tests/test_error_handling.py -v

# Test utilities
pytest tests/test_utils.py -v

# Test FHIR client (needs mocking)
pytest tests/test_fhir_client.py -v
```

### Check Import Status
```bash
# Test if core schemas import correctly
python3 -c "
from fhir_mcp.schemas.fhir_schemas import (
    ResourceIdInput,
    CreatePatientInput,
    CreateObservationInput,
    CreateConditionInput
)
print('✅ Core schemas import successfully')
"

# Test if app can start
python3 -c "
from fhir_mcp.main import app
print('✅ App imports successfully')
print(f'Routes: {len(app.routes)}')
"
```

### Check Schema Coverage
```bash
# Count defined schemas
grep -r "^class.*Input" src/fhir_mcp/schemas/ | wc -l

# List all defined resource types
grep -r "^class Create.*Input" src/fhir_mcp/schemas/ | sed 's/.*class Create//; s/Input.*//' | sort | uniq
```

## IBM FHIR Server Integration Test Plan

### Prerequisites
1. IBM FHIR Server instance running
2. Keycloak instance configured
3. Test user with appropriate roles

### Configuration
Create `.env` file:
```env
# IBM FHIR Server
FHIR_BASE_URL=https://your-ibm-fhir-server/fhir-server/api/v4
FHIR_VERSION=R4B

# Keycloak
KEYCLOAK_SERVER_URL=https://your-keycloak/auth
KEYCLOAK_REALM=your-realm
KEYCLOAK_CLIENT_ID=fhir-mcp
KEYCLOAK_CLIENT_SECRET=your-secret

# MCP Server
MCP_HOST=0.0.0.0
MCP_PORT=8000
LOG_LEVEL=DEBUG
```

### Manual Testing Steps

#### 1. Test Authentication
```bash
# Get Keycloak token
curl -X POST "https://your-keycloak/auth/realms/your-realm/protocol/openid-connect/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=fhir-mcp" \
  -d "client_secret=your-secret" \
  -d "grant_type=client_credentials" \
  -d "scope=openid profile"

# Save token to variable
export TOKEN="your-access-token"
```

#### 2. Test IBM FHIR Server Connectivity
```bash
# Test CapabilityStatement
curl -X GET "https://your-ibm-fhir-server/fhir-server/api/v4/metadata" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/fhir+json"

# Test Patient search
curl -X GET "https://your-ibm-fhir-server/fhir-server/api/v4/Patient?_count=5" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/fhir+json"
```

#### 3. Start MCP Server
```bash
# Install dependencies
pip install -e .

# Run server
uvicorn fhir_mcp.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 4. Test MCP Endpoints
```bash
# Health check (if implemented)
curl http://localhost:8000/health

# Tool discovery
curl http://localhost:8000/tools

# Test Patient operation
curl -X POST http://localhost:8000/tools/searchPatient \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "name": "Smith",
    "_count": 5
  }'
```

## AI Agent Integration Testing

### OpenAI Assistant Configuration
```json
{
  "name": "FHIR Healthcare Assistant",
  "description": "AI assistant for FHIR healthcare data operations",
  "model": "gpt-4",
  "tools": [{
    "type": "function",
    "function": {
      "name": "searchPatient",
      "description": "Search for patients by name, identifier, or demographics",
      "parameters": {
        "type": "object",
        "properties": {
          "name": {"type": "string", "description": "Patient name"},
          "identifier": {"type": "string", "description": "Patient identifier"},
          "birthdate": {"type": "string", "description": "Birth date (YYYY-MM-DD)"},
          "gender": {"type": "string", "enum": ["male", "female", "other", "unknown"]}
        }
      }
    }
  }]
}
```

### Test Scenarios

#### Scenario 1: Patient Search
**Prompt**: "Find all patients named John Smith born after 1980"
**Expected**: MCP server receives searchPatient call with appropriate parameters

#### Scenario 2: Clinical Data Retrieval  
**Prompt**: "Get all observations for patient ID 12345"
**Expected**: MCP server receives searchObservation call with patient parameter

#### Scenario 3: Complex Workflow
**Prompt**: "Show me all active care plans for diabetic patients"
**Expected**: Multiple MCP calls (searchCondition, searchCarePlan)

## Resource Coverage Checklist

### Administrative ✅ (Mostly Complete)
- [x] Patient
- [x] Practitioner
- [x] PractitionerRole
- [x] Organization
- [x] Location
- [x] HealthcareService
- [x] Endpoint

### Clinical ⚠️ (Partial)
- [x] Observation
- [x] Condition
- [x] Procedure
- [x] CarePlan
- [x] AllergyIntolerance
- [x] Immunization
- [x] ClinicalImpression
- [x] FamilyMemberHistory
- [ ] ServiceRequest (schema exists, needs testing)
- [ ] Goal (schema exists, needs testing)

### Diagnostic ⚠️ (Minimal)
- [x] DiagnosticReport (basic)
- [x] Specimen
- [x] ImagingStudy
- [x] Media
- [ ] BodyStructure (needs testing)

### Medication ✅ (Mostly Complete)
- [x] Medication
- [x] MedicationRequest
- [x] MedicationDispense
- [x] MedicationAdministration
- [x] MedicationStatement
- [x] MedicationKnowledge
- [x] Immunization

### Workflow ⚠️ (Partial)
- [x] Encounter
- [x] Appointment
- [x] AppointmentResponse
- [x] Schedule
- [x] Slot
- [ ] Task (not implemented)
- [ ] Communication (not implemented)

### Financial ❌ (Minimal)
- [x] Account (schema exists)
- [x] Charge Item (schema exists)
- [ ] Claim (needs implementation)
- [ ] Coverage (needs implementation)
- [ ] ExplanationOfBenefit (not implemented)

### Foundation ⚠️ (Partial)
- [x] Binary
- [x] DocumentReference
- [x] Device
- [x] Substance
- [ ] Questionnaire (schema exists, needs testing)
- [ ] QuestionnaireResponse (schema exists, needs testing)
- [ ] List (not implemented)
- [ ] Library (not implemented)

### Terminology ✅ (Mostly Complete)
- [x] ValueSet
- [x] CodeSystem
- [x] ConceptMap
- [x] NamingSystem
- [ ] TerminologyCapabilities (not implemented)

## Production Readiness Checklist

### Critical (Must Have)
- [ ] All tests passing (currently 10/24)
- [ ] Schema imports fixed
- [ ] Keycloak integration tested
- [ ] IBM FHIR Server integration tested
- [ ] Error handling comprehensive
- [ ] Authentication working
- [ ] Authorization (RBAC) working
- [ ] Audit logging implemented
- [ ] Input validation complete

### High Priority (Should Have)
- [ ] Health check endpoint
- [ ] Metrics and monitoring
- [ ] Rate limiting configured
- [ ] Connection pooling
- [ ] Caching strategy
- [ ] Load testing completed
- [ ] Documentation complete
- [ ] Deployment guide
- [ ] Security audit

### Medium Priority (Nice to Have)
- [ ] Distributed tracing
- [ ] Circuit breakers
- [ ] Retry logic
- [ ] Performance optimization
- [ ] Extended resource coverage
- [ ] Advanced search parameters
- [ ] Bulk operations
- [ ] Subscriptions

## Known Issues

1. **Schema Import Conflicts**: Domain modules conflict with central fhir_schemas.py
2. **Test Imports**: Some tests import from wrong path (`src.fhir_mcp` vs `fhir_mcp`)
3. **PySpark Dependency**: Some tests fail due to unexpected pyspark import
4. **Missing Search Schemas**: Many Create schemas lack corresponding Search schemas
5. **Incomplete Documentation**: API documentation needs generation

## Next Steps

### Immediate (This Week)
1. Fix schema import architecture
2. Fix all test imports
3. Remove unnecessary dependencies (pyspark)
4. Add missing Search schemas
5. Get all tests passing

### Short Term (Next 2 Weeks)
1. Test with IBM FHIR Server
2. Test with Keycloak
3. Implement missing critical resources
4. Add comprehensive error handling
5. Complete security audit

### Medium Term (Next Month)
1. Performance optimization
2. Load testing
3. Complete documentation
4. Deployment automation
5. Monitoring and observability

## Support & Resources

- **GitHub**: https://github.com/DrAkhilKolli/FHIR-MCP
- **IBM FHIR Server Docs**: https://ibm.github.io/FHIR/
- **Keycloak Docs**: https://www.keycloak.org/documentation
- **FHIR R4B Spec**: http://hl7.org/fhir/R4B/

## Contact

For testing support or questions:
- Review PRODUCTION_READINESS_ASSESSMENT.md for detailed analysis
- Check README.md for setup instructions
- See .github/copilot-instructions.md for development guidelines

Last Updated: October 15, 2025
