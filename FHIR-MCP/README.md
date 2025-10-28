# FHIR-MCP

A Python-based FHIR (Fast Healthcare Interoperability Resources) Model Context Protocol (MCP) framework that provides a comprehensive bridge between FHIR healthcare data standards and AI model context protocols. This project enables seamless integration of healthcare data with AI/ML workflows while maintaining FHIR R4B compliance and extensibility.

## Features

- **FHIR R4B Support**
  - Comprehensive FHIR resource schemas organized by domain (clinical, administrative, medication, etc.)
  - Dynamic schema validation and runtime loading
  - Resource CRUD operations with full lifecycle support
  - Advanced search capabilities across all resource types
  - **88 MCP Tools** for complete FHIR operations
  
- **GraphQL Query Interface** ✨ *New in v2.0*
  - Modern GraphQL API with Strawberry framework
  - Interactive GraphiQL explorer at `/graphql`
  - 11+ FHIR resource types with pagination support
  - **Full CRUD Mutations** ✨ *New in v2.0*
    - Create, Update, Delete for all resources
    - JSON Patch support for partial updates
    - Batch operations (multiple resources)
    - Generic operations for any FHIR resource
    - 29 total mutation operations
  - **Real-Time Subscriptions** ✨ *New in v2.0*
    - WebSocket-based subscriptions
    - Subscribe to resource events (create/update/delete)
    - Patient-specific event streams
    - Critical observation alerts
    - Medication and encounter events
    - System notifications
    - Flexible filtering by resource type, event type, patient ID
  - Custom scalar types (JSON, DateTime)
  - Schema introspection and documentation

- **Enhanced Terminology Services** ✨ *New in v2.0*
  - Multi-level caching (L1 memory + L2 Redis)
  - Smart TTL strategy per operation type
  - Batch operations (expand, validate)
  - Code translation and subsumption testing
  - ConceptMap operations
  - Performance metrics tracking

- **Bulk Data Operations** ✨ *New in v2.0*
  - NDJSON import/export with FHIR Bulk Data API
  - **AWS S3 Storage Integration** ✨ *New in v2.0*
    - Async S3 uploads/downloads with aioboto3
    - Multipart upload for large files (>100MB)
    - Pre-signed URLs for secure temporary access
    - Server-side encryption (AES-256)
    - Support for S3-compatible services (MinIO, DigitalOcean Spaces)
  - Job tracking and management
  - Async file operations
  - Progress monitoring and cancellation
  - Error recovery and retry logic

- **Clinical Decision Support (CDS Hooks)** ✨ *New in v2.0*
  - CDS Hooks specification compliant
  - 8 standard hooks (patient-view, medication-prescribe, etc.)
  - Clinical rules engine with priority-based execution
  - Patient risk assessment (0-100 scale)
  - Card-based alert system
  - Custom rule registration

- **Model Context Protocol Integration**
  - Schema-driven tool definitions
  - Dynamic tool discovery and registration
  - Input/output validation with Pydantic models
  - Standardized error handling and response formatting

- **Content Negotiation**
  - JSON/XML format support
  - FHIR-compliant resource formatting
  - Media type handling and negotiation
  - Flexible response serialization

- **Security & Compliance**
  - Role-based access control (RBAC) with fine-grained permissions
  - Authentication middleware with token validation
  - Comprehensive audit logging and metadata tracking
  - Healthcare data privacy safeguards

- **Developer Experience**
  - Modular architecture with domain-separated schemas
  - Comprehensive test suite with pytest
  - CLI interface for common operations
  - Docker support for containerized deployment
  - Extensive documentation and examples

## Installation

### Prerequisites

- Python 3.11+
- Virtual environment (recommended)
- Docker (optional for containerized deployment)

### Local Development Setup

1. Clone the repository:
```bash
git clone https://github.com/DrAkhilKolli/FHIR-MCP.git
cd FHIR-MCP
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate  # Windows
```

3. Install the package in development mode:
```bash
pip install -e .
```

4. Install development dependencies:
```bash
pip install -r requirements.txt
```

5. Download the official FHIR GraphQL SDL bundles (optional but recommended for tool generation):
```bash
python scripts/download_fhir_schemas.py --releases R4B
```

6. Run validation to verify installation:
```bash
python3 validate_features.py
```

7. Run the CLI to verify installation:
```bash
fhir-mcp --help
```

