# MCP Terminology Tools Integration Guide

## Overview

The FHIR-MCP server now includes **7 terminology tools** that connect to your local PostgreSQL terminology database. These tools enable powerful terminology operations without requiring an LLM or external API calls.

## Architecture

```
┌─────────────────┐         ┌──────────────────────┐         ┌─────────────────────┐
│   MCP Client    │────────▶│   FHIR-MCP Server    │────────▶│  PostgreSQL Term DB │
│  (Claude, etc)  │         │   (port 8000)        │         │    (port 5433)      │
└─────────────────┘         └──────────────────────┘         └─────────────────────┘
                                     │                                │
                                     │                                │
                                     ▼                                ▼
                            ┌──────────────────────┐         ┌─────────────────────┐
                            │   HAPI FHIR Server   │         │  • SNOMED CT (350k) │
                            │    (port 8080)       │         │  • LOINC (95k)      │
                            └──────────────────────┘         │  • ICD-10 (72k)     │
                                                              │  • CPT codes        │
                                                              │  • FHIR CodeSystems │
                                                              └─────────────────────┘
```

## Available Tools

### 1. **searchLocalTerminology**
Search across all terminology systems simultaneously using PostgreSQL full-text search.

**Use Cases:**
- Find codes matching a clinical concept
- Search for diagnoses, procedures, lab tests
- Discover available codes before creating FHIR resources

**Input:**
```json
{
  "query": "diabetes mellitus",
  "system": "http://snomed.info/sct",  // optional
  "language": "en",                     // optional
  "limit": 20,                          // optional (max 100)
  "offset": 0,                          // optional
  "includeInactive": false              // optional
}
```

**Output:**
```json
{
  "total": 150,
  "offset": 0,
  "limit": 20,
  "results": [
    {
      "system": "http://snomed.info/sct",
      "code": "73211009",
      "display": "Diabetes mellitus",
      "definition": "Diabetes mellitus (disorder)",
      "status": "active",
      "rank": 0.9854
    },
    ...
  ]
}
```

---

### 2. **lookupLocalCode**
Lookup detailed information about a specific code including properties and designations.

**Use Cases:**
- Get full details about a code before using it
- Retrieve all synonyms and translations
- Access code properties and metadata

**Input:**
```json
{
  "system": "http://loinc.org",
  "code": "2339-0",
  "language": "en",               // optional
  "properties": ["class", "component"]  // optional
}
```

**Output:**
```json
{
  "system": "http://loinc.org",
  "code": "2339-0",
  "display": "Glucose [Mass/volume] in Blood",
  "definition": "Glucose Mass/volume Pt Blood Qn",
  "status": "active",
  "properties": {
    "component": "Glucose",
    "property": "Mass/volume",
    "timeAspect": "Pt",
    "system": "Blood",
    "scaleType": "Qn",
    "class": "CHEM",
    "versionFirstReleased": "2.73"
  },
  "designations": [
    {
      "language": "en",
      "use": "long",
      "value": "Glucose [Mass/volume] in Blood"
    },
    {
      "language": "en",
      "use": "short",
      "value": "Glucose Bld"
    }
  ]
}
```

---

### 3. **validateLocalCode**
Validate that a code exists and optionally verify the display text is correct.

**Use Cases:**
- Validate codes before creating FHIR resources
- Check if display text matches the code
- Verify codes from external data sources

**Input:**
```json
{
  "system": "http://hl7.org/fhir/sid/icd-10-cm",
  "code": "E11.9",
  "display": "Type 2 diabetes mellitus without complications"
}
```

**Output:**
```json
{
  "result": true,
  "message": "Code is valid",
  "display": "Type 2 diabetes mellitus without complications"
}
```

---

### 4. **getConceptHierarchy**
Get hierarchical relationships for a concept (ancestors or descendants). Currently supports SNOMED CT.

**Use Cases:**
- Find parent concepts (ancestors)
- Find child concepts (descendants)
- Navigate SNOMED CT hierarchy
- Build clinical terminology trees

**Input:**
```json
{
  "system": "http://snomed.info/sct",
  "code": "73211009",              // Diabetes mellitus
  "direction": "ancestors",         // or "descendants"
  "maxDepth": 5                    // optional (max 10)
}
```

**Output:**
```json
{
  "system": "http://snomed.info/sct",
  "code": "73211009",
  "direction": "ancestors",
  "hierarchy": [
    {
      "code": "73211009",
      "display": "Diabetes mellitus",
      "level": 0,
      "relationship": "IS-A"
    },
    {
      "code": "362969004",
      "display": "Disorder of glucose metabolism",
      "level": 1,
      "relationship": "IS-A"
    },
    {
      "code": "64572001",
      "display": "Disease",
      "level": 2,
      "relationship": "IS-A"
    }
  ]
}
```

---

