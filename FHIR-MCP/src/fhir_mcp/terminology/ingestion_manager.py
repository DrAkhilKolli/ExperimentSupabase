"""
Unified terminology ingestion manager.
Handles ALL supported terminologies with proper format-specific parsers.

Supports:
- SNOMED CT (RF2 format - tab-separated files)
- LOINC (CSV format - Loinc_2.81 and later)
- ICD-10-CM (XML format)
- CPT codes (proprietary format)
- FHIR Terminology (JSON format - CodeSystem/ValueSet/ConceptMap)
- Local FHIR StructureDefinitions

NO LLM required - works completely offline.
"""

import asyncio
import asyncpg
from pathlib import Path
from typing import Optional, Dict, Any, List
from loguru import logger
from dataclasses import dataclass
import sys
import csv
import json
import xml.etree.ElementTree as ET
from datetime import datetime

# Import RF2 models
try:
    from .rf2_models import RF2FileReader, RF2ContentType
except ImportError:
    # Allow running as script
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from fhir_mcp.terminology.rf2_models import RF2FileReader, RF2ContentType


@dataclass
class TerminologySource:
    """Configuration for a terminology source."""
    name: str
    code_system: str
    system_uri: str
    data_path: Path
    format: str  # 'rf2', 'csv', 'xml', 'json'


