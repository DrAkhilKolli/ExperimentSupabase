# CliniVault AI Agents

LangGraph-based AI agents for intelligent healthcare workflows with FHIR-MCP integration.

## Architecture

```
Frontend (CliniDeskUI) 
    ↓ HTTP/WebSocket
AI Agent API (FastAPI)
    ↓ LangGraph
Agent Orchestrator
    ├─→ FHIR-MCP Tools (MCP Protocol)
    ├─→ Keycloak Auth
    ├─→ Supabase Storage
    └─→ LLM Providers (OpenAI/Anthropic)
```

## Features

- **LangGraph Agents**: State-based agent workflows
- **FHIR Integration**: Access patient data via FHIR-MCP tools
- **Multi-Tenant**: Tenant isolation via Keycloak tokens
- **Streaming**: Real-time agent responses via WebSocket
- **Memory**: Conversation history in Supabase
- **File Access**: Medical documents via S3/Supabase
- **Observability**: Prometheus metrics, structured logging

## Agent Types

1. **Diagnostic Assistant**: Differential diagnosis, clinical decision support
2. **Clinical Documentation**: SOAP notes, discharge summaries, referral letters
3. **Patient Education**: Personalized health information, medication instructions
4. **Medical Coding**: ICD-10, CPT code suggestions
5. **Drug Interaction Checker**: Medication safety analysis
6. **Treatment Planning**: Evidence-based care plans

## Quick Start

```bash
# Install dependencies
poetry install

# Copy environment template
cp .env.example .env.local

# Configure .env.local with:
# - KEYCLOAK_URL, REALM, CLIENT_ID, CLIENT_SECRET
# - FHIR_MCP_URL
# - SUPABASE_URL, SUPABASE_KEY
# - OPENAI_API_KEY or ANTHROPIC_API_KEY

# Run development server
poetry run uvicorn src.main:app --reload --port 8001

# Run with Docker
docker build -t clinivault-ai-agents .
docker run -p 8001:8001 --env-file .env.local clinivault-ai-agents
```

## API Endpoints

```
POST   /api/v1/agents/invoke          - Single agent invocation
POST   /api/v1/agents/stream          - Streaming agent response
WS     /api/v1/agents/ws/{session_id} - WebSocket connection
GET    /api/v1/agents/types           - List available agents
GET    /api/v1/sessions/{session_id}  - Get conversation history
DELETE /api/v1/sessions/{session_id}  - Clear session
GET    /health                         - Health check
GET    /metrics                        - Prometheus metrics
```

## Usage Example

```python
import httpx

# Authenticate with Keycloak
token = get_keycloak_token(username, password)

# Invoke diagnostic assistant
response = httpx.post(
    "http://localhost:8001/api/v1/agents/invoke",
    headers={
        "Authorization": f"Bearer {token}",
        "X-TENANT": "tenant_a"
    },
    json={
        "agent_type": "diagnostic_assistant",
        "input": "Patient presents with fever, cough, and fatigue for 3 days",
        "patient_id": "123",
        "session_id": "session_abc"
    }
)

print(response.json()["output"])
```

## Configuration

See `.env.example` for all configuration options.

## Development

```bash
# Run tests
poetry run pytest

# Format code
poetry run black src/

# Lint
poetry run ruff check src/

# Type check
poetry run mypy src/
```

## Deployment

See `docker-compose.yml` for local deployment with full stack.

## License

MIT
