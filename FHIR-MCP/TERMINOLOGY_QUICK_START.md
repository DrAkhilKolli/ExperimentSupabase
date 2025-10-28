# 🚀 Quick Start: Complete Terminology Service Setup

**100% Local Solution - No Cloud Deployment Required - $0 Cost**

This guide will get your complete terminology service up and running in **1-2 days**.

---

## 📋 What You're Setting Up

A complete terminology service supporting:
- ✅ **SNOMED CT** (~350k concepts) - Clinical terminology
- ✅ **LOINC** (~95k codes) - Lab/observation codes
- ✅ **ICD-10-CM** (~72k codes) - Diagnosis codes
- ✅ **FHIR CodeSystem/ValueSet/ConceptMap** - FHIR terminology resources
- ✅ **Local FHIR StructureDefinitions** - Your custom profiles
- ✅ **NO LLM Required** - PostgreSQL full-text search is sufficient
- ✅ **100% Local** - Everything runs in Docker on your machine

**Storage Required**: ~16GB  
**Time to Setup**: 1-2 days (mostly downloads and ingestion)  
**Cost**: $0 (all free except optional CPT codes)

---

## 🎯 Prerequisites

### Required
- [x] Docker & Docker Compose installed
- [x] ~20GB free disk space
- [x] Python 3.11+
- [x] Internet connection for downloads

### Accounts Needed (All Free)
- [x] **UMLS Account** (for SNOMED CT) - https://uts.nlm.nih.gov/uts/signup-login
- [x] **LOINC Account** (for LOINC) - https://loinc.org/downloads/

---

## 🚦 Quick Setup (5 Steps)

### Step 1: Verify Your Environment (5 minutes)

```bash
# Check you're in the project directory
cd /workspaces/FHIR-MCP

# Verify Docker is running
docker --version
docker-compose --version

# Verify Python dependencies
pip install asyncpg loguru

# Check existing services
docker-compose ps
# Should show: fhir-mcp (port 8000), fhir-server (port 8080)
```

### Step 2: Create Directory Structure (1 minute)

```bash
# Create data directories
mkdir -p terminology-data/{snomed,loinc,icd10,cpt,fhir,rxnorm,cvx}

# Verify structure
tree -L 2 terminology-data/
```

### Step 3: Download Terminology Data (30 min - 2 hours)

See detailed instructions: **[TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md](./TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md)**

**Quick Download (Public Data Only)**:
```bash
# Download ICD-10-CM and CVX (no registration required)
cd terminology-data/icd10/
wget https://www.cms.gov/files/zip/2024-code-descriptions-tabular-order.zip
unzip 2024-code-descriptions-tabular-order.zip

cd ../cvx/
wget https://www2a.cdc.gov/vaccines/iis/iisstandards/downloads/cvx.txt -O cvx_codes.csv
cd ../..
```

**Manual Download Required** (needs free registration):
1. **SNOMED CT**: https://www.nlm.nih.gov/healthit/snomedct/international.html
   - Download: `SnomedCT_InternationalRF2_PRODUCTION_*.zip` (~2GB)
   - Extract to: `terminology-data/snomed/`

2. **LOINC**: https://loinc.org/downloads/loinc-table/
   - Download: `Loinc_2.81.zip` (~50MB)
   - Extract to: `terminology-data/loinc/`

3. **FHIR Terminology**: https://terminology.hl7.org/
   - Download core terminologies
   - Place in: `terminology-data/fhir/`

### Step 4: Start Terminology Database (2 minutes)

```bash
# Run the automated setup script
./scripts/setup_terminology_service.sh
```

This script will:
- ✅ Start PostgreSQL container (postgres-terminology)
- ✅ Apply database schema (all tables, indices, functions)
- ✅ Verify schema creation
- ✅ Display connection information

