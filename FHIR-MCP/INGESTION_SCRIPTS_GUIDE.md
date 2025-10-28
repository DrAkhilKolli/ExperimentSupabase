# 🎯 Ingestion Scripts - Complete Guide

## ✅ What Has Been Created

### **1. Complete Ingestion Manager** ✅
**File:** `src/fhir_mcp/terminology/ingestion_manager.py`

**Supports ALL Data Formats:**
- ✅ **SNOMED CT** - RF2 format (tab-separated files)
- ✅ **LOINC** - CSV format (Loinc_2.81 and later)
- ✅ **ICD-10-CM** - XML format
- ✅ **FHIR CodeSystem** - JSON format
- ✅ **FHIR ValueSet** - JSON format
- ✅ **FHIR ConceptMap** - JSON format

### **2. Test Script** ✅
**File:** `scripts/test_terminology_ingestion.py`

Validates ingestion and tests queries.

---

## 📦 Data Format Details

### **1. SNOMED CT (RF2 Format)**
```
Format: Tab-separated text files (RF2 - Release Format 2)
Structure:
  SnomedCT_InternationalRF2_PRODUCTION_20230901T120000Z/
  ├── Snapshot/
  │   └── Terminology/
  │       ├── sct2_Concept_Snapshot_INT_20230901.txt
  │       ├── sct2_Description_Snapshot_INT_20230901.txt
  │       └── sct2_Relationship_Snapshot_INT_20230901.txt
  ├── Delta/
  └── Full/

Files:
  - Concepts: ~350,000 rows
  - Descriptions: ~1,200,000 rows
  - Relationships: ~2,000,000 rows

Ingestion: Automatic RF2 parser handles all files
```

### **2. LOINC (CSV Format)**
```
Format: CSV (comma-separated values)
Structure:
  Loinc_2.81/
  ├── Loinc.csv                    (main codes)
  ├── LoincPartLink_Primary.csv    (hierarchies)
  └── AnswerList.csv               (answer values)

Files:
  - Loinc.csv: ~95,000 rows

Columns:
  LOINC_NUM, COMPONENT, PROPERTY, TIME_ASPCT, SYSTEM,
  SCALE_TYP, METHOD_TYP, CLASS, LONG_COMMON_NAME,
  SHORTNAME, STATUS, DISPLAY_NAME

Ingestion: CSV reader parses all columns
```

### **3. ICD-10-CM (XML Format)**
```
Format: XML
Structure:
  icd10cm_tabular_2024.xml

XML Schema:
  <ICD10CM.tabular>
    <chapter>
      <section>
        <diag>
          <name>code</name>
          <desc>description</desc>
          <inclusionTerm>...</inclusionTerm>
          <excludes>...</excludes>
        </diag>
      </section>
    </chapter>
  </ICD10CM.tabular>

Codes: ~72,000

Ingestion: XML parser extracts all codes with hierarchy
```

### **4. FHIR Terminology (JSON Format)**
```
Format: JSON (FHIR R4B)
Structure:
  fhir/
  ├── CodeSystem-*.json
  ├── ValueSet-*.json
  └── ConceptMap-*.json

JSON Schema (CodeSystem example):
  {
    "resourceType": "CodeSystem",
    "id": "example",
    "url": "http://example.org/fhir/CodeSystem/example",
    "version": "1.0.0",
    "name": "ExampleCodeSystem",
    "status": "active",
    "content": "complete",
    "concept": [...]
  }

Ingestion: JSON parser loads all FHIR resources
```

---

## 🚀 Usage

### **Step 1: Prepare Data Directory**

```bash
# Create directory structure
mkdir -p terminology-data/{snomed,loinc,icd10,fhir}

# Your directory should look like:
terminology-data/
├── SnomedCT_InternationalRF2_PRODUCTION_20230901T120000Z/
├── Loinc_2.81/
├── icd10cm_tabular_2024.xml
└── fhir/
    ├── CodeSystem-*.json
    ├── ValueSet-*.json
    └── ConceptMap-*.json
```

### **Step 2: Run Ingestion**