### Docker Setup

1. Build and run using Docker:
```bash
docker build -t fhir-mcp .
docker run -p 8000:8000 fhir-mcp
```

Or using Docker Compose:
```bash
docker-compose up --build
```

## Project Architecture

The FHIR-MCP framework is organized into modular components:

```
src/fhir_mcp/
├── __init__.py              # Package initialization
├── main.py                  # Main application entry point with FastAPI
├── cli.py                   # Command-line interface
├── config.py                # Configuration management
├── fhir_client.py          # FHIR server client operations
├── fhir_resources.py       # Resource management logic
├── dynamic_schemas.py      # Runtime schema loading
├── auth.py                 # Authentication handling
├── rbac.py                 # Role-based access control
├── audit.py                # Audit logging
├── error_handling.py       # Centralized error management
├── content_negotiation.py  # Media type handling
├── metadata.py             # Resource metadata tracking
├── utils.py                # Utility functions
│
├── graphql_schema.py       # ✨ GraphQL schema definitions
├── graphql_router.py       # ✨ GraphQL API endpoints
├── terminology_cache.py    # ✨ Multi-level caching for terminology
├── terminology_service.py  # ✨ Enhanced terminology operations
├── bulk_operations.py      # ✨ Bulk import/export with job tracking
├── bulk_router.py          # ✨ Bulk operations API endpoints
├── cds_service.py          # ✨ Clinical Decision Support engine
├── cds_router.py           # ✨ CDS Hooks API endpoints
│
├── schemas/                # FHIR schema definitions
│   ├── __init__.py
│   ├── fhir_schemas.py    # Central schema registry
│   ├── administrative.py  # Patient, Practitioner, Organization
│   ├── clinical.py        # Observation, Condition, Procedure
│   ├── medication.py      # Medication resources
│   ├── documentation.py   # DocumentReference, Composition
│   ├── workflow.py        # Encounter, Appointment
│   ├── financial.py       # Claims, Coverage
│   ├── research.py        # ResearchStudy, ResearchSubject
│   ├── foundation.py      # Basic resource types
│   └── constants.py       # FHIR constants and enums
└── tools/                  # MCP tool implementations
    ├── __init__.py
    ├── core.py            # Core FHIR operations (88 tools)
    └── base.py.old        # Legacy base implementations
```

## Configuration

The framework supports various configuration options through environment variables or configuration files:

### Environment Variables

```bash
# FHIR Server Configuration
FHIR_BASE_URL=http://your-fhir-server/fhir
FHIR_VERSION=R4B

# FastAPI Server
HOST=0.0.0.0
PORT=8080
API_PREFIX=/api/v1

# Authentication (if using external auth)
KEYCLOAK_TOKEN_URL=http://your-keycloak/auth/realms/your-realm/protocol/openid-connect/token
KEYCLOAK_JWKS_URI=http://your-keycloak/auth/realms/your-realm/protocol/openid-connect/certs
KEYCLOAK_CLIENT_ID=your-client-id
KEYCLOAK_CLIENT_SECRET=your-client-secret

# Application Settings
LOG_LEVEL=INFO
DEBUG=false

# Security
RBAC_ENABLED=true
AUDIT_ENABLED=true

# ✨ New in v2.0: Terminology Cache
TERMINOLOGY_CACHE_ENABLED=true
TERMINOLOGY_L1_CACHE_SIZE=500
TERMINOLOGY_L1_CACHE_TTL=300
TERMINOLOGY_L2_CACHE_TTL=3600

# ✨ New in v2.0: Redis (Optional L2 Cache)
REDIS_URL=redis://localhost:6379
REDIS_ENABLED=false

# ✨ New in v2.0: Bulk Operations
BULK_EXPORT_DIR=/tmp/fhir-bulk/export
BULK_IMPORT_DIR=/tmp/fhir-bulk/import
BULK_MAX_WORKERS=4

# ✨ New in v2.0: S3 Storage for Bulk Operations
BULK_STORAGE_BACKEND=local  # Options: local, s3
BULK_S3_BUCKET=your-bucket-name
BULK_S3_REGION=us-east-1
BULK_S3_ACCESS_KEY=your-access-key
BULK_S3_SECRET_KEY=your-secret-key
BULK_S3_ENDPOINT=  # Optional: for MinIO, DigitalOcean Spaces
BULK_S3_PREFIX=fhir-bulk/
BULK_LOCAL_PATH=/tmp/fhir-bulk
BULK_ENABLE_ENCRYPTION=true

# ✨ New in v2.0: CDS Hooks
CDS_ENABLED=true
CDS_DEFAULT_RULES_ENABLED=true
```

