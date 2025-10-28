# Terminology Data Download Guide

This guide provides detailed instructions for downloading all required terminology datasets.

## 📋 Table of Contents

- [Quick Overview](#quick-overview)
- [Directory Structure](#directory-structure)
- [SNOMED CT](#1-snomed-ct-350k-concepts)
- [LOINC](#2-loinc-95k-codes)
- [ICD-10-CM](#3-icd-10-cm-72k-codes)
- [CPT Codes](#4-cpt-codes-11k-codes)
- [FHIR Terminology](#5-fhir-terminology)
- [RxNorm](#6-rxnorm-optional)
- [CVX](#7-cvx-vaccine-codes-optional)
- [Verification](#verification)

---

## Quick Overview

| Terminology | Size | Source | License Required | Format |
|------------|------|--------|------------------|--------|
| SNOMED CT | ~8GB | UMLS/NLM | ✅ Yes (Free) | RF2 (TSV) |
| LOINC | ~250MB | loinc.org | ✅ Yes (Free) | CSV |
| ICD-10-CM | ~15MB | CMS | ❌ No | XML |
| CPT | ~2MB | AMA | ✅ Yes (Paid) | Various |
| FHIR | Varies | hl7.org | ❌ No | JSON |
| RxNorm | ~1GB | NLM | ❌ No | RRF |
| CVX | ~100KB | CDC | ❌ No | CSV |

**Total Storage Required**: ~16GB (without RxNorm: ~15GB)

---

## Directory Structure

Create the following directory structure:

```bash
cd /workspaces/FHIR-MCP
mkdir -p terminology-data/{snomed,loinc,icd10,cpt,fhir,rxnorm,cvx}
```

Expected structure:
```
terminology-data/
├── snomed/
│   └── SnomedCT_InternationalRF2_PRODUCTION_20230901T120000Z/
│       └── Snapshot/
│           └── Terminology/
│               ├── sct2_Concept_Snapshot_INT_20230901.txt
│               ├── sct2_Description_Snapshot-en_INT_20230901.txt
│               └── sct2_Relationship_Snapshot_INT_20230901.txt
├── loinc/
│   └── Loinc_2.81/
│       ├── Loinc.csv
│       └── LoincTable/
├── icd10/
│   └── icd10cm_tabular_2024.xml
├── cpt/
│   └── cpt_codes_2024.csv
├── fhir/
│   ├── codesystems/
│   ├── valuesets/
│   └── conceptmaps/
├── rxnorm/
│   └── RxNorm_full_prescribe_20230904/
└── cvx/
    └── cvx_codes.csv
```

---

## 1. SNOMED CT (~350k concepts)

### Overview
- **Size**: ~8GB (compressed: ~2GB)
- **Format**: RF2 (Release Format 2) - Tab-separated values
- **Update Frequency**: Every 6 months (January, July)
- **License**: Free for use in healthcare, requires UMLS account

### Download Steps

#### Step 1: Create UMLS Account (One-time)
1. Visit: https://uts.nlm.nih.gov/uts/signup-login
2. Click "Request UTS Account"
3. Fill out form:
   - Indicate use for healthcare software development
   - Accept UMLS Metathesaurus License Agreement
4. Wait for approval (usually instant, sometimes 1-2 days)

#### Step 2: Download SNOMED CT
1. Visit: https://www.nlm.nih.gov/healthit/snomedct/international.html
2. Click "Download" → "SNOMED CT International Edition"
3. Login with UMLS credentials
4. Download: `SnomedCT_InternationalRF2_PRODUCTION_YYYYMMDDTHHMMSSZ.zip`
   - Choose **Snapshot** distribution (not Full or Delta)
   - International Edition (English)

#### Step 3: Extract Files
```bash
cd /workspaces/FHIR-MCP/terminology-data/snomed/

# Extract the downloaded file
unzip SnomedCT_InternationalRF2_PRODUCTION_*.zip

# Verify RF2 files are present
ls -lh */Snapshot/Terminology/
# Should see:
# - sct2_Concept_Snapshot_INT_*.txt
# - sct2_Description_Snapshot-en_INT_*.txt
# - sct2_Relationship_Snapshot_INT_*.txt
```

#### Required Files
- `sct2_Concept_Snapshot_INT_*.txt` - Core concepts (~350k rows)
- `sct2_Description_Snapshot-en_INT_*.txt` - Descriptions/terms (~1.2M rows)
- `sct2_Relationship_Snapshot_INT_*.txt` - Relationships (~2M rows)

---

## 2. LOINC (~95k codes)

### Overview
- **Size**: ~250MB (compressed: ~50MB)
- **Format**: CSV
- **Update Frequency**: Every 6 months (February, August)
- **License**: Free, requires account and license acceptance

### Download Steps

#### Step 1: Create LOINC Account (One-time)
1. Visit: https://loinc.org/downloads/
2. Click "Create Account"
3. Fill out registration form
4. Verify email address

#### Step 2: Accept LOINC License
1. Login to loinc.org
2. Navigate to Downloads
3. Read and accept LOINC Terms of Use

#### Step 3: Download LOINC
1. Visit: https://loinc.org/downloads/loinc-table/
2. Download: "LOINC Table File (CSV)"
   - Choose latest version (e.g., LOINC 2.81)
   - Download: `Loinc_2.81.zip`

#### Step 4: Extract Files
```bash
cd /workspaces/FHIR-MCP/terminology-data/loinc/

# Extract the downloaded file
unzip Loinc_2.81.zip

# Verify CSV file is present
ls -lh Loinc.csv
# File size should be ~200MB
```

#### Required Files
- `Loinc.csv` - Main LOINC table (~95k rows)

---

## 3. ICD-10-CM (~72k codes)

### Overview
- **Size**: ~15MB
- **Format**: XML
- **Update Frequency**: Annually (October 1)
- **License**: Public domain, no registration required

### Download Steps

#### Step 1: Download ICD-10-CM
1. Visit: https://www.cms.gov/medicare/coding-billing/icd-10-codes
2. Navigate to "ICD-10-CM" tab
3. Click "Code Descriptions in Tabular Order"
4. Download: `icd10cm_tabular_2024.xml`

Alternative download link:
```bash
cd /workspaces/FHIR-MCP/terminology-data/icd10/

# Download directly
wget https://www.cms.gov/files/zip/2024-code-descriptions-tabular-order.zip

# Extract
unzip 2024-code-descriptions-tabular-order.zip

# Verify XML file
ls -lh icd10cm_tabular_2024.xml
```

#### Required Files
- `icd10cm_tabular_2024.xml` - ICD-10-CM codes in tabular format (~72k codes)

---

## 4. CPT Codes (~11k codes)

### Overview
- **Size**: ~2MB
- **Format**: Various (CSV, text)
- **Update Frequency**: Annually (January 1)
- **License**: **PROPRIETARY** - Requires AMA license (~$200-500/year)

### Important Notice
⚠️ **CPT codes are proprietary and owned by the American Medical Association (AMA).**

You cannot legally download or use CPT codes without a license from the AMA.

### Options

#### Option 1: Purchase License from AMA
1. Visit: https://www.ama-assn.org/practice-management/cpt/cpt-data-files
2. Choose appropriate license:
   - Single User License: ~$200/year
   - Enterprise License: ~$500+/year
3. After purchase, download CPT data files

#### Option 2: Use Alternative Code Sets
For development/testing without CPT license:
- Use **HCPCS Level II** codes (free from CMS)
- Use **LOINC** for lab procedures (free)
- Use **SNOMED CT** for procedures (free with UMLS)

#### Option 3: Skip CPT Codes
CPT codes are optional. The system works without them.

---

## 5. FHIR Terminology

### Overview
- **Size**: Varies (~500MB for all packages)
- **Format**: JSON (FHIR R4B resources)
- **Update Frequency**: Varies by package
- **License**: HL7 FHIR license (free for healthcare use)

### Download Steps

#### Official FHIR Terminology Packages

```bash
cd /workspaces/FHIR-MCP/terminology-data/fhir/
mkdir -p codesystems valuesets conceptmaps

# Download common FHIR terminologies
# 1. FHIR Core CodeSystems
wget https://terminology.hl7.org/CodeSystem-v3-ActCode.json -O codesystems/v3-ActCode.json
wget https://terminology.hl7.org/CodeSystem-observation-category.json -O codesystems/observation-category.json
wget https://terminology.hl7.org/CodeSystem-condition-clinical.json -O codesystems/condition-clinical.json

# 2. FHIR Core ValueSets
wget https://terminology.hl7.org/ValueSet-administrative-gender.json -O valuesets/administrative-gender.json
wget https://terminology.hl7.org/ValueSet-marital-status.json -O valuesets/marital-status.json
wget https://terminology.hl7.org/ValueSet-observation-category.json -O valuesets/observation-category.json

# 3. FHIR ConceptMaps (example)
wget https://terminology.hl7.org/ConceptMap-example.json -O conceptmaps/example.json
```

#### Download All FHIR Terminology Packages

```bash
# Download the complete FHIR terminology package
cd /workspaces/FHIR-MCP/terminology-data/fhir/

# Option 1: Download from hl7.org
wget https://terminology.hl7.org/package.tgz
tar -xzf package.tgz

# Option 2: Use FHIR Package Manager (fhir-npm)
npm install -g fhir-npm
fhir-npm install hl7.terminology.r4 --path ./
```

#### Local FHIR StructureDefinitions

For your local FHIR StructureDefinitions:

```bash
cd /workspaces/FHIR-MCP/terminology-data/fhir/
mkdir -p structuredefinitions

# Copy your local StructureDefinitions here
# Example:
# cp /path/to/your/StructureDefinition-*.json structuredefinitions/
```

---

## 6. RxNorm (Optional)

### Overview
- **Size**: ~1GB
- **Format**: RRF (Rich Release Format)
- **Update Frequency**: Monthly
- **License**: Free, no registration required

### Download Steps

```bash
cd /workspaces/FHIR-MCP/terminology-data/rxnorm/

# Download RxNorm Full Prescribe Set
wget https://download.nlm.nih.gov/umls/kss/rxnorm/RxNorm_full_prescribe_MMDDYYYY.zip

# Extract
unzip RxNorm_full_prescribe_*.zip

# Verify RRF files
ls -lh rrf/
```

**Note**: RxNorm ingestion requires additional parser (not included in current release).

---

## 7. CVX Vaccine Codes (Optional)

### Overview
- **Size**: ~100KB
- **Format**: CSV
- **Update Frequency**: As needed
- **License**: Public domain (CDC)

### Download Steps

```bash
cd /workspaces/FHIR-MCP/terminology-data/cvx/

# Download CVX codes from CDC
wget https://www2a.cdc.gov/vaccines/iis/iisstandards/downloads/cvx.txt -O cvx_codes.csv

# Or download from PHIN VADS
wget https://phinvads.cdc.gov/vocabService/v2/download/cvx/csv -O cvx_codes.csv
```

---

## Verification

After downloading all files, verify your directory structure:

```bash
cd /workspaces/FHIR-MCP
tree -L 3 terminology-data/
```

Expected output:
```
terminology-data/
├── snomed/
│   └── SnomedCT_InternationalRF2_PRODUCTION_20230901T120000Z/
│       └── Snapshot/
├── loinc/
│   ├── Loinc.csv
│   └── LoincTable/
├── icd10/
│   └── icd10cm_tabular_2024.xml
├── cpt/
│   └── (empty or with licensed files)
├── fhir/
│   ├── codesystems/
│   ├── valuesets/
│   └── conceptmaps/
├── rxnorm/
│   └── (optional)
└── cvx/
    └── cvx_codes.csv
```

Check file sizes:
```bash
du -sh terminology-data/*
# Expected:
# ~8GB   terminology-data/snomed
# ~250MB terminology-data/loinc
# ~15MB  terminology-data/icd10
# ~500MB terminology-data/fhir
```

---

## Quick Download Script

Create a helper script to automate downloads (where possible):

```bash
#!/bin/bash
# download_public_terminologies.sh
# Downloads all publicly available terminologies (no license required)

set -e
cd /workspaces/FHIR-MCP/terminology-data

echo "Downloading public terminologies..."

# ICD-10-CM (public domain)
echo "Downloading ICD-10-CM..."
mkdir -p icd10
cd icd10
wget -O icd10cm_2024.zip "https://www.cms.gov/files/zip/2024-code-descriptions-tabular-order.zip"
unzip icd10cm_2024.zip
rm icd10cm_2024.zip
cd ..

# CVX Vaccine Codes (public domain)
echo "Downloading CVX codes..."
mkdir -p cvx
cd cvx
wget -O cvx_codes.csv "https://www2a.cdc.gov/vaccines/iis/iisstandards/downloads/cvx.txt"
cd ..

# FHIR Core Terminology (subset)
echo "Downloading FHIR terminologies..."
mkdir -p fhir/{codesystems,valuesets,conceptmaps}
cd fhir/codesystems
wget "https://terminology.hl7.org/CodeSystem-v3-ActCode.json" -O v3-ActCode.json
wget "https://terminology.hl7.org/CodeSystem-observation-category.json" -O observation-category.json
cd ../../

echo "Done! Public terminologies downloaded."
echo ""
echo "IMPORTANT: You still need to download (requires free registration):"
echo "  1. SNOMED CT - https://www.nlm.nih.gov/healthit/snomedct/"
echo "  2. LOINC - https://loinc.org/downloads/"
echo ""
echo "See TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md for detailed instructions."
```

Make it executable:
```bash
chmod +x download_public_terminologies.sh
./download_public_terminologies.sh
```

---

## Next Steps

After downloading all data:

1. **Verify Downloads**:
   ```bash
   python scripts/verify_data_downloads.py
   ```

2. **Start Database**:
   ```bash
   ./scripts/setup_terminology_service.sh
   ```

3. **Ingest Data**:
   ```bash
   python scripts/ingest_terminology_data.py
   ```

4. **Verify Ingestion**:
   ```bash
   python scripts/test_terminology_ingestion.py
   ```

---

## Troubleshooting

### SNOMED CT Download Issues
- Ensure UMLS account is approved
- Try alternative download: https://download.nlm.nih.gov/umls/kss/SNOMEDCT/
- Contact NLM support: https://support.nlm.nih.gov/

### LOINC Download Issues
- Ensure you've accepted the license agreement
- Try direct download: https://loinc.org/downloads/loinc-table/
- Contact LOINC support: loinc@regenstrief.org

### ICD-10-CM Download Issues
- CMS website can be slow, try during off-peak hours
- Use alternative mirror: https://www.cms.gov/medicare/coding-billing/icd-10-codes

### File Size Verification
```bash
# Check if files are correct size (approximate)
ls -lh terminology-data/snomed/*/Snapshot/Terminology/*.txt | awk '{print $5, $9}'
# sct2_Concept_Snapshot: ~50MB
# sct2_Description_Snapshot: ~250MB
# sct2_Relationship_Snapshot: ~350MB

ls -lh terminology-data/loinc/Loinc.csv
# Should be ~200MB

ls -lh terminology-data/icd10/icd10cm_tabular_*.xml
# Should be ~15MB
```

---

## Licensing Summary

| Terminology | License Type | Cost | Registration Required |
|------------|-------------|------|----------------------|
| SNOMED CT | UMLS | Free | Yes |
| LOINC | LOINC Terms of Use | Free | Yes |
| ICD-10-CM | Public Domain | Free | No |
| CPT | AMA Proprietary | $200-500/yr | Yes |
| FHIR | HL7 FHIR | Free | No |
| RxNorm | NLM | Free | No |
| CVX | Public Domain | Free | No |

---

## Support

For questions or issues:
- See `INGESTION_SCRIPTS_GUIDE.md` for ingestion help
- See `TERMINOLOGY_QUICK_REFERENCE.md` for usage examples
- Check `COMPLETE_TERMINOLOGY_SOLUTION.md` for architecture details

---

**Last Updated**: 2024
**Terminology Versions**:
- SNOMED CT: September 2023
- LOINC: 2.81
- ICD-10-CM: 2024
- FHIR: R4B