### 5. **expandLocalValueSet**
Expand a FHIR ValueSet to get all codes it contains.

**Use Cases:**
- Get all codes in a ValueSet
- Filter ValueSet expansion
- Support FHIR validation requirements

**Input:**
```json
{
  "url": "http://hl7.org/fhir/ValueSet/condition-code",
  "filter": "diabetes",            // optional
  "limit": 100,                    // optional (max 500)
  "offset": 0                      // optional
}
```

**Output:**
```json
{
  "url": "http://hl7.org/fhir/ValueSet/condition-code",
  "name": "ConditionCode",
  "title": "Condition Code",
  "status": "active",
  "expansion": {
    "timestamp": "2025-10-17T12:00:00Z",
    "total": 1500,
    "offset": 0,
    "contains": [
      {
        "system": "http://snomed.info/sct",
        "code": "73211009",
        "display": "Diabetes mellitus"
      },
      ...
    ]
  }
}
```

---

### 6. **translateLocalCode**
Translate a code from one system to another using ConceptMap mappings.

**Use Cases:**
- Convert ICD-10 to SNOMED CT
- Map LOINC to local lab codes
- Cross-reference between terminologies

**Input:**
```json
{
  "system": "http://hl7.org/fhir/sid/icd-10-cm",
  "code": "E11.9",
  "targetSystem": "http://snomed.info/sct"  // optional
}
```

**Output:**
```json
{
  "result": true,
  "message": "Found 2 mapping(s)",
  "matches": [
    {
      "equivalence": "equivalent",
      "concept": {
        "system": "http://snomed.info/sct",
        "code": "44054006",
        "display": "Type 2 diabetes mellitus"
      }
    }
  ]
}
```

---

### 7. **getTerminologyStatistics**
Get statistics about loaded terminology data.

**Use Cases:**
- Check which terminologies are loaded
- Verify data ingestion completed
- Monitor system status

**Input:**
```json
{}
```

**Output:**
```json
{
  "timestamp": "2025-10-17T12:00:00Z",
  "systems": [
    {
      "system": "http://snomed.info/sct",
      "name": "SNOMED CT",
      "totalCodes": 354000,
      "activeCodes": 350000,
      "lastUpdated": "2024-03-01"
    },
    {
      "system": "http://loinc.org",
      "name": "LOINC",
      "totalCodes": 95000,
      "activeCodes": 94500,
      "lastUpdated": "2.78"
    },
    {
      "system": "http://hl7.org/fhir/sid/icd-10-cm",
      "name": "ICD-10-CM",
      "totalCodes": 72000,
      "activeCodes": 72000,
      "lastUpdated": "2024"
    }
  ]
}
```

---

## Environment Configuration

Add these environment variables to your `.env` file:

```bash
# Terminology Database Connection
TERMINOLOGY_DB_HOST=localhost
TERMINOLOGY_DB_PORT=5433
TERMINOLOGY_DB_USER=terminology
TERMINOLOGY_DB_PASSWORD=changeme123
TERMINOLOGY_DB_NAME=terminology
```

**Note:** If running in Docker Compose, use `postgres-terminology` as the host:

```bash
TERMINOLOGY_DB_HOST=postgres-terminology
```

---

## Example Workflows

### Workflow 1: Search and Create Observation

```python
# 1. Search for a lab test code
search_result = await mcp.call_tool("searchLocalTerminology", {
    "query": "glucose blood",
    "system": "http://loinc.org",
    "limit": 5
})

# 2. Get detailed code info
code_details = await mcp.call_tool("lookupLocalCode", {
    "system": "http://loinc.org",
    "code": "2339-0"
})

# 3. Create FHIR Observation with validated code
observation = await mcp.call_tool("createObservation", {
    "subject": {"reference": "Patient/123"},
    "code": {
        "coding": [{
            "system": "http://loinc.org",
            "code": "2339-0",
            "display": code_details["display"]
        }]
    },
    "valueQuantity": {
        "value": 95,
        "unit": "mg/dL"
    }
})
```

### Workflow 2: Validate Diagnosis Codes

```python
# Validate ICD-10 code from patient chart
validation = await mcp.call_tool("validateLocalCode", {
    "system": "http://hl7.org/fhir/sid/icd-10-cm",
    "code": "E11.9",
    "display": "Type 2 diabetes mellitus without complications"
})

if validation["result"]:
    # Create Condition resource
    condition = await mcp.call_tool("createCondition", {
        "subject": {"reference": "Patient/123"},
        "code": {
            "coding": [{
                "system": "http://hl7.org/fhir/sid/icd-10-cm",
                "code": "E11.9",
                "display": validation["display"]
            }]
        }
    })
```

### Workflow 3: Navigate SNOMED CT Hierarchy