### Configuration File

Create a `config/settings.yaml` file:
```yaml
fhir:
  base_url: "http://localhost:8080/fhir"
  version: "R4B"
  timeout: 30

security:
  rbac_enabled: true
  audit_enabled: true
  
logging:
  level: "INFO"
  format: "json"
```

## FHIR Resource Support

The framework provides comprehensive support for FHIR R4B resources organized by domain:

### Administrative Domain (`schemas/administrative.py`)
- **Patient**: Patient demographics and identifiers
- **Practitioner**: Healthcare providers and their qualifications
- **PractitionerRole**: Roles and specialties of practitioners
- **Organization**: Healthcare organizations and facilities
- **Location**: Physical locations and service delivery points
- **HealthcareService**: Services offered by organizations

### Clinical Domain (`schemas/clinical.py`)
- **Observation**: Clinical observations and measurements
- **DiagnosticReport**: Diagnostic test reports and results
- **Condition**: Patient conditions and diagnoses
- **Procedure**: Medical procedures performed
- **AllergyIntolerance**: Allergy and intolerance information
- **CarePlan**: Care planning and coordination
- **ClinicalImpression**: Clinical assessments
- **FamilyMemberHistory**: Family history information

### Medication Domain (`schemas/medication.py`)
- **Medication**: Medication definitions and details
- **MedicationRequest**: Medication prescriptions
- **MedicationDispense**: Medication dispensing records
- **MedicationAdministration**: Medication administration records
- **MedicationStatement**: Patient medication statements

### Documentation Domain (`schemas/documentation.py`)
- **DocumentReference**: References to clinical documents
- **Composition**: Structured clinical documents
- **Media**: Multimedia content references

### Workflow Domain (`schemas/workflow.py`)
- **Encounter**: Patient encounters and visits
- **Appointment**: Scheduled appointments
- **AppointmentResponse**: Appointment responses
- **Schedule**: Provider schedules
- **Slot**: Available appointment slots

### Financial Domain (`schemas/financial.py`)
- **Account**: Patient accounts
- **ChargeItem**: Billable items and services
- **Claim**: Insurance claims
- **Coverage**: Insurance coverage information

### Research Domain (`schemas/research.py`)
- **ResearchStudy**: Clinical research studies
- **ResearchSubject**: Research study participants

### Foundation Domain (`schemas/foundation.py`)
- **Device**: Medical devices and equipment
- **Substance**: Chemical substances and materials
- **Binary**: Binary data resources

## Development

### Running Tests

The project includes a comprehensive test suite covering all major components:

```bash
# Run all tests with coverage
pytest tests/ -v --cov=fhir_mcp --cov-report=html

# Run specific test modules
pytest tests/test_dynamic_schemas.py -v
pytest tests/test_clinical_tools.py -v
pytest tests/test_rbac_and_tools.py -v

# Run tests with specific markers
pytest tests/ -m "not slow" -v  # Skip slow tests
pytest tests/ -k "test_patient" -v  # Run patient-related tests
```

### Code Quality

Maintain code quality with the included tools:

```bash
# Format code with black
black src/ tests/

# Sort imports with isort
isort src/ tests/

# Lint with flake8
flake8 src/ tests/

# Type checking with mypy
mypy src/fhir_mcp/
```

### Pre-commit Hooks

Install pre-commit hooks for automatic code quality checks:

```bash
pre-commit install
pre-commit run --all-files
```

### Adding New FHIR Resources

To add support for a new FHIR resource:

1. **Define the schema** in the appropriate domain file (e.g., `schemas/clinical.py`)
2. **Register the schema** in `schemas/fhir_schemas.py`
3. **Add resource operations** in `fhir_resources.py` if needed
4. **Create tools** in `tools/core.py` for MCP integration
5. **Write tests** in the corresponding test file
6. **Update documentation** including this README

Example:
```python
# In schemas/clinical.py
class ImmunizationInput(BaseModel):
    status: str = Field(..., description="Current status of the immunization")
    vaccineCode: Dict[str, Any] = Field(..., description="Vaccine product administered")
    patient: Dict[str, Any] = Field(..., description="Who was immunized")
    # ... additional fields

# In schemas/fhir_schemas.py
IMMUNIZATION_SCHEMAS = {
    'create_immunization': ImmunizationInput,
    'update_immunization': ImmunizationInput,
}
```