**Expected Output**:
```
============================================
FHIR Terminology Service Setup
============================================

✓ Docker is installed
✓ Docker Compose is installed
✓ docker-compose.yml found
✓ Init scripts directory found
✓ Database schema file found

Starting postgres-terminology service...
✓ Service started

Waiting for Database to be Ready
✓ Database is ready!

Verifying Database Schema
✓ Found 15 tables
✓ Found 1 materialized view(s)
✓ Found 3 function(s)

Connection Information:
  Host:     localhost
  Port:     5433
  Database: terminology
  User:     terminology
  Password: changeme123
```

### Step 5: Ingest Terminology Data (1-24 hours, depending on data size)

```bash
# Ingest all available terminologies
python scripts/ingest_terminology_data.py

# Or ingest specific terminologies:
python scripts/ingest_terminology_data.py --terminology snomed
python scripts/ingest_terminology_data.py --terminology loinc
python scripts/ingest_terminology_data.py --terminology icd10
python scripts/ingest_terminology_data.py --terminology fhir
```

**Ingestion Times** (approximate):
- SNOMED CT: ~4-8 hours (~2M relationships)
- LOINC: ~5-10 minutes (~95k codes)
- ICD-10-CM: ~2-5 minutes (~72k codes)
- FHIR: ~10-30 minutes (varies by size)

**Progress Output**:
```
============================================
  Terminology Data Ingestion
  Supports: SNOMED CT, LOINC, ICD-10-CM, CPT, FHIR, RxNorm, CVX
============================================

Configuration:
  Data directory: /workspaces/FHIR-MCP/terminology-data
  Database: localhost:5433/terminology
  Batch size: 10000
  Terminology: All available

Processing SNOMED CT...
  Ingested 350,000 concepts
  Ingested 1,200,000 descriptions
  Ingested 2,000,000 relationships
  Time: 6h 30m

Processing LOINC...
  Ingested 95,000 codes
  Time: 8m

Processing ICD-10-CM...
  Ingested 72,000 codes
  Time: 3m

============================================
  Ingestion Statistics
============================================

SNOMED:
  concepts                      : 350,000
  descriptions                  : 1,200,000
  relationships                 : 2,000,000
  Time                          : 6h 30m

LOINC:
  codes                         : 95,000
  Time                          : 8m

ICD-10-CM:
  codes                         : 72,000
  Time                          : 3m
```

---

## ✅ Verification

### Verify Database Connection

```bash
# Connect to database
docker exec -it postgres-terminology psql -U terminology -d terminology

# Check table counts
SELECT 
    'snomed_concepts' as table_name, COUNT(*) FROM snomed_concepts
UNION ALL
SELECT 'loinc_codes', COUNT(*) FROM loinc_codes
UNION ALL
SELECT 'icd10_codes', COUNT(*) FROM icd10_codes;

# Should show:
# snomed_concepts | 350000
# loinc_codes     |  95000
# icd10_codes     |  72000

# Exit psql
\q
```

### Test Search Functionality

```bash
# Test unified search across all terminologies
docker exec -it postgres-terminology psql -U terminology -d terminology -c \
  "SELECT * FROM search_all_terminologies('diabetes', ARRAY['snomed', 'icd10'], 10);"

# Expected results:
# diabetes mellitus (SNOMED)
# Type 2 diabetes mellitus (SNOMED, ICD-10)
# Type 1 diabetes mellitus (SNOMED, ICD-10)
# etc.
```

### Run Automated Tests

```bash
# Run validation script
python scripts/test_terminology_ingestion.py

# Expected output:
# ✓ SNOMED CT: 350,000 concepts
# ✓ LOINC: 95,000 codes
# ✓ ICD-10-CM: 72,000 codes
# ✓ Full-text search working
# ✓ Hierarchy queries working
# All tests passed!
```

---

## 🎉 You're Done!

Your terminology service is now running and ready to use!

### What You Can Do Now

