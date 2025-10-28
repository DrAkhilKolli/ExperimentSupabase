# MCP Terminology Tools Integration Guide

**Complete Guide for Using Local Terminology Database with FHIR-MCP Server**

---

## Overview

This guide explains how to use the MCP terminology tools that connect to your local PostgreSQL terminology database. These tools provide **fast, local terminology operations** without requiring LLM or external API calls.

### What's Available

✅ **7 MCP Tools** for terminology operations:
1. `searchLocalTerminology` - Search across all terminology systems
2. `lookupLocalCode` - Get detailed code information
3. `validateLocalCode` - Validate codes and display text
4. `getConceptHierarchy` - Get parent/child relationships (SNOMED)
5. `expandLocalValueSet` - Expand FHIR ValueSets
6. `translateLocalCode` - Translate codes between systems
7. `getTerminologyStatistics` - Get database statistics

### Architecture

```
┌─────────────────────┐
│   MCP Client        │
│  (Claude Desktop,   │
│   VSCode, etc.)     │
└──────────┬──────────┘
           │ MCP Protocol
           ↓
┌─────────────────────┐
│  FHIR-MCP Server    │ Port 8000
│  (FastAPI)          │
│  + Terminology      │
│    Tools            │
└──────────┬──────────┘
           │ asyncpg
           ↓
┌─────────────────────┐
│  PostgreSQL DB      │ Port 5433
│  (Terminology)      │
│  - SNOMED CT        │
│  - LOINC            │
│  - ICD-10-CM        │
│  - CPT              │
│  - FHIR Codes       │
└─────────────────────┘
```

---

## Prerequisites

Before using the MCP terminology tools, ensure:

1. ✅ **Database Running**: PostgreSQL terminology service on port 5433
2. ✅ **Data Ingested**: At least one terminology dataset loaded
3. ✅ **Environment Variables**: Connection parameters configured
4. ✅ **MCP Server**: FHIR-MCP server running on port 8000

### Check Database Status

```bash
# Check if PostgreSQL is running
docker ps | grep postgres-terminology

# Verify connection
psql -h localhost -p 5433 -U terminology -d terminology -c "\dt"

# Check data counts
psql -h localhost -p 5433 -U terminology -d terminology -c \
  "SELECT 'SNOMED', COUNT(*) FROM snomed_concepts
   UNION ALL
   SELECT 'LOINC', COUNT(*) FROM loinc_codes
   UNION ALL
   SELECT 'ICD-10', COUNT(*) FROM icd10_codes;"
```

---

## Environment Configuration

The terminology tools read connection parameters from environment variables:

```bash
# Add to .env or docker-compose environment
TERMINOLOGY_DB_HOST=localhost
TERMINOLOGY_DB_PORT=5433
TERMINOLOGY_DB_USER=terminology
TERMINOLOGY_DB_PASSWORD=changeme123
TERMINOLOGY_DB_NAME=terminology
```

### Docker Compose Setup

If running FHIR-MCP in Docker, ensure network connectivity:

```yaml
services:
  fhir-mcp:
    environment:
      - TERMINOLOGY_DB_HOST=postgres-terminology
      - TERMINOLOGY_DB_PORT=5432  # Internal Docker port
    depends_on:
      - postgres-terminology
    networks:
      - fhir-network

  postgres-terminology:
    networks:
      - fhir-network
```

---

## Tool Usage Examples

### 1. Search Across All Terminologies

**Use Case**: Find concepts matching a query across SNOMED CT, LOINC, ICD-10, etc.

```json
{
  "tool": "searchLocalTerminology",
  "arguments": {
    "query": "diabetes mellitus",
    "limit": 20,
    "includeInactive": false
  }
}
```

**Response**:
```json
{
  "results": [
    {
      "code": "73211009",
      "system": "http://snomed.info/sct",
      "display": "Diabetes mellitus",
      "definition": "A metabolic disorder...",
      "status": "active"
    },
    {
      "code": "E11",
      "system": "http://hl7.org/fhir/sid/icd-10-cm",
      "display": "Type 2 diabetes mellitus",
      "status": "active"
    }
  ],
  "total": 15,
  "hasMore": false
}
```

### 2. Lookup Code Details

**Use Case**: Get complete information about a specific code.

```json
{
  "tool": "lookupLocalCode",
  "arguments": {
    "system": "http://snomed.info/sct",
    "code": "73211009"
  }
}
```