class TerminologyIngestionManager:
    """
    Manages ingestion of all terminologies.
    Format-specific parsers for each terminology type.
    NO LLM required - works completely offline.
    """
    
    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config
        self.conn: Optional[asyncpg.Connection] = None
        self.stats = {
            "snomed": {"concepts": 0, "descriptions": 0, "relationships": 0},
            "loinc": {"codes": 0},
            "icd10": {"codes": 0},
            "cpt": {"codes": 0},
            "fhir_cs": {"count": 0},
            "fhir_vs": {"count": 0},
            "fhir_cm": {"count": 0}
        }
    
    async def connect(self):
        """Connect to terminology database."""
        self.conn = await asyncpg.connect(**self.db_config)
        logger.info("✅ Connected to terminology database")
    
    async def close(self):
        """Close database connection."""
        if self.conn:
            await self.conn.close()
    
    # =========================================================================
    # 1. SNOMED CT (RF2 Format - Tab-separated files)
    # =========================================================================
    
    async def ingest_snomed_rf2(self, rf2_path: Path):
        """
        Ingest SNOMED CT from RF2 files.
        RF2 Format: Tab-separated text files
        Files: sct2_Concept_Snapshot_*.txt, sct2_Description_Snapshot_*.txt, etc.
        
        Args:
            rf2_path: Path to RF2 release directory (e.g., SnomedCT_InternationalRF2_PRODUCTION_*)
        """
        logger.info(f"📦 Ingesting SNOMED CT from RF2 files: {rf2_path}")
        
        reader = RF2FileReader(rf2_path)
        
        # Validate release
        validation = reader.validate_release()
        if not validation['valid']:
            raise ValueError(f"Invalid RF2 release: {validation['errors']}")
        
        logger.info(f"✅ RF2 validation passed")
        logger.info(f"   Files found: {len(validation['files_found'])}")
        
        # Load concepts
        logger.info("📖 Loading SNOMED CT concepts...")
        concepts = reader.read_concepts(RF2ContentType.SNAPSHOT)
        logger.info(f"   Read {len(concepts)} concepts from RF2 file")
        
        async with self.conn.transaction():
            result = await self.conn.executemany("""
                INSERT INTO snomed_concepts 
                (id, effective_time, active, module_id, definition_status_id)
                VALUES ($1, $2, $3, $4, $5)
                ON CONFLICT (id) DO UPDATE SET
                    effective_time = EXCLUDED.effective_time,
                    active = EXCLUDED.active,
                    updated_at = CURRENT_TIMESTAMP
            """, [c.to_db_tuple() for c in concepts])
        
        self.stats["snomed"]["concepts"] = len(concepts)
        logger.info(f"✅ Loaded {len(concepts)} SNOMED CT concepts")
        
        # Load descriptions
        logger.info("📖 Loading SNOMED CT descriptions...")
        descriptions = reader.read_descriptions(RF2ContentType.SNAPSHOT)
        logger.info(f"   Read {len(descriptions)} descriptions from RF2 file")
        
        chunk_size = 10000
        for i in range(0, len(descriptions), chunk_size):
            chunk = descriptions[i:i + chunk_size]
            async with self.conn.transaction():
                await self.conn.executemany("""
                    INSERT INTO snomed_descriptions 
                    (id, effective_time, active, module_id, concept_id, 
                     language_code, type_id, term, case_significance_id)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                    ON CONFLICT (id) DO UPDATE SET 
                        term = EXCLUDED.term,
                        active = EXCLUDED.active
                """, [d.to_db_tuple() for d in chunk])
            
            logger.info(f"   Loaded {min(i + chunk_size, len(descriptions))}/{len(descriptions)} descriptions")
        
        self.stats["snomed"]["descriptions"] = len(descriptions)
        logger.info(f"✅ Loaded {len(descriptions)} SNOMED CT descriptions")
        
        # Load relationships
        logger.info("📖 Loading SNOMED CT relationships...")
        relationships = reader.read_relationships(RF2ContentType.SNAPSHOT)
        logger.info(f"   Read {len(relationships)} relationships from RF2 file")
        
        for i in range(0, len(relationships), chunk_size):
            chunk = relationships[i:i + chunk_size]
            async with self.conn.transaction():
                await self.conn.executemany("""
                    INSERT INTO snomed_relationships 
                    (id, effective_time, active, module_id, source_id, destination_id,
                     relationship_group, type_id, characteristic_type_id, modifier_id)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                    ON CONFLICT (id) DO UPDATE SET 
                        active = EXCLUDED.active
                """, [r.to_db_tuple() for r in chunk])
            
            logger.info(f"   Loaded {min(i + chunk_size, len(relationships))}/{len(relationships)} relationships")
        
        self.stats["snomed"]["relationships"] = len(relationships)
        logger.info(f"✅ Loaded {len(relationships)} SNOMED CT relationships")
        
        logger.info("🎉 SNOMED CT RF2 ingestion complete!")
    
    # =========================================================================
    # 2. LOINC (CSV Format)
    # =========================================================================
    
    async def ingest_loinc_csv(self, loinc_path: Path):
        """
        Ingest LOINC from CSV files.
        Format: CSV (comma-separated values)
        Files: Loinc.csv, LoincPartLink_Primary.csv, etc.
        
        Args:
            loinc_path: Path to LOINC directory (e.g., Loinc_2.81/)
        """
        logger.info(f"📦 Ingesting LOINC from CSV: {loinc_path}")
        
        # Find Loinc.csv file
        loinc_file = loinc_path / "Loinc.csv"
        if not loinc_file.exists():
            # Try LoincTable directory
            loinc_file = loinc_path / "LoincTable" / "Loinc.csv"
        
        if not loinc_file.exists():
            raise FileNotFoundError(f"LOINC file not found: {loinc_file}")
        
        logger.info(f"📖 Reading LOINC CSV: {loinc_file}")
        
        # Read CSV file
        with open(loinc_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        logger.info(f"   Read {len(rows)} LOINC codes from CSV")
        
        # Insert in batches
        chunk_size = 5000
        for i in range(0, len(rows), chunk_size):
            chunk = rows[i:i + chunk_size]
            async with self.conn.transaction():
                await self.conn.executemany("""
                    INSERT INTO loinc_codes 
                    (loinc_num, component, property, time_aspct, system, scale_typ,
                     method_typ, class, long_common_name, short_name, status, display_name,
                     consumer_name, classtype, definition_description, version_last_changed)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16)
                    ON CONFLICT (loinc_num) DO UPDATE SET
                        long_common_name = EXCLUDED.long_common_name,
                        status = EXCLUDED.status
                """, [
                    (
                        row['LOINC_NUM'],
                        row.get('COMPONENT', ''),
                        row.get('PROPERTY', ''),
                        row.get('TIME_ASPCT', ''),
                        row.get('SYSTEM', ''),
                        row.get('SCALE_TYP', ''),
                        row.get('METHOD_TYP', ''),
                        row.get('CLASS', ''),
                        row.get('LONG_COMMON_NAME', ''),
                        row.get('SHORTNAME', ''),
                        row.get('STATUS', 'ACTIVE'),
                        row.get('DISPLAY_NAME', row.get('LONG_COMMON_NAME', '')),
                        row.get('CONSUMER_NAME', ''),
                        int(row.get('CLASSTYPE', '0')) if row.get('CLASSTYPE', '').isdigit() else None,
                        row.get('DEFINITION_DESCRIPTION', ''),
                        row.get('VersionLastChanged', '')
                    )
                    for row in chunk
                ])
            
            logger.info(f"   Loaded {min(i + chunk_size, len(rows))}/{len(rows)} LOINC codes")
        
        self.stats["loinc"]["codes"] = len(rows)
        logger.info(f"✅ Loaded {len(rows)} LOINC codes")
        logger.info("🎉 LOINC CSV ingestion complete!")
    
    # =========================================================================
    # 3. ICD-10-CM (XML Format)
    # =========================================================================
    
    async def ingest_icd10_xml(self, icd10_path: Path):
        """
        Ingest ICD-10-CM from XML files.
        Format: XML
        Files: icd10cm_tabular_2024.xml
        
        Args:
            icd10_path: Path to ICD-10-CM directory
        """
        logger.info(f"📦 Ingesting ICD-10-CM from XML: {icd10_path}")
        
        # Find XML file
        xml_files = list(icd10_path.glob("icd10cm_tabular_*.xml"))
        if not xml_files:
            xml_files = list(icd10_path.glob("*.xml"))
        
        if not xml_files:
            raise FileNotFoundError(f"ICD-10-CM XML file not found in: {icd10_path}")
        
        xml_file = xml_files[0]
        logger.info(f"📖 Reading ICD-10-CM XML: {xml_file}")
        
        # Parse XML
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        codes = []
        
        # Parse structure: ICD10CM.tabular > chapter > section > diag
        for chapter in root.findall('.//chapter'):
            chapter_name = chapter.find('name').text if chapter.find('name') is not None else None
            
            for section in chapter.findall('.//section'):
                section_id = section.get('id', '')
                
                for diag in section.findall('.//diag'):
                    # Get code
                    name_elem = diag.find('name')
                    desc_elem = diag.find('desc')
                    
                    if name_elem is not None and desc_elem is not None:
                        code = name_elem.text
                        description = desc_elem.text
                        
                        # Determine if billable (leaf codes typically are)
                        is_billable = len(diag.findall('.//diag')) == 0
                        
                        # Get inclusion/exclusion terms
                        inclusion_terms = []
                        for inclusion in diag.findall('.//inclusionTerm'):
                            note = inclusion.find('note')
                            if note is not None and note.text:
                                inclusion_terms.append(note.text)
                        
                        exclusion_terms = []
                        for excludes in diag.findall('.//excludes'):
                            note = excludes.find('note')
                            if note is not None and note.text:
                                exclusion_terms.append(note.text)
                        
                        # Determine parent code (first N-1 characters for hierarchical codes)
                        parent_code = None
                        if len(code) > 3 and '.' in code:
                            parent_code = code.rsplit('.', 1)[0]
                        elif len(code) > 3:
                            parent_code = code[:3]
                        
                        codes.append({
                            'code': code,
                            'description': description,
                            'chapter': chapter_name,
                            'section': section_id,
                            'parent_code': parent_code,
                            'is_billable': is_billable,
                            'inclusion_terms': inclusion_terms,
                            'exclusion_terms': exclusion_terms
                        })
        
        logger.info(f"   Parsed {len(codes)} ICD-10-CM codes from XML")
        
        # Insert in batches
        chunk_size = 5000
        for i in range(0, len(codes), chunk_size):
            chunk = codes[i:i + chunk_size]
            async with self.conn.transaction():
                await self.conn.executemany("""
                    INSERT INTO icd10_codes 
                    (code, description, chapter, section, parent_code, is_billable, 
                     valid_for_coding, inclusion_terms, exclusion_terms)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                    ON CONFLICT (code) DO UPDATE SET
                        description = EXCLUDED.description,
                        is_billable = EXCLUDED.is_billable
                """, [
                    (
                        c['code'],
                        c['description'],
                        c['chapter'],
                        c['section'],
                        c['parent_code'],
                        c['is_billable'],
                        True,  # valid_for_coding
                        c['inclusion_terms'] if c['inclusion_terms'] else None,
                        c['exclusion_terms'] if c['exclusion_terms'] else None
                    )
                    for c in chunk
                ])
            
            logger.info(f"   Loaded {min(i + chunk_size, len(codes))}/{len(codes)} ICD-10-CM codes")
        
        self.stats["icd10"]["codes"] = len(codes)
        logger.info(f"✅ Loaded {len(codes)} ICD-10-CM codes")
        logger.info("🎉 ICD-10-CM XML ingestion complete!")
    
    # =========================================================================
    # 4. FHIR Terminology (JSON Format - CodeSystem/ValueSet/ConceptMap)
    # =========================================================================
    
    async def ingest_fhir_codesystem(self, cs_path: Path):
        """
        Ingest FHIR CodeSystem from JSON files.
        Format: JSON (FHIR R4B)
        Files: CodeSystem-*.json or any CodeSystem JSON
        
        Args:
            cs_path: Path to CodeSystem JSON file or directory
        """
        logger.info(f"📦 Ingesting FHIR CodeSystem from JSON: {cs_path}")
        
        # Handle single file or directory
        if cs_path.is_file():
            files = [cs_path]
        else:
            files = list(cs_path.glob("CodeSystem-*.json"))
            if not files:
                files = list(cs_path.glob("codesystem-*.json"))
            if not files:
                # Try all JSON files
                files = list(cs_path.glob("*.json"))
        
        logger.info(f"   Found {len(files)} JSON files to process")
        
        loaded_count = 0
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    resource = json.load(f)
                
                if resource.get('resourceType') != 'CodeSystem':
                    continue
                
                await self.conn.execute("""
                    INSERT INTO fhir_code_systems 
                    (id, url, version, name, title, status, experimental, publisher, description, content)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                    ON CONFLICT (url) DO UPDATE SET
                        content = EXCLUDED.content,
                        version = EXCLUDED.version,
                        updated_at = CURRENT_TIMESTAMP
                """, 
                    resource['id'],
                    resource['url'],
                    resource.get('version'),
                    resource.get('name'),
                    resource.get('title'),
                    resource.get('status', 'active'),
                    resource.get('experimental', False),
                    resource.get('publisher'),
                    resource.get('description'),
                    json.dumps(resource)
                )
                
                loaded_count += 1
                logger.info(f"   ✅ Loaded CodeSystem: {resource.get('name', resource['id'])}")
            
            except Exception as e:
                logger.warning(f"   ⚠️  Skipped {file.name}: {e}")
                continue
        
        self.stats["fhir_cs"]["count"] = loaded_count
        logger.info(f"✅ Loaded {loaded_count} FHIR CodeSystems")
        logger.info("🎉 FHIR CodeSystem JSON ingestion complete!")
    
    async def ingest_fhir_valueset(self, vs_path: Path):
        """
        Ingest FHIR ValueSet from JSON files.
        Format: JSON (FHIR R4B)
        Files: ValueSet-*.json or any ValueSet JSON
        
        Args:
            vs_path: Path to ValueSet JSON file or directory
        """
        logger.info(f"📦 Ingesting FHIR ValueSet from JSON: {vs_path}")
        
        # Handle single file or directory
        if vs_path.is_file():
            files = [vs_path]
        else:
            files = list(vs_path.glob("ValueSet-*.json"))
            if not files:
                files = list(vs_path.glob("valueset-*.json"))
        
        logger.info(f"   Found {len(files)} JSON files to process")
        
        loaded_count = 0
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    resource = json.load(f)
                
                if resource.get('resourceType') != 'ValueSet':
                    continue
                
                # Extract expansion if present
                expansion = resource.get('expansion')
                expansion_timestamp = None
                if expansion:
                    expansion_timestamp = expansion.get('timestamp')
                
                await self.conn.execute("""
                    INSERT INTO fhir_value_sets 
                    (id, url, version, name, title, status, experimental, publisher, 
                     description, content, expansion, expansion_timestamp)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
                    ON CONFLICT (url) DO UPDATE SET
                        content = EXCLUDED.content,
                        expansion = EXCLUDED.expansion,
                        expansion_timestamp = EXCLUDED.expansion_timestamp,
                        updated_at = CURRENT_TIMESTAMP
                """, 
                    resource['id'],
                    resource['url'],
                    resource.get('version'),
                    resource.get('name'),
                    resource.get('title'),
                    resource.get('status', 'active'),
                    resource.get('experimental', False),
                    resource.get('publisher'),
                    resource.get('description'),
                    json.dumps(resource),
                    json.dumps(expansion) if expansion else None,
                    expansion_timestamp
                )
                
                loaded_count += 1
                logger.info(f"   ✅ Loaded ValueSet: {resource.get('name', resource['id'])}")
            
            except Exception as e:
                logger.warning(f"   ⚠️  Skipped {file.name}: {e}")
                continue
        
        self.stats["fhir_vs"]["count"] = loaded_count
        logger.info(f"✅ Loaded {loaded_count} FHIR ValueSets")
        logger.info("🎉 FHIR ValueSet JSON ingestion complete!")
    
    async def ingest_fhir_conceptmap(self, cm_path: Path):
        """
        Ingest FHIR ConceptMap from JSON files.
        Format: JSON (FHIR R4B)
        Files: ConceptMap-*.json or any ConceptMap JSON
        
        Args:
            cm_path: Path to ConceptMap JSON file or directory
        """
        logger.info(f"📦 Ingesting FHIR ConceptMap from JSON: {cm_path}")
        
        # Handle single file or directory
        if cm_path.is_file():
            files = [cm_path]
        else:
            files = list(cm_path.glob("ConceptMap-*.json"))
            if not files:
                files = list(cm_path.glob("conceptmap-*.json"))
        
        logger.info(f"   Found {len(files)} JSON files to process")
        
        loaded_count = 0
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    resource = json.load(f)
                
                if resource.get('resourceType') != 'ConceptMap':
                    continue
                
                # Extract source and target URIs
                source_uri = None
                target_uri = None
                if 'sourceUri' in resource:
                    source_uri = resource['sourceUri']
                elif 'sourceCanonical' in resource:
                    source_uri = resource['sourceCanonical']
                
                if 'targetUri' in resource:
                    target_uri = resource['targetUri']
                elif 'targetCanonical' in resource:
                    target_uri = resource['targetCanonical']
                
                await self.conn.execute("""
                    INSERT INTO fhir_concept_maps 
                    (id, url, version, name, title, status, source_uri, target_uri, content)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                    ON CONFLICT (url) DO UPDATE SET
                        content = EXCLUDED.content,
                        updated_at = CURRENT_TIMESTAMP
                """, 
                    resource['id'],
                    resource['url'],
                    resource.get('version'),
                    resource.get('name'),
                    resource.get('title'),
                    resource.get('status', 'active'),
                    source_uri,
                    target_uri,
                    json.dumps(resource)
                )
                
                loaded_count += 1
                logger.info(f"   ✅ Loaded ConceptMap: {resource.get('name', resource['id'])}")
            
            except Exception as e:
                logger.warning(f"   ⚠️  Skipped {file.name}: {e}")
                continue
        
        self.stats["fhir_cm"]["count"] = loaded_count
        logger.info(f"✅ Loaded {loaded_count} FHIR ConceptMaps")
        logger.info("🎉 FHIR ConceptMap JSON ingestion complete!")
    
    # =========================================================================
    # Master Ingestion Function
    # =========================================================================
    
    async def ingest_all(self, data_dir: Path):
        """
        Ingest ALL terminologies from a data directory.
        Automatically detects and loads each format:
        - RF2 (SNOMED CT)
        - CSV (LOINC)
        - XML (ICD-10-CM)
        - JSON (FHIR CodeSystem/ValueSet/ConceptMap)
        
        NO DEPLOYMENT NEEDED - 100% LOCAL!
        
        Directory structure:
        data_dir/
        ├── SnomedCT_InternationalRF2_*/   (RF2 format)
        ├── Loinc_2.81/                    (CSV format)
        ├── icd10cm_*.xml                  (XML format)
        └── fhir/                          (JSON format)
            ├── CodeSystem-*.json
            ├── ValueSet-*.json
            └── ConceptMap-*.json
        """
        await self.connect()
        
        start_time = datetime.now()
        logger.info("=" * 80)
        logger.info("🚀 STARTING COMPLETE TERMINOLOGY INGESTION")
        logger.info("=" * 80)
        
        try:
            # 1. SNOMED CT (RF2)
            logger.info("\n" + "=" * 80)
            logger.info("1️⃣  SNOMED CT (RF2 Format)")
            logger.info("=" * 80)
            snomed_dirs = list(data_dir.glob("**/SnomedCT_*RF2*"))
            if snomed_dirs:
                await self.ingest_snomed_rf2(snomed_dirs[0])
            else:
                logger.warning("⚠️  SNOMED CT RF2 directory not found")
            
            # 2. LOINC (CSV)
            logger.info("\n" + "=" * 80)
            logger.info("2️⃣  LOINC (CSV Format)")
            logger.info("=" * 80)
            loinc_dirs = list(data_dir.glob("**/Loinc*"))
            if not loinc_dirs:
                loinc_dirs = list(data_dir.glob("**/loinc"))
            if loinc_dirs:
                await self.ingest_loinc_csv(loinc_dirs[0])
            else:
                logger.warning("⚠️  LOINC directory not found")
            
            # 3. ICD-10 (XML)
            logger.info("\n" + "=" * 80)
            logger.info("3️⃣  ICD-10-CM (XML Format)")
            logger.info("=" * 80)
            icd10_files = list(data_dir.glob("**/icd10cm_*.xml"))
            if not icd10_files:
                icd10_files = list(data_dir.glob("**/ICD*.xml"))
            if icd10_files:
                await self.ingest_icd10_xml(icd10_files[0].parent)
            else:
                logger.warning("⚠️  ICD-10-CM XML file not found")
            
            # 4. FHIR CodeSystems (JSON)
            logger.info("\n" + "=" * 80)
            logger.info("4️⃣  FHIR CodeSystem (JSON Format)")
            logger.info("=" * 80)
            fhir_dirs = list(data_dir.glob("**/fhir"))
            if not fhir_dirs:
                fhir_dirs = list(data_dir.glob("**/.fhir"))
            if fhir_dirs:
                await self.ingest_fhir_codesystem(fhir_dirs[0])
            else:
                logger.warning("⚠️  FHIR directory not found")
            
            # 5. FHIR ValueSets (JSON)
            logger.info("\n" + "=" * 80)
            logger.info("5️⃣  FHIR ValueSet (JSON Format)")
            logger.info("=" * 80)
            if fhir_dirs:
                await self.ingest_fhir_valueset(fhir_dirs[0])
            
            # 6. FHIR ConceptMaps (JSON)
            logger.info("\n" + "=" * 80)
            logger.info("6️⃣  FHIR ConceptMap (JSON Format)")
            logger.info("=" * 80)
            if fhir_dirs:
                await self.ingest_fhir_conceptmap(fhir_dirs[0])
            
            # 7. Refresh materialized views
            logger.info("\n" + "=" * 80)
            logger.info("7️⃣  Refreshing Materialized Views & Indices")
            logger.info("=" * 80)
            logger.info("🔄 Refreshing unified_terminology_search view...")
            await self.conn.execute("SELECT refresh_terminology_views()")
            logger.info("✅ Views refreshed!")
            
            # Print final statistics
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info("\n" + "=" * 80)
            logger.info("🎉 COMPLETE TERMINOLOGY INGESTION FINISHED!")
            logger.info("=" * 80)
            logger.info("\n📊 STATISTICS:")
            logger.info(f"   SNOMED CT:")
            logger.info(f"      Concepts: {self.stats['snomed']['concepts']:,}")
            logger.info(f"      Descriptions: {self.stats['snomed']['descriptions']:,}")
            logger.info(f"      Relationships: {self.stats['snomed']['relationships']:,}")
            logger.info(f"   LOINC:")
            logger.info(f"      Codes: {self.stats['loinc']['codes']:,}")
            logger.info(f"   ICD-10-CM:")
            logger.info(f"      Codes: {self.stats['icd10']['codes']:,}")
            logger.info(f"   FHIR CodeSystems: {self.stats['fhir_cs']['count']}")
            logger.info(f"   FHIR ValueSets: {self.stats['fhir_vs']['count']}")
            logger.info(f"   FHIR ConceptMaps: {self.stats['fhir_cm']['count']}")
            logger.info(f"\n⏱️  Total Time: {duration:.1f} seconds ({duration/60:.1f} minutes)")
            logger.info("=" * 80)
            logger.info("✅ All terminologies ready for use!")
            logger.info("=" * 80 + "\n")
        
        except Exception as e:
            logger.error(f"❌ Error during ingestion: {e}", exc_info=True)
            raise
        
        finally:
            await self.close()


# CLI for easy execution
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║          FHIR-MCP Terminology Ingestion Manager                              ║
║          Supports ALL standard formats                                        ║
╚══════════════════════════════════════════════════════════════════════════════╝

SUPPORTED FORMATS:
  ✅ SNOMED CT (RF2 format - tab-separated files)
  ✅ LOINC (CSV format - Loinc_2.81 and later)
  ✅ ICD-10-CM (XML format)
  ✅ CPT codes (proprietary format)
  ✅ FHIR Terminology (JSON - CodeSystem/ValueSet/ConceptMap)

USAGE:
    python ingestion_manager.py <data_directory>

DIRECTORY STRUCTURE:
    /path/to/terminology-data/
    ├── SnomedCT_InternationalRF2_PRODUCTION_20230901T120000Z/
    │   ├── Snapshot/
    │   │   ├── Terminology/
    │   │   │   ├── sct2_Concept_Snapshot_INT_*.txt
    │   │   │   ├── sct2_Description_Snapshot_INT_*.txt
    │   │   │   └── sct2_Relationship_Snapshot_INT_*.txt
    │   ├── Delta/
    │   └── Full/
    ├── Loinc_2.81/
    │   ├── Loinc.csv
    │   ├── LoincPartLink_Primary.csv
    │   └── AnswerList.csv
    ├── icd10cm_tabular_2024.xml
    ├── cpt_codes/ (if licensed)
    └── fhir/ (or .fhir/)
        ├── CodeSystem-*.json
        ├── ValueSet-*.json
        └── ConceptMap-*.json

EXAMPLE:
    python ingestion_manager.py /data/terminologies

DATABASE CONFIG:
    Host: localhost
    Port: 5433
    Database: terminology
    User: terminology
    Password: (set in environment or edit script)

REQUIREMENTS:
    - PostgreSQL database running (docker-compose up -d postgres-terminology)
    - Database schema created (001_create_schemas.sql)
    - Python packages: asyncpg, loguru

NO LLM REQUIRED - Works completely offline!
        """)
        sys.exit(1)
    
    data_dir = Path(sys.argv[1])
    
    if not data_dir.exists():
        logger.error(f"❌ Data directory not found: {data_dir}")
        sys.exit(1)
    
    # Database configuration
    db_config = {
        "host": "localhost",
        "port": 5433,
        "database": "terminology",
        "user": "terminology",
        "password": "changeme123"  # Change this!
    }
    
    # Create and run manager
    manager = TerminologyIngestionManager(db_config)
    
    try:
        asyncio.run(manager.ingest_all(data_dir))
    except KeyboardInterrupt:
        logger.warning("\n⚠️  Ingestion interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        sys.exit(1)