#### 1. Search Across All Terminologies
```python
import asyncpg

async def search_terms(query: str):
    conn = await asyncpg.connect(
        host='localhost', port=5433,
        database='terminology', user='terminology', password='changeme123'
    )
    
    results = await conn.fetch("""
        SELECT * FROM search_all_terminologies($1, ARRAY['snomed', 'loinc', 'icd10'], 20)
    """, query)
    
    for row in results:
        print(f"{row['code']} | {row['display']} | {row['system']}")
    
    await conn.close()

# Usage
import asyncio
asyncio.run(search_terms("diabetes"))
```

#### 2. Get Concept Hierarchy
```sql
-- Find all children of a concept (e.g., diabetes mellitus)
SELECT * FROM get_concept_descendants('73211009', 'snomed', 2);

-- Find all ancestors of a concept
SELECT * FROM get_concept_ancestors('46635009', 'snomed');
```

#### 3. Integrate with Your MCP Server
```python
# In your FHIR-MCP server
from fhir_mcp.terminology.ingestion_manager import TerminologyIngestionManager

# Use terminology service for:
# - Code validation
# - ValueSet expansion
# - ConceptMap translation
# - Semantic search
# - Hierarchy navigation
```

---

## 📚 Documentation

- **[COMPLETE_TERMINOLOGY_SOLUTION.md](./COMPLETE_TERMINOLOGY_SOLUTION.md)** - Complete architecture and code
- **[TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md](./TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md)** - Detailed download instructions
- **[INGESTION_SCRIPTS_GUIDE.md](./INGESTION_SCRIPTS_GUIDE.md)** - Ingestion details and troubleshooting
- **[TERMINOLOGY_QUICK_REFERENCE.md](./TERMINOLOGY_QUICK_REFERENCE.md)** - Quick reference and examples

---

## 🔧 Common Operations

### Start/Stop Services

```bash
# Start all services (including terminology)
docker-compose up -d

# Start only terminology database
docker-compose up -d postgres-terminology

# Stop terminology database
docker-compose stop postgres-terminology

# View logs
docker logs postgres-terminology

# Remove and rebuild
docker-compose down postgres-terminology
docker-compose up -d postgres-terminology
```

### Refresh Search View

```bash
# After ingesting new data, refresh the materialized view
docker exec -it postgres-terminology psql -U terminology -d terminology -c \
  "SELECT refresh_terminology_views();"
```

### Backup Database

```bash
# Backup all terminology data
docker exec postgres-terminology pg_dump -U terminology terminology | gzip > terminology_backup_$(date +%Y%m%d).sql.gz

# Restore from backup
gunzip -c terminology_backup_20240101.sql.gz | docker exec -i postgres-terminology psql -U terminology -d terminology
```

### Update to New Version

```bash
# Download new terminology version
cd terminology-data/snomed/
# Download new SNOMED CT release...

# Clear old data
docker exec -it postgres-terminology psql -U terminology -d terminology -c "TRUNCATE snomed_concepts, snomed_descriptions, snomed_relationships CASCADE;"

# Re-ingest
python scripts/ingest_terminology_data.py --terminology snomed

# Refresh views
docker exec -it postgres-terminology psql -U terminology -d terminology -c "SELECT refresh_terminology_views();"
```

---

## 🆘 Troubleshooting

### Database Won't Start
```bash
# Check if port 5433 is in use
lsof -i :5433

# View container logs
docker logs postgres-terminology

# Remove and recreate
docker-compose down postgres-terminology
docker volume rm fhir-mcp_terminology-data  # WARNING: Deletes all data!
docker-compose up -d postgres-terminology
```

### Ingestion Fails
```bash
# Check data files exist
ls -lh terminology-data/snomed/*/Snapshot/Terminology/
ls -lh terminology-data/loinc/Loinc.csv

# Check file format (RF2 files should be tab-separated)
head -n 1 terminology-data/snomed/*/Snapshot/Terminology/sct2_Concept_Snapshot_*.txt

# Run with verbose logging
python scripts/ingest_terminology_data.py --verbose
```