**Response**:
```json
{
  "code": "73211009",
  "system": "http://snomed.info/sct",
  "display": "Diabetes mellitus",
  "definition": "A metabolic disorder characterized by...",
  "status": "active",
  "properties": {
    "effectiveTime": "20020131",
    "moduleId": "900000000000207008"
  },
  "designations": [
    {
      "language": "en",
      "use": "FSN",
      "value": "Diabetes mellitus (disorder)"
    }
  ]
}
```

### 3. Validate Code

**Use Case**: Verify a code exists and optionally check display text.

```json
{
  "tool": "validateLocalCode",
  "arguments": {
    "system": "http://loinc.org",
    "code": "2339-0",
    "display": "Glucose [Mass/volume] in Blood"
  }
}
```

**Response**:
```json
{
  "result": true,
  "display": "Glucose [Mass/volume] in Blood",
  "message": "Code is valid"
}
```

### 4. Get Concept Hierarchy

**Use Case**: Find parent or child concepts (SNOMED CT only).

```json
{
  "tool": "getConceptHierarchy",
  "arguments": {
    "system": "http://snomed.info/sct",
    "code": "73211009",
    "direction": "ancestors",
    "maxDepth": 3
  }
}
```

**Response**:
```json
{
  "concept": {
    "code": "73211009",
    "display": "Diabetes mellitus"
  },
  "relations": [
    {
      "code": "362969004",
      "display": "Disorder of glucose metabolism",
      "relationship": "is-a",
      "depth": 1
    },
    {
      "code": "64572001",
      "display": "Disease",
      "relationship": "is-a",
      "depth": 2
    }
  ]
}
```

### 5. Expand ValueSet

**Use Case**: Get all codes contained in a FHIR ValueSet.

```json
{
  "tool": "expandLocalValueSet",
  "arguments": {
    "url": "http://example.org/ValueSet/diabetes-types",
    "filter": "type 2",
    "count": 50,
    "offset": 0
  }
}
```

**Response**:
```json
{
  "expansion": {
    "contains": [
      {
        "system": "http://snomed.info/sct",
        "code": "44054006",
        "display": "Type 2 diabetes mellitus"
      },
      {
        "system": "http://hl7.org/fhir/sid/icd-10-cm",
        "code": "E11",
        "display": "Type 2 diabetes mellitus"
      }
    ],
    "total": 2
  }
}
```

### 6. Translate Code

**Use Case**: Map a code from one system to another.

```json
{
  "tool": "translateLocalCode",
  "arguments": {
    "code": "73211009",
    "system": "http://snomed.info/sct",
    "targetSystem": "http://hl7.org/fhir/sid/icd-10-cm"
  }
}
```

**Response**:
```json
{
  "matches": [
    {
      "equivalence": "equivalent",
      "concept": {
        "system": "http://hl7.org/fhir/sid/icd-10-cm",
        "code": "E11.9",
        "display": "Type 2 diabetes mellitus without complications"
      }
    },
    {
      "equivalence": "narrower",
      "concept": {
        "system": "http://hl7.org/fhir/sid/icd-10-cm",
        "code": "E11.65",
        "display": "Type 2 diabetes mellitus with hyperglycemia"
      }
    }
  ]
}
```

### 7. Get Statistics

**Use Case**: Check what terminology data is loaded.

```json
{
  "tool": "getTerminologyStatistics",
  "arguments": {}
}
```

**Response**:
```json
{
  "timestamp": "2025-10-17T10:30:00Z",
  "systems": [
    {
      "system": "http://snomed.info/sct",
      "name": "SNOMED CT US Edition",
      "totalCodes": 352483,
      "activeCodes": 349821,
      "lastUpdated": "2024-09-01"
    },
    {
      "system": "http://loinc.org",
      "name": "LOINC",
      "totalCodes": 95000,
      "activeCodes": 95000,
      "lastUpdated": "2024-06-01"
    },
    {
      "system": "http://hl7.org/fhir/sid/icd-10-cm",
      "name": "ICD-10-CM",
      "totalCodes": 72185,
      "activeCodes": 72185,
      "lastUpdated": "2024-10-01"
    }
  ]
}
```

---

## Integration with MCP Clients

### Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "fhir-mcp": {
      "command": "docker",
      "args": ["exec", "-i", "fhir-mcp", "python", "-m", "fhir_mcp.server"],
      "env": {
        "TERMINOLOGY_DB_HOST": "postgres-terminology",
        "TERMINOLOGY_DB_PORT": "5432"
      }
    }
  }
}
```

### VSCode MCP Extension

Configure in `.vscode/mcp.json`:

```json
{
  "servers": {
    "fhir-mcp": {
      "command": "python",
      "args": ["-m", "fhir_mcp.server"],
      "env": {
        "TERMINOLOGY_DB_HOST": "localhost",
        "TERMINOLOGY_DB_PORT": "5433"
      }
    }
  }
}
```

---

## Performance Considerations

### Search Performance

- **Full-text search**: Uses PostgreSQL GIN indices
- **Typical response time**: 10-50ms for searches
- **Large result sets**: Use pagination (`limit` + `offset`)

### Connection Pooling

The terminology tools use connection pooling:
- **Min connections**: 5
- **Max connections**: 20
- **Connection timeout**: 30 seconds

### Caching

Consider adding Redis caching for frequently accessed codes:

```python
# In fhir_mcp/terminology/terminology_tools.py
# Add Redis caching layer (optional optimization)
```

---

## Troubleshooting

### Connection Errors

**Problem**: `Connection refused to localhost:5433`

**Solution**:
```bash
# Check if PostgreSQL is running
docker ps | grep postgres-terminology

# If not running, start it
docker-compose up -d postgres-terminology
```

### Empty Results

**Problem**: Search returns no results

**Solution**:
```bash
# Verify data is loaded
python scripts/verify_terminology_setup.py

# Check specific tables
psql -h localhost -p 5433 -U terminology -d terminology \
  -c "SELECT COUNT(*) FROM snomed_concepts;"
```

### Slow Queries

**Problem**: Searches taking > 1 second

**Solution**:
```sql
-- Check if indices exist
SELECT indexname FROM pg_indexes WHERE tablename = 'snomed_concepts';

-- Rebuild materialized view
REFRESH MATERIALIZED VIEW CONCURRENTLY unified_terminology_search;

-- Analyze tables
ANALYZE snomed_concepts;
ANALYZE loinc_codes;
ANALYZE icd10_codes;
```

---

## Testing

### Manual Testing

```bash
# Test search
curl -X POST http://localhost:8000/mcp/tools/searchLocalTerminology \
  -H "Content-Type: application/json" \
  -d '{"query": "diabetes", "limit": 5}'

# Test lookup
curl -X POST http://localhost:8000/mcp/tools/lookupLocalCode \
  -H "Content-Type: application/json" \
  -d '{"system": "http://snomed.info/sct", "code": "73211009"}'
```

### Automated Testing

```bash
# Run terminology tools tests
pytest tests/test_terminology_tools.py -v

# Run integration tests
pytest tests/test_terminology_integration.py -v
```

---

## Advanced Usage

### Custom Terminology Extensions

Add custom code systems to the database:

```sql
-- Add custom codes
INSERT INTO fhir_code_systems (url, name, version, status, content, publisher)
VALUES (
  'http://example.org/CodeSystem/custom',
  'Custom Codes',
  '1.0.0',
  'active',
  'complete',
  'Example Organization'
);

INSERT INTO fhir_concepts (code_system_id, code, display, definition)
VALUES (
  (SELECT id FROM fhir_code_systems WHERE url = 'http://example.org/CodeSystem/custom'),
  'CUSTOM001',
  'Custom Code 1',
  'Definition of custom code'
);
```

### Bulk Operations

For bulk validation or lookup operations, use the database directly:

```python
import asyncpg

async def bulk_validate(codes):
    """Validate multiple codes efficiently."""
    conn = await asyncpg.connect(
        host='localhost',
        port=5433,
        user='terminology',
        password='changeme123',
        database='terminology'
    )
    
    results = await conn.fetch("""
        SELECT code, display, active
        FROM snomed_concepts
        WHERE code = ANY($1::text[])
    """, codes)
    
    await conn.close()
    return results
```

---

## Next Steps

1. **Load Data**: Follow `TERMINOLOGY_QUICK_START.md` to ingest terminology data
2. **Test Tools**: Use examples above to test each MCP tool
3. **Integrate**: Connect your MCP client (Claude Desktop, VSCode, etc.)
4. **Monitor**: Check performance and optimize as needed
5. **Extend**: Add custom code systems and ValueSets as required

---

## Additional Resources

- **Main Documentation**: `COMPLETE_TERMINOLOGY_SOLUTION.md`
- **Quick Start**: `TERMINOLOGY_QUICK_START.md`
- **Data Download**: `TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md`
- **Ingestion Scripts**: `INGESTION_SCRIPTS_GUIDE.md`
- **API Reference**: `TERMINOLOGY_QUICK_REFERENCE.md`

---

**Last Updated**: October 17, 2025
**Version**: 1.0.0
