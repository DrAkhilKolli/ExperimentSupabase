#!/usr/bin/env python3
"""
Test script for terminology ingestion.
Validates that all terminologies were loaded correctly.
"""

import asyncio
import asyncpg
from pathlib import Path
import sys

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "database": "terminology",
    "user": "terminology",
    "password": "changeme123"
}


async def test_ingestion():
    """Test that all terminologies were ingested correctly."""
    
    print("=" * 80)
    print("🧪 TESTING TERMINOLOGY INGESTION")
    print("=" * 80 + "\n")
    
    conn = await asyncpg.connect(**DB_CONFIG)
    
    try:
        # Test 1: SNOMED CT
        print("1️⃣  Testing SNOMED CT...")
        snomed_concept_count = await conn.fetchval("SELECT COUNT(*) FROM snomed_concepts")
        snomed_desc_count = await conn.fetchval("SELECT COUNT(*) FROM snomed_descriptions")
        snomed_rel_count = await conn.fetchval("SELECT COUNT(*) FROM snomed_relationships")
        
        print(f"   ✅ Concepts: {snomed_concept_count:,}")
        print(f"   ✅ Descriptions: {snomed_desc_count:,}")
        print(f"   ✅ Relationships: {snomed_rel_count:,}")
        
        # Sample query
        sample = await conn.fetchrow("""
            SELECT c.id, d.term 
            FROM snomed_concepts c
            JOIN snomed_descriptions d ON d.concept_id = c.id
            WHERE d.type_id = 900000000000003001 AND d.active = true
            LIMIT 1
        """)
        if sample:
            print(f"   📝 Sample: {sample['id']} - {sample['term'][:60]}...")
        
        # Test 2: LOINC
        print("\n2️⃣  Testing LOINC...")
        loinc_count = await conn.fetchval("SELECT COUNT(*) FROM loinc_codes")
        print(f"   ✅ Codes: {loinc_count:,}")
        
        sample = await conn.fetchrow("SELECT loinc_num, long_common_name FROM loinc_codes LIMIT 1")
        if sample:
            print(f"   📝 Sample: {sample['loinc_num']} - {sample['long_common_name'][:60] if sample['long_common_name'] else 'N/A'}...")
        
        # Test 3: ICD-10-CM
        print("\n3️⃣  Testing ICD-10-CM...")
        icd10_count = await conn.fetchval("SELECT COUNT(*) FROM icd10_codes")
        print(f"   ✅ Codes: {icd10_count:,}")
        
        sample = await conn.fetchrow("SELECT code, description FROM icd10_codes LIMIT 1")
        if sample:
            print(f"   📝 Sample: {sample['code']} - {sample['description'][:60]}...")
        
        # Test 4: FHIR CodeSystems
        print("\n4️⃣  Testing FHIR CodeSystems...")
        cs_count = await conn.fetchval("SELECT COUNT(*) FROM fhir_code_systems")
        print(f"   ✅ CodeSystems: {cs_count}")
        
        if cs_count > 0:
            sample = await conn.fetchrow("SELECT id, name, url FROM fhir_code_systems LIMIT 1")
            print(f"   📝 Sample: {sample['name']} ({sample['url']})")
        
        # Test 5: FHIR ValueSets
        print("\n5️⃣  Testing FHIR ValueSets...")
        vs_count = await conn.fetchval("SELECT COUNT(*) FROM fhir_value_sets")
        print(f"   ✅ ValueSets: {vs_count}")
        
        if vs_count > 0:
            sample = await conn.fetchrow("SELECT id, name, url FROM fhir_value_sets LIMIT 1")
            print(f"   📝 Sample: {sample['name']} ({sample['url']})")
        
        # Test 6: FHIR ConceptMaps
        print("\n6️⃣  Testing FHIR ConceptMaps...")
        cm_count = await conn.fetchval("SELECT COUNT(*) FROM fhir_concept_maps")
        print(f"   ✅ ConceptMaps: {cm_count}")
        
        if cm_count > 0:
            sample = await conn.fetchrow("SELECT id, name, url FROM fhir_concept_maps LIMIT 1")
            print(f"   📝 Sample: {sample['name']} ({sample['url']})")
        
        # Test 7: Unified Search View
        print("\n7️⃣  Testing Unified Search View...")
        unified_count = await conn.fetchval("SELECT COUNT(*) FROM unified_terminology_search")
        print(f"   ✅ Total searchable concepts: {unified_count:,}")
        
        # Test full-text search
        print("\n8️⃣  Testing Full-Text Search...")
        results = await conn.fetch("""
            SELECT code_system, code, display
            FROM search_all_terminologies('diabetes', NULL, 5)
        """)
        print(f"   ✅ Search for 'diabetes' returned {len(results)} results:")
        for r in results:
            print(f"      • [{r['code_system']}] {r['code']}: {r['display'][:50]}...")
        
        # Test hierarchy query
        if snomed_concept_count > 0:
            print("\n9️⃣  Testing Hierarchy Query (SNOMED)...")
            # Get a sample concept with parents
            concept = await conn.fetchrow("""
                SELECT DISTINCT source_id
                FROM snomed_relationships
                WHERE type_id = 116680003 AND active = true
                LIMIT 1
            """)
            if concept:
                ancestors = await conn.fetch("""
                    SELECT * FROM get_concept_ancestors($1::text, 'SNOMED')
                    LIMIT 5
                """, str(concept['source_id']))
                print(f"   ✅ Concept {concept['source_id']} has {len(ancestors)} ancestors")
                for a in ancestors[:3]:
                    print(f"      • Level {a['level']}: {a['ancestor_display'][:50]}...")
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 INGESTION TEST SUMMARY")
        print("=" * 80)
        print(f"SNOMED CT:      {snomed_concept_count:>10,} concepts")
        print(f"LOINC:          {loinc_count:>10,} codes")
        print(f"ICD-10-CM:      {icd10_count:>10,} codes")
        print(f"FHIR CS:        {cs_count:>10,} code systems")
        print(f"FHIR VS:        {vs_count:>10,} value sets")
        print(f"FHIR CM:        {cm_count:>10,} concept maps")
        print(f"Total Unified:  {unified_count:>10,} searchable concepts")
        print("=" * 80)
        
        # Determine if ingestion was successful
        total = snomed_concept_count + loinc_count + icd10_count
        if total > 100000:  # Should have at least 100k concepts if ingestion worked
            print("✅ INGESTION TEST PASSED!")
        else:
            print("⚠️  WARNING: Low concept count. Verify data was loaded correctly.")
        
        print("=" * 80 + "\n")
    
    finally:
        await conn.close()


if __name__ == "__main__":
    try:
        asyncio.run(test_ingestion())
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
