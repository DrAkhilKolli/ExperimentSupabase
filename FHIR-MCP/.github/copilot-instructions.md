# Copilot Instructions for FHIR-MCP

## Project Overview
FHIR-MCP is a Python-based framework for working with FHIR (Fast Healthcare Interoperability Resources) and Model Context Protocols. The codebase is organized for modularity, extensibility, and healthcare data interoperability, with a focus on dynamic schema handling and robust resource management.

## Architecture & Major Components
- **src/fhir_mcp/**: Core package. Contains modules for FHIR resource management (`fhir_resources.py`), client logic (`fhir_client.py`), dynamic schema handling (`dynamic_schemas.py`), RBAC (`rbac.py`), auditing (`audit.py`), authentication (`auth.py`), and error handling (`error_handling.py`).
- **src/fhir_mcp/schemas/**: Contains schema definitions grouped by FHIR domains (e.g., `clinical.py`, `administrative.py`, `medication.py`). `fhir_schemas.py` is a central entry point for schema logic.
- **src/fhir_mcp/tools/**: Utility and core logic for tool operations, including base and core implementations.
- **tests/**: Pytest-based test suite covering all major modules and resource types. Test files are named by domain and feature (e.g., `test_dynamic_schemas.py`, `test_clinical_tools.py`).

## Developer Workflows
- **Build & Install**: Use `pyproject.toml` and `setup.cfg` for packaging. Install dependencies with `pip install -r requirements.txt`.
- **Testing**: Run all tests with `pytest tests/`. Individual tests can be run by specifying the test file (e.g., `pytest tests/test_dynamic_schemas.py`).
- **CLI**: Entry point for command-line operations is `src/fhir_mcp/cli.py`.
- **Docker**: Use `Dockerfile` and `docker-compose.yml` for containerized development and deployment. Build with `docker-compose build`, run with `docker-compose up`.

## Project-Specific Patterns & Conventions
- **Schema Modularity**: New FHIR domains should be added as separate modules in `src/fhir_mcp/schemas/` and registered in `fhir_schemas.py`.
- **Resource Extensions**: Extend FHIR resources by adding logic to `fhir_resources.py` and corresponding schema files.
- **Error Handling**: Centralized in `error_handling.py`; all exceptions should be routed through this module.
- **RBAC & Auth**: Role-based access and authentication logic are separated into `rbac.py` and `auth.py` for clarity and extensibility.
- **Content Negotiation**: Managed in `content_negotiation.py` for flexible API responses.

## Integration Points & External Dependencies
- **FHIR Libraries**: Integrates with external FHIR parsing/validation libraries (see `requirements.txt`).
- **Dynamic Schemas**: Supports runtime schema loading and validation via `dynamic_schemas.py`.
- **Audit & Metadata**: All resource changes and metadata are tracked in `audit.py` and `metadata.py`.

## Example Patterns
- To add a new FHIR resource type:
	1. Create a schema in `src/fhir_mcp/schemas/`.
	2. Register it in `fhir_schemas.py`.
	3. Add resource logic in `fhir_resources.py`.
	4. Write tests in `tests/`.
- To extend CLI functionality, update `cli.py` and add corresponding tests.

## References
- Main package: `src/fhir_mcp/`
- Schemas: `src/fhir_mcp/schemas/`
- Tools: `src/fhir_mcp/tools/`
- Tests: `tests/`
- Docker: `Dockerfile`, `docker-compose.yml`
- Build: `pyproject.toml`, `setup.cfg`, `requirements.txt`

---
**Update this file as the codebase evolves. Provide feedback if any section is unclear or missing critical details.**