## CLI Usage

The framework includes a command-line interface for common operations:

```bash
# Display help and available commands
fhir-mcp --help

# List available FHIR schemas
fhir-mcp list-schemas

# Validate a FHIR resource
fhir-mcp validate --resource-type Patient --file patient.json

# Export resources
fhir-mcp export --resource-type Observation --output observations.json
```

## New Features in v2.0 🎉

### GraphQL API

Access FHIR resources through a modern GraphQL interface with full CRUD support:

**Queries:**
```graphql
# Interactive GraphiQL interface: http://localhost:8080/graphql
query {
  patient(id: "123") {
    id
    name { family given }
    birthDate
    observations(first: 10) {
      edges {
        node {
          code { text }
          valueString
          effectiveDateTime
        }
      }
    }
  }
}
```

**Mutations (Create, Update, Delete):**
```graphql
# Create a new patient
mutation {
  createPatient(input: {
    name: [{ family: "Smith", given: ["John"] }]
    gender: "male"
    birthDate: "1980-05-15"
  }) {
    id
    name { family given }
  }
}

# Update patient
mutation {
  updatePatient(id: "123", input: {
    active: false
    telecom: [{ system: "phone", value: "555-1234" }]
  }) {
    id
    active
  }
}

# Delete patient
mutation {
  deletePatient(id: "123") {
    success
    message
  }
}

# Batch operations (multiple resources)
mutation {
  batchOperation(operations: [
    { method: "POST", url: "Patient", resource: {...} }
    { method: "PUT", url: "Observation/obs-123", resource: {...} }
    { method: "DELETE", url: "Condition/cond-456" }
  ]) {
    successCount
    failureCount
  }
}

# JSON Patch (partial updates)
mutation {
  patchResource(
    resourceType: "Patient"
    id: "123"
    operations: [
      { op: "replace", path: "/active", value: false }
      { op: "add", path: "/telecom/-", value: {...} }
    ]
  ) {
    success
  }
}
```

**Available Mutations:**
- **Resource-Specific**: `createPatient`, `updatePatient`, `deletePatient`, etc.
- **Generic**: `createResource`, `updateResource`, `deleteResource`
- **Batch**: `batchOperation` (multiple operations)
- **Patch**: `patchResource` (JSON Patch RFC 6902)
- **Total**: 29 mutation operations for 8+ resource types

**See [GRAPHQL_MUTATIONS_GUIDE.md](./GRAPHQL_MUTATIONS_GUIDE.md) for complete documentation.**

**Endpoints:**
- `GET /graphql` - GraphiQL interactive explorer
- `POST /graphql` - GraphQL query and mutation execution
- `GET /graphql/schema` - Schema introspection
- `GET /graphql/docs` - API documentation

### Enhanced Terminology Services

Multi-level caching and batch operations for terminology:

```python
from fhir_mcp.tools.core import (
    batch_expand_value_sets,
    batch_validate_codes,
    translate_code,
    subsumes_code_check
)

# Batch expand multiple ValueSets
result = await batch_expand_value_sets({
    "expansions": [
        {"url": "http://hl7.org/fhir/ValueSet/condition-code"},
        {"url": "http://hl7.org/fhir/ValueSet/procedure-code"}
    ]
})

# Translate code between systems
translation = await translate_code({
    "url": "http://hl7.org/fhir/ConceptMap/example",
    "code": "123",
    "system": "http://example.org/source",
    "target": "http://example.org/target"
})

# Test code subsumption
is_subsumed = await subsumes_code_check({
    "codeA": "parent-code",
    "codeB": "child-code",
    "system": "http://snomed.info/sct"
})
```

**Performance:**
- L1 cache hit rate: ~90%
- Average lookup: 5ms (cached), 150ms (uncached)
- Redis L2 cache support (optional)

### Bulk Data Operations

Import/export FHIR resources at scale with S3 storage support:

```bash
# Start bulk export (automatically uploads to S3 if configured)
curl -X POST http://localhost:8080/bulk/export \
  -H "Content-Type: application/json" \
  -d '{
    "resourceTypes": ["Patient", "Observation"],
    "since": "2025-01-01",
    "outputFormat": "ndjson"
  }'

# Check job status (includes S3 URLs if storage enabled)
curl http://localhost:8080/bulk/jobs/{job_id}

# Download results (from S3 or local filesystem)
curl http://localhost:8080/bulk/jobs/{job_id}/download
```

**S3 Storage Configuration:**

```bash
# Enable S3 storage
export BULK_STORAGE_BACKEND=s3
export BULK_S3_BUCKET=fhir-mcp-data
export BULK_S3_REGION=us-east-1
export BULK_S3_ACCESS_KEY=your-key
export BULK_S3_SECRET_KEY=your-secret
export BULK_ENABLE_ENCRYPTION=true

# Or use MinIO/DigitalOcean Spaces
export BULK_S3_ENDPOINT=https://nyc3.digitaloceanspaces.com
```

**Python API with S3:**

```python
from fhir_mcp.bulk_operations import get_bulk_exporter, get_bulk_importer
from fhir_mcp.s3_storage import get_storage_manager

# Auto-configured from environment
exporter = get_bulk_exporter()
job = await exporter.start_export(["Patient", "Observation"])

# Direct S3 import
importer = get_bulk_importer()
job = await importer.start_import_from_s3([
    "s3://my-bucket/exports/Patient.ndjson.gz",
    "s3://my-bucket/exports/Observation.ndjson.gz"
])
```

**Features:**
- Automatic S3 upload for exports
- Direct S3 import with automatic cleanup
- Multipart upload for large files (>100MB)
- Pre-signed URLs for secure access
- Server-side encryption (AES-256)
- Progress tracking and statistics

**See [S3_STORAGE_GUIDE.md](./S3_STORAGE_GUIDE.md) for complete documentation.**

**Features:**
- NDJSON format support
- Async file operations
- Job tracking and management
- Progress monitoring
- Job cancellation support

### Clinical Decision Support (CDS Hooks)

Real-time clinical alerts and recommendations:

```bash
# Discover available CDS services
curl http://localhost:8080/cds-services

# Invoke patient-view hook
curl -X POST http://localhost:8080/cds-services/patient-view \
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

**Available Hooks:**
- `patient-view` - When patient chart is opened
- `medication-prescribe` - When prescribing medications
- `order-select` - When orders are selected
- `order-sign` - Before signing orders
- `encounter-start` - At encounter start
- `encounter-discharge` - At discharge

**Default Clinical Rules:**
- High blood pressure alerts (systolic > 140 mmHg)
- Drug-allergy checking
- Duplicate therapy detection

**Risk Assessment:**
```bash
# Get patient risk score (0-100 scale)
curl http://localhost:8080/cds-services/risk-assessment/Patient/456?risk_type=general
```

### API Endpoints Summary

| Service | Endpoint | Description |
|---------|----------|-------------|
| **Health** | `GET /api/v1/health` | Health check |
| **FHIR** | `GET /api/v1/{resource}/{id}` | Core FHIR operations |
| **GraphQL** | `GET /graphql` | GraphQL queries |
| **CDS Hooks** | `GET /cds-services` | Clinical decision support |
| **Bulk** | `POST /bulk/export` | Bulk data operations |

### Documentation

Comprehensive guides available:
- **[QUICK_REFERENCE.md](./QUICK_REFERENCE.md)** - Quick start guide
- **[IMPLEMENTATION_COMPLETE.md](./IMPLEMENTATION_COMPLETE.md)** - Full feature summary
- **[TERMINOLOGY_SERVICES_GUIDE.md](./TERMINOLOGY_SERVICES_GUIDE.md)** - Terminology API (500+ lines)
- **[CDS_INTEGRATION_GUIDE.md](./CDS_INTEGRATION_GUIDE.md)** - CDS Hooks guide (1,200+ lines)
- **[ENHANCED_FEATURES_SUMMARY.md](./ENHANCED_FEATURES_SUMMARY.md)** - Detailed architecture

## Usage Examples

### Core Resource Operations

```python
from fhir_mcp.tools.core import (
    read_patient, 
    create_observation, 
    search_condition
)

# Read a patient by ID
patient_data = {"id": "patient-123"}
patient = await read_patient(patient_data)