```bash
# Run ingestion manager
python src/fhir_mcp/terminology/ingestion_manager.py terminology-data/

# Expected output:
# ================================================================================
# 🚀 STARTING COMPLETE TERMINOLOGY INGESTION
# ================================================================================
# 
# ================================================================================
# 1️⃣  SNOMED CT (RF2 Format)
# ================================================================================
# 📦 Ingesting SNOMED CT from RF2 files: ...
# ✅ RF2 validation passed
# 📖 Loading SNOMED CT concepts...
#    Read 350,000 concepts from RF2 file
# ✅ Loaded 350,000 SNOMED CT concepts
# ...
# 
# 🎉 COMPLETE TERMINOLOGY INGESTION FINISHED!
# 📊 STATISTICS:
#    SNOMED CT:
#       Concepts: 350,000
#       Descriptions: 1,200,000
#       Relationships: 2,000,000
#    LOINC:
#       Codes: 95,000
#    ICD-10-CM:
#       Codes: 72,000
#    FHIR CodeSystems: 5
#    FHIR ValueSets: 10
#    FHIR ConceptMaps: 2
# 
# ⏱️  Total Time: 2400.0 seconds (40.0 minutes)
```

### **Step 3: Test Ingestion**

```bash
# Run test script
python scripts/test_terminology_ingestion.py

# Expected output:
# ================================================================================
# 🧪 TESTING TERMINOLOGY INGESTION
# ================================================================================
# 
# 1️⃣  Testing SNOMED CT...
#    ✅ Concepts: 350,000
#    ✅ Descriptions: 1,200,000
#    ✅ Relationships: 2,000,000
#    📝 Sample: 73211009 - Diabetes mellitus (disorder)
# 
# 2️⃣  Testing LOINC...
#    ✅ Codes: 95,000
#    📝 Sample: 2345-7 - Glucose [Mass/volume] in Serum or Plasma
# 
# ...
# 
# ✅ INGESTION TEST PASSED!
```

---

## 🎨 Format-Specific Examples

### **Example 1: Ingest Only SNOMED CT**

```python
import asyncio
from pathlib import Path
from fhir_mcp.terminology.ingestion_manager import TerminologyIngestionManager

async def main():
    db_config = {
        "host": "localhost",
        "port": 5433,
        "database": "terminology",
        "user": "terminology",
        "password": "changeme123"
    }
    
    manager = TerminologyIngestionManager(db_config)
    await manager.connect()
    
    # Ingest only SNOMED CT
    snomed_path = Path("terminology-data/SnomedCT_InternationalRF2_PRODUCTION_20230901T120000Z")
    await manager.ingest_snomed_rf2(snomed_path)
    
    await manager.close()

asyncio.run(main())
```

### **Example 2: Ingest Only LOINC**

```python
import asyncio
from pathlib import Path
from fhir_mcp.terminology.ingestion_manager import TerminologyIngestionManager

async def main():
    db_config = {
        "host": "localhost",
        "port": 5433,
        "database": "terminology",
        "user": "terminology",
        "password": "changeme123"
    }
    
    manager = TerminologyIngestionManager(db_config)
    await manager.connect()
    
    # Ingest only LOINC
    loinc_path = Path("terminology-data/Loinc_2.81")
    await manager.ingest_loinc_csv(loinc_path)
    
    await manager.close()

asyncio.run(main())
```

### **Example 3: Ingest Only FHIR CodeSystems**

```python
import asyncio
from pathlib import Path
from fhir_mcp.terminology.ingestion_manager import TerminologyIngestionManager

async def main():
    db_config = {
        "host": "localhost",
        "port": 5433,
        "database": "terminology",
        "user": "terminology",
        "password": "changeme123"
    }
    
    manager = TerminologyIngestionManager(db_config)
    await manager.connect()
    
    # Ingest FHIR resources
    fhir_path = Path("terminology-data/fhir")
    await manager.ingest_fhir_codesystem(fhir_path)
    await manager.ingest_fhir_valueset(fhir_path)
    await manager.ingest_fhir_conceptmap(fhir_path)
    
    await manager.close()

asyncio.run(main())
```

---

## 📊 Expected Timeline

```
Terminology    | Data Size | Ingestion Time | Notes
---------------|-----------|----------------|---------------------------
SNOMED CT      | 8 GB      | 45-60 min      | Largest dataset
LOINC          | 800 MB    | 10-15 min      | CSV format is fast
ICD-10-CM      | 200 MB    | 5-10 min       | XML parsing
FHIR Resources | Variable  | 2-5 min        | Depends on count
Index Refresh  | -         | 5-10 min       | Materialized views
Total          | ~10 GB    | 60-90 min      | All terminologies
```

---

## 🔍 Query Examples (After Ingestion)

### **1. Search Across All Terminologies**

```sql
-- Full-text search
SELECT * FROM search_all_terminologies('diabetes', NULL, 10);

-- Results:
-- code_system | system_uri              | code     | display
-- ------------|-------------------------|----------|------------------
-- SNOMED      | http://snomed.info/sct  | 73211009 | Diabetes mellitus
-- LOINC       | http://loinc.org        | 2345-7   | Glucose level
-- ICD-10-CM   | http://...icd-10-cm     | E11      | Type 2 diabetes
```