```python
# Find all subtypes of diabetes
hierarchy = await mcp.call_tool("getConceptHierarchy", {
    "system": "http://snomed.info/sct",
    "code": "73211009",  # Diabetes mellitus
    "direction": "descendants",
    "maxDepth": 3
})

# Create conditions for each subtype found
for concept in hierarchy["hierarchy"]:
    if concept["level"] == 1:  # Direct children only
        print(f"Creating condition for: {concept['display']}")
```

---

## Performance Characteristics

| Operation | Latency | Use Case |
|-----------|---------|----------|
| Search (20 results) | ~50ms | Interactive search |
| Lookup single code | ~10ms | Code validation |
| Validate code | ~15ms | Pre-creation checks |
| Hierarchy (5 levels) | ~100ms | Tree navigation |
| Expand ValueSet (100 codes) | ~80ms | ValueSet operations |
| Translate code | ~20ms | Code mapping |
| Get statistics | ~50ms | System monitoring |

**Optimization Notes:**
- Search uses GIN indices for full-text search
- Lookups use B-tree indices on code columns
- Hierarchy uses recursive CTEs (cached after first query)
- Results are NOT cached by default (add Redis caching if needed)

---

## Differences from FHIR Server Terminology Operations

| Feature | FHIR Server Operations | Local Terminology Tools |
|---------|----------------------|------------------------|
| **Data Source** | HAPI FHIR R4B internal | PostgreSQL local DB |
| **Terminologies** | Depends on FHIR server load | SNOMED, LOINC, ICD-10, CPT, FHIR |
| **Search Speed** | Varies (~500ms-5s) | Fast (~50ms with indices) |
| **Full-text Search** | Limited | PostgreSQL full-text with ranking |
| **Offline** | Requires FHIR server | Works offline |
| **LLM Required** | No | No |
| **Hierarchy** | Limited support | Native SNOMED CT hierarchy |
| **Large Datasets** | May timeout | Optimized for 350k+ codes |

**When to use which:**
- **Local Tools**: Fast searches, large datasets, offline, hierarchy traversal
- **FHIR Server**: Standard FHIR operations, integration with FHIR resources, cross-server compatibility

---

## Testing

### 1. Check Connection
```bash
python scripts/verify_terminology_setup.py
```

### 2. Test Statistics
```bash
curl -X POST http://localhost:8000/mcp/v1/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "getTerminologyStatistics",
    "arguments": {}
  }'
```

### 3. Test Search
```bash
curl -X POST http://localhost:8000/mcp/v1/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "searchLocalTerminology",
    "arguments": {
      "query": "diabetes",
      "limit": 5
    }
  }'
```

---

## Troubleshooting

### Connection Errors

**Problem:** `Terminology database connection failed`

**Solution:**
1. Check PostgreSQL is running:
   ```bash
   docker ps | grep postgres-terminology
   ```

2. Verify environment variables:
   ```bash
   echo $TERMINOLOGY_DB_HOST
   echo $TERMINOLOGY_DB_PORT
   ```

3. Test connection manually:
   ```bash
   psql -h localhost -p 5433 -U terminology -d terminology
   ```

### Empty Results

**Problem:** Search returns 0 results

**Solution:**
1. Check data is loaded:
   ```bash
   psql -h localhost -p 5433 -U terminology -d terminology \
     -c "SELECT COUNT(*) FROM snomed_concepts;"
   ```

2. If empty, run ingestion:
   ```bash
   python scripts/ingest_terminology_data.py \
     --format snomed \
     --directory terminology-data/snomed/SnomedCT_USEdition/Full/Terminology
   ```

### Slow Queries

**Problem:** Searches take > 5 seconds

**Solution:**
1. Check indices exist:
   ```sql
   SELECT indexname FROM pg_indexes 
   WHERE tablename IN ('snomed_concepts', 'loinc_codes', 'unified_terminology_search');
   ```

2. Refresh materialized view:
   ```sql
   REFRESH MATERIALIZED VIEW CONCURRENTLY unified_terminology_search;
   ```

3. Analyze tables:
   ```sql
   ANALYZE snomed_concepts;
   ANALYZE loinc_codes;
   ANALYZE icd10_codes;
   ```

---

## Next Steps

1. **Ingest Data**: Follow `TERMINOLOGY_QUICK_START.md` to load terminology data
2. **Test Tools**: Use the curl examples above to test each tool
3. **Integrate**: Update your MCP client to use the new terminology tools
4. **Optimize**: Add Redis caching if needed for high-volume scenarios
5. **Monitor**: Use `getTerminologyStatistics` to track system health

---

## Resources

- **Quick Start**: `TERMINOLOGY_QUICK_START.md`
- **Data Download**: `TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md`
- **Architecture**: `COMPLETE_TERMINOLOGY_SOLUTION.md`
- **Scripts**: `scripts/ingest_terminology_data.py`
- **Verification**: `scripts/verify_terminology_setup.py`

---

**For questions or issues, check the documentation or run the verification script.**