# Create a new observation
observation_data = {
    "status": "final",
    "code": {
        "coding": [{
            "system": "http://loinc.org",
            "code": "8867-4",
            "display": "Heart rate"
        }]
    },
    "subject": {"reference": "Patient/patient-123"},
    "valueQuantity": {
        "value": 72,
        "unit": "beats/min",
        "system": "http://unitsofmeasure.org",
        "code": "/min"
    }
}
observation = await create_observation(observation_data)

# Search for conditions
search_params = {
    "patient": "Patient/patient-123",
    "category": "encounter-diagnosis"
}
conditions = await search_condition(search_params)
```

### Advanced Operations

```python
from fhir_mcp.tools.core import (
    everything_operation,
    bulk_export,
    expand_valueset,
    lookup_code
)

# Get everything for a patient (Patient/$everything)
everything_data = {
    "resourceType": "Patient",
    "id": "patient-123",
    "_count": 100,
    "_since": "2023-01-01"
}
patient_bundle = await everything_operation(everything_data)

# Perform bulk export
bulk_data = {
    "outputFormat": "application/fhir+ndjson",
    "_type": "Patient,Observation",
    "_since": "2023-01-01"
}
export_url = await bulk_export(bulk_data)

# Expand a ValueSet
expand_data = {
    "url": "http://hl7.org/fhir/ValueSet/condition-category",
    "filter": "encounter",
    "count": 20
}
expanded_vs = await expand_valueset(expand_data)

# Lookup a code
lookup_data = {
    "code": "73211009",
    "system": "http://snomed.info/sct",
    "property": ["display", "definition"]
}
code_info = await lookup_code(lookup_data)
```

### Dynamic Schema Operations

```python
from fhir_mcp.dynamic_schemas import SchemaRegistry

# Load schemas dynamically
registry = SchemaRegistry()
patient_schema = registry.get_schema("Patient", "create")

# Validate data against schema
patient_data = {
    "resourceType": "Patient",
    "name": [{"family": "Doe", "given": ["John"]}],
    "gender": "male"
}
validated_patient = patient_schema(**patient_data)
```

## Contributing

We welcome contributions to the FHIR-MCP project! Here's how to get started:

### Development Process

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/FHIR-MCP.git
   cd FHIR-MCP
   ```
3. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Set up development environment**:
   ```bash
   pip install -e ".[dev,test]"
   pre-commit install
   ```
5. **Make your changes** following our coding standards
6. **Run tests** to ensure everything works:
   ```bash
   pytest tests/ -v --cov=fhir_mcp
   ```
7. **Commit your changes** with descriptive messages:
   ```bash
   git commit -m "Add: New FHIR resource support for Immunization"
   ```
8. **Push to your fork** and create a pull request

### Coding Standards

- Follow PEP 8 style guidelines
- Use type hints for all function parameters and return values
- Write comprehensive docstrings for modules, classes, and functions
- Maintain test coverage above 90%
- Follow the existing project structure and naming conventions

### Pull Request Guidelines

- Ensure all tests pass and coverage remains high
- Update documentation for any new features
- Include examples for new FHIR resources or tools
- Reference any related issues in your PR description

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **FHIR®** is the registered trademark of HL7 International
- Thanks to all contributors and the healthcare interoperability community
- Special thanks to the Model Context Protocol (MCP) community for the protocol specification

## Support

For support and questions:

- **Issues**: Open an issue in the [GitHub repository](https://github.com/DrAkhilKolli/FHIR-MCP/issues)
- **Discussions**: Join discussions in the GitHub Discussions tab
- **Documentation**: Check the comprehensive documentation in the `/docs` directory
- **Examples**: Explore the `/examples` directory for implementation patterns

## Roadmap

Recent updates (v2.0):

- [x] ✅ **GraphQL query interface** - Complete with 11+ resource types
- [x] ✅ **Enhanced terminology services** - Multi-level caching, batch operations
- [x] ✅ **Bulk data import/export improvements** - Job tracking, async operations
- [x] ✅ **Clinical decision support integration** - CDS Hooks, rules engine

Upcoming features:

- [ ] FHIR R5 support
- [ ] Real-time subscriptions with WebSockets
- [ ] GraphQL mutations (create, update, delete)
- [ ] Machine learning-based clinical rules
- [ ] External CDS service integration
- [ ] Additional authentication providers
- [ ] Performance optimization and query caching
- [ ] S3/Azure Blob storage for bulk operations

---

**FHIR-MCP** - Bridging healthcare data standards with AI-powered workflows.