### **2. Get Concept Hierarchy**

```sql
-- Get ancestors of a concept
SELECT * FROM get_concept_ancestors('73211009', 'SNOMED');

-- Results:
-- ancestor_code | ancestor_display              | level
-- --------------|-------------------------------|------
-- 64572001      | Disease                       | 1
-- 362965005     | Disorder of body system       | 2
-- 362969004     | Disorder of endocrine system  | 3
```

### **3. Search by Code System**

```sql
-- Search only SNOMED
SELECT code, display 
FROM unified_terminology_search
WHERE code_system = 'SNOMED' 
  AND search_text @@ 'hypertension'
LIMIT 10;
```

---

## 🆘 Troubleshooting

### **Issue 1: "Connection refused"**
```bash
# Ensure database is running
docker-compose ps postgres-terminology

# Start if not running
docker-compose up -d postgres-terminology

# Test connection
psql -h localhost -p 5433 -U terminology -d terminology -c "SELECT 1"
```

### **Issue 2: "RF2 file not found"**
```bash
# Verify directory structure
ls -la terminology-data/SnomedCT*/Snapshot/Terminology/

# Should see:
# sct2_Concept_Snapshot_INT_*.txt
# sct2_Description_Snapshot_INT_*.txt
# sct2_Relationship_Snapshot_INT_*.txt
```

### **Issue 3: "Out of memory"**
```bash
# Increase Docker memory
# Edit docker-compose.yml:
postgres-terminology:
  ...
  deploy:
    resources:
      limits:
        memory: 8G

# Or reduce batch size in ingestion_manager.py:
chunk_size = 5000  # Default is 10000
```

### **Issue 4: "Slow ingestion"**
```bash
# Check PostgreSQL settings
psql -h localhost -p 5433 -U terminology -d terminology -c "
SHOW work_mem;
SHOW maintenance_work_mem;
"

# Increase if needed (in postgresql.conf or ALTER SYSTEM)
ALTER SYSTEM SET work_mem = '256MB';
ALTER SYSTEM SET maintenance_work_mem = '1GB';
SELECT pg_reload_conf();
```

---

## ✅ Validation Checklist

After ingestion, verify:

```bash
# 1. Check table counts
psql -h localhost -p 5433 -U terminology -d terminology << EOF
SELECT 'snomed_concepts' as table_name, COUNT(*) FROM snomed_concepts
UNION ALL
SELECT 'snomed_descriptions', COUNT(*) FROM snomed_descriptions
UNION ALL
SELECT 'loinc_codes', COUNT(*) FROM loinc_codes
UNION ALL
SELECT 'icd10_codes', COUNT(*) FROM icd10_codes
UNION ALL
SELECT 'fhir_code_systems', COUNT(*) FROM fhir_code_systems;
EOF

# Expected:
# table_name         | count
# -------------------|--------
# snomed_concepts    | 350000
# snomed_descriptions| 1200000
# loinc_codes        | 95000
# icd10_codes        | 72000
# fhir_code_systems  | 5+

# 2. Test search function
psql -h localhost -p 5433 -U terminology -d terminology -c \
  "SELECT * FROM search_all_terminologies('diabetes', NULL, 5);"

# 3. Test unified view
psql -h localhost -p 5433 -U terminology -d terminology -c \
  "SELECT COUNT(*) FROM unified_terminology_search;"

# Should show 500,000+
```

---

## 🎉 Summary

### **Files Created:**
- ✅ `src/fhir_mcp/terminology/ingestion_manager.py` (complete ingestion for all formats)
- ✅ `scripts/test_terminology_ingestion.py` (validation script)
- ✅ `INGESTION_SCRIPTS_GUIDE.md` (this guide)

### **Formats Supported:**
- ✅ SNOMED CT (RF2 - tab-separated)
- ✅ LOINC (CSV)
- ✅ ICD-10-CM (XML)
- ✅ FHIR CodeSystem (JSON)
- ✅ FHIR ValueSet (JSON)
- ✅ FHIR ConceptMap (JSON)

### **Features:**
- ✅ Automatic format detection
- ✅ Batch processing for performance
- ✅ Progress tracking
- ✅ Error handling
- ✅ NO LLM required
- ✅ Works 100% offline

### **Ready to Use!**

```bash
# One command to ingest everything:
python src/fhir_mcp/terminology/ingestion_manager.py terminology-data/

# One command to test:
python scripts/test_terminology_ingestion.py
```

**🚀 Your terminology database is ready!**