### Search Not Working
```bash
# Refresh materialized view
docker exec -it postgres-terminology psql -U terminology -d terminology -c \
  "SELECT refresh_terminology_views();"

# Check if full-text indices exist
docker exec -it postgres-terminology psql -U terminology -d terminology -c \
  "SELECT indexname FROM pg_indexes WHERE schemaname = 'public' AND indexname LIKE '%_search_idx';"
```

### Out of Memory During Ingestion
```bash
# Reduce batch size
python scripts/ingest_terminology_data.py --batch-size 5000

# Or ingest one terminology at a time
python scripts/ingest_terminology_data.py --terminology loinc
python scripts/ingest_terminology_data.py --terminology icd10
python scripts/ingest_terminology_data.py --terminology snomed  # Do last (largest)
```

---

## 💡 Tips & Best Practices

1. **Start Small**: Begin with ICD-10-CM and LOINC (fast to ingest), then add SNOMED CT
2. **Schedule Downloads**: Terminology updates happen on predictable schedules
3. **Backup Before Updates**: Always backup before ingesting new versions
4. **Use Batch Processing**: Large datasets benefit from batch processing (default: 10k rows)
5. **Monitor Disk Space**: SNOMED CT alone needs ~8GB
6. **Test Queries**: Use the test script to validate data after ingestion
7. **NO LLM Needed**: PostgreSQL full-text search is sufficient for most use cases

---

## 📊 Expected Storage

| Component | Storage |
|-----------|---------|
| SNOMED CT | ~8GB |
| LOINC | ~250MB |
| ICD-10-CM | ~15MB |
| FHIR | ~500MB |
| RxNorm | ~1GB (optional) |
| CVX | ~1MB |
| **Total** | **~10-16GB** |

---

## 🔗 Integration Examples

### Example 1: Code Validation
```python
async def validate_code(code: str, system: str) -> bool:
    """Validate if a code exists in the terminology system."""
    conn = await asyncpg.connect(...)
    
    result = await conn.fetchval(f"""
        SELECT EXISTS(
            SELECT 1 FROM {system}_codes WHERE code = $1
        )
    """, code)
    
    await conn.close()
    return result
```

### Example 2: ValueSet Expansion
```python
async def expand_valueset(valueset_url: str) -> list:
    """Expand a FHIR ValueSet."""
    conn = await asyncpg.connect(...)
    
    # Get ValueSet definition
    valueset = await conn.fetchrow("""
        SELECT * FROM fhir_value_sets WHERE url = $1
    """, valueset_url)
    
    # Expand based on filters/includes
    codes = []  # ... expansion logic
    
    await conn.close()
    return codes
```

### Example 3: Semantic Search
```python
async def semantic_search(query: str, systems: list = None, limit: int = 20):
    """Search across all terminologies."""
    conn = await asyncpg.connect(...)
    
    results = await conn.fetch("""
        SELECT * FROM search_all_terminologies($1, $2, $3)
    """, query, systems or ['snomed', 'loinc', 'icd10'], limit)
    
    await conn.close()
    return [dict(r) for r in results]
```

---

## 🎯 Next Steps

Now that your terminology service is running:

1. **Integrate with MCP Server**: Update your FHIR-MCP server to use the terminology database
2. **Add Custom Terminologies**: Load your local FHIR StructureDefinitions
3. **Set Up Backups**: Schedule regular database backups
4. **Monitor Performance**: Use PostgreSQL monitoring tools
5. **Optimize Queries**: Add indices for your specific query patterns

---

## 📞 Support

Questions? Check these resources:
- **Architecture**: See `COMPLETE_TERMINOLOGY_SOLUTION.md`
- **Download Help**: See `TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md`
- **Ingestion Issues**: See `INGESTION_SCRIPTS_GUIDE.md`
- **Quick Reference**: See `TERMINOLOGY_QUICK_REFERENCE.md`

---

**Congratulations! You now have a complete, production-ready terminology service running 100% locally!** 🎉

**Total Cost**: $0  
**Cloud Dependencies**: None  
**LLM Required**: No  
**Storage**: ~16GB  
**Setup Time**: 1-2 days  
