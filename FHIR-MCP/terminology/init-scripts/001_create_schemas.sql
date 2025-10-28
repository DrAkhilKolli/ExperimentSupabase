-- ============================================================================
-- Complete Multi-Terminology Database Schema
-- Supports: SNOMED CT, LOINC, ICD-10-CM, CPT, FHIR Terminology
-- NO LLM required - pure terminology operations
-- ============================================================================

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "btree_gin";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- ============================================================================
-- 1. SNOMED CT Tables (RF2 Format)
-- ============================================================================

CREATE TABLE IF NOT EXISTS snomed_concepts (
    id BIGINT PRIMARY KEY,
    effective_time VARCHAR(8) NOT NULL,
    active BOOLEAN NOT NULL,
    module_id BIGINT NOT NULL,
    definition_status_id BIGINT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS snomed_descriptions (
    id BIGINT PRIMARY KEY,
    effective_time VARCHAR(8) NOT NULL,
    active BOOLEAN NOT NULL,
    module_id BIGINT NOT NULL,
    concept_id BIGINT NOT NULL REFERENCES snomed_concepts(id) ON DELETE CASCADE,
    language_code VARCHAR(3) NOT NULL,
    type_id BIGINT NOT NULL, -- 900000000000003001=FSN, 900000000000013009=Synonym
    term TEXT NOT NULL,
    case_significance_id BIGINT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS snomed_relationships (
    id BIGINT PRIMARY KEY,
    effective_time VARCHAR(8) NOT NULL,
    active BOOLEAN NOT NULL,
    module_id BIGINT NOT NULL,
    source_id BIGINT NOT NULL REFERENCES snomed_concepts(id) ON DELETE CASCADE,
    destination_id BIGINT NOT NULL REFERENCES snomed_concepts(id) ON DELETE CASCADE,
    relationship_group INT NOT NULL,
    type_id BIGINT NOT NULL, -- 116680003=IS-A
    characteristic_type_id BIGINT NOT NULL,
    modifier_id BIGINT NOT NULL
);

-- Indices for SNOMED CT
CREATE INDEX IF NOT EXISTS idx_snomed_concepts_active ON snomed_concepts(active);
CREATE INDEX IF NOT EXISTS idx_snomed_desc_concept ON snomed_descriptions(concept_id);
CREATE INDEX IF NOT EXISTS idx_snomed_desc_active ON snomed_descriptions(active);
CREATE INDEX IF NOT EXISTS idx_snomed_desc_type ON snomed_descriptions(type_id);
CREATE INDEX IF NOT EXISTS idx_snomed_desc_term ON snomed_descriptions USING gin(to_tsvector('english', term));
CREATE INDEX IF NOT EXISTS idx_snomed_rel_source ON snomed_relationships(source_id);
CREATE INDEX IF NOT EXISTS idx_snomed_rel_dest ON snomed_relationships(destination_id);
CREATE INDEX IF NOT EXISTS idx_snomed_rel_type ON snomed_relationships(type_id);
CREATE INDEX IF NOT EXISTS idx_snomed_rel_active ON snomed_relationships(active);

-- ============================================================================
-- 2. LOINC Tables (CSV Format)
-- ============================================================================

CREATE TABLE IF NOT EXISTS loinc_codes (
    loinc_num VARCHAR(10) PRIMARY KEY,
    component TEXT,
    property TEXT,
    time_aspct TEXT,
    system TEXT,
    scale_typ TEXT,
    method_typ TEXT,
    class TEXT,
    version_last_changed TEXT,
    change_type TEXT,
    definition_description TEXT,
    status VARCHAR(20),
    consumer_name TEXT,
    classtype INT,
    formula TEXT,
    example_units TEXT,
    long_common_name TEXT,
    short_name TEXT,
    external_copyright_notice TEXT,
    display_name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indices for LOINC
CREATE INDEX IF NOT EXISTS idx_loinc_component ON loinc_codes USING gin(to_tsvector('english', component));
CREATE INDEX IF NOT EXISTS idx_loinc_long_name ON loinc_codes USING gin(to_tsvector('english', long_common_name));
CREATE INDEX IF NOT EXISTS idx_loinc_status ON loinc_codes(status);
CREATE INDEX IF NOT EXISTS idx_loinc_class ON loinc_codes(class);

-- ============================================================================
-- 3. ICD-10-CM Tables (XML Format)
-- ============================================================================

CREATE TABLE IF NOT EXISTS icd10_codes (
    code VARCHAR(10) PRIMARY KEY,
    description TEXT NOT NULL,
    chapter VARCHAR(5),
    section VARCHAR(10),
    parent_code VARCHAR(10),
    is_billable BOOLEAN DEFAULT false,
    valid_for_coding BOOLEAN DEFAULT true,
    inclusion_terms TEXT[],
    exclusion_terms TEXT[],
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indices for ICD-10-CM
CREATE INDEX IF NOT EXISTS idx_icd10_desc ON icd10_codes USING gin(to_tsvector('english', description));
CREATE INDEX IF NOT EXISTS idx_icd10_parent ON icd10_codes(parent_code);
CREATE INDEX IF NOT EXISTS idx_icd10_chapter ON icd10_codes(chapter);
CREATE INDEX IF NOT EXISTS idx_icd10_billable ON icd10_codes(is_billable);

-- ============================================================================
-- 4. CPT / HCPCS Tables
-- ============================================================================

CREATE TABLE IF NOT EXISTS cpt_codes (
    code VARCHAR(10) PRIMARY KEY,
    description TEXT NOT NULL,
    category VARCHAR(50),
    subcategory VARCHAR(100),
    descriptor TEXT,
    modifiers VARCHAR(2)[],
    status VARCHAR(20), -- Active, Deleted, etc.
    effective_date DATE,
    termination_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indices for CPT
CREATE INDEX IF NOT EXISTS idx_cpt_desc ON cpt_codes USING gin(to_tsvector('english', description));
CREATE INDEX IF NOT EXISTS idx_cpt_category ON cpt_codes(category);
CREATE INDEX IF NOT EXISTS idx_cpt_status ON cpt_codes(status);

-- ============================================================================
-- 5. FHIR Terminology Resources (JSON Format)
-- ============================================================================

CREATE TABLE IF NOT EXISTS fhir_code_systems (
    id VARCHAR(255) PRIMARY KEY,
    url TEXT UNIQUE NOT NULL,
    version VARCHAR(50),
    name VARCHAR(255),
    title TEXT,
    status VARCHAR(20),
    experimental BOOLEAN DEFAULT false,
    publisher TEXT,
    description TEXT,
    content JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fhir_value_sets (
    id VARCHAR(255) PRIMARY KEY,
    url TEXT UNIQUE NOT NULL,
    version VARCHAR(50),
    name VARCHAR(255),
    title TEXT,
    status VARCHAR(20),
    experimental BOOLEAN DEFAULT false,
    publisher TEXT,
    description TEXT,
    content JSONB NOT NULL,
    expansion JSONB,
    expansion_timestamp TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fhir_concept_maps (
    id VARCHAR(255) PRIMARY KEY,
    url TEXT UNIQUE NOT NULL,
    version VARCHAR(50),
    name VARCHAR(255),
    title TEXT,
    status VARCHAR(20),
    source_uri TEXT,
    target_uri TEXT,
    content JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indices for FHIR resources
CREATE INDEX IF NOT EXISTS idx_fhir_cs_url ON fhir_code_systems(url);
CREATE INDEX IF NOT EXISTS idx_fhir_cs_status ON fhir_code_systems(status);
CREATE INDEX IF NOT EXISTS idx_fhir_cs_content ON fhir_code_systems USING gin(content);
CREATE INDEX IF NOT EXISTS idx_fhir_vs_url ON fhir_value_sets(url);
CREATE INDEX IF NOT EXISTS idx_fhir_vs_status ON fhir_value_sets(status);
CREATE INDEX IF NOT EXISTS idx_fhir_vs_content ON fhir_value_sets USING gin(content);
CREATE INDEX IF NOT EXISTS idx_fhir_cm_url ON fhir_concept_maps(url);
CREATE INDEX IF NOT EXISTS idx_fhir_cm_source ON fhir_concept_maps(source_uri);
CREATE INDEX IF NOT EXISTS idx_fhir_cm_target ON fhir_concept_maps(target_uri);

-- ============================================================================
-- 6. Additional Terminologies (RxNorm, CVX, etc.)
-- ============================================================================

CREATE TABLE IF NOT EXISTS rxnorm_codes (
    rxcui VARCHAR(20) PRIMARY KEY,
    str TEXT NOT NULL,
    tty VARCHAR(20), -- Term type: SCD, SBD, GPCK, etc.
    suppress VARCHAR(1),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cvx_codes (
    cvx_code VARCHAR(10) PRIMARY KEY,
    short_description VARCHAR(255),
    full_vaccine_name TEXT,
    notes TEXT,
    vaccine_status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 7. Unified Search View (ALL terminologies)
-- ============================================================================

CREATE MATERIALIZED VIEW IF NOT EXISTS unified_terminology_search AS
SELECT 
    'SNOMED' as code_system,
    'http://snomed.info/sct' as system_uri,
    CAST(c.id AS TEXT) as code,
    d.term as display,
    c.active as active,
    d.term as search_text
FROM snomed_concepts c
JOIN snomed_descriptions d ON d.concept_id = c.id
WHERE d.active = true AND d.type_id = 900000000000003001 -- FSN only

UNION ALL

SELECT 
    'LOINC' as code_system,
    'http://loinc.org' as system_uri,
    loinc_num as code,
    COALESCE(long_common_name, short_name, component) as display,
    (status = 'ACTIVE') as active,
    COALESCE(long_common_name, short_name, component) as search_text
FROM loinc_codes
WHERE status = 'ACTIVE' OR status IS NULL

UNION ALL

SELECT 
    'ICD-10-CM' as code_system,
    'http://hl7.org/fhir/sid/icd-10-cm' as system_uri,
    code,
    description as display,
    valid_for_coding as active,
    description as search_text
FROM icd10_codes
WHERE valid_for_coding = true

UNION ALL

SELECT 
    'CPT' as code_system,
    'http://www.ama-assn.org/go/cpt' as system_uri,
    code,
    description as display,
    (status = 'Active') as active,
    description as search_text
FROM cpt_codes
WHERE status = 'Active' OR status IS NULL;

-- Index on unified view
CREATE INDEX IF NOT EXISTS idx_unified_search_text 
ON unified_terminology_search 
USING gin(to_tsvector('english', search_text));

CREATE INDEX IF NOT EXISTS idx_unified_system ON unified_terminology_search(code_system);
CREATE INDEX IF NOT EXISTS idx_unified_code ON unified_terminology_search(code);
CREATE INDEX IF NOT EXISTS idx_unified_active ON unified_terminology_search(active);

-- ============================================================================
-- 8. Functions for FHIR Operations (NO LLM!)
-- ============================================================================

-- Function: Search across all terminologies
CREATE OR REPLACE FUNCTION search_all_terminologies(
    search_term TEXT,
    code_systems TEXT[] DEFAULT NULL,
    limit_count INT DEFAULT 20
)
RETURNS TABLE (
    code_system TEXT,
    system_uri TEXT,
    code TEXT,
    display TEXT,
    rank REAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        t.code_system,
        t.system_uri,
        t.code,
        t.display,
        ts_rank(to_tsvector('english', t.search_text), 
                plainto_tsquery('english', search_term)) as rank
    FROM unified_terminology_search t
    WHERE to_tsvector('english', t.search_text) @@ plainto_tsquery('english', search_term)
      AND (code_systems IS NULL OR t.code_system = ANY(code_systems))
      AND t.active = true
    ORDER BY rank DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql STABLE;

-- Function: Get concept hierarchy (SNOMED & ICD-10)
CREATE OR REPLACE FUNCTION get_concept_ancestors(
    concept_code TEXT,
    code_system_name TEXT
)
RETURNS TABLE (
    ancestor_code TEXT,
    ancestor_display TEXT,
    level INT
) AS $$
BEGIN
    IF code_system_name = 'SNOMED' THEN
        RETURN QUERY
        WITH RECURSIVE ancestors AS (
            SELECT CAST(destination_id AS TEXT) as code, 1 as lvl
            FROM snomed_relationships
            WHERE source_id = CAST(concept_code AS BIGINT)
              AND type_id = 116680003
              AND active = true
            
            UNION ALL
            
            SELECT CAST(r.destination_id AS TEXT), a.lvl + 1
            FROM snomed_relationships r
            JOIN ancestors a ON r.source_id = CAST(a.code AS BIGINT)
            WHERE r.type_id = 116680003
              AND r.active = true
              AND a.lvl < 10
        )
        SELECT 
            a.code,
            d.term,
            a.lvl
        FROM ancestors a
        JOIN snomed_descriptions d ON d.concept_id = CAST(a.code AS BIGINT)
        WHERE d.type_id = 900000000000003001 AND d.active = true;
    
    ELSIF code_system_name = 'ICD-10-CM' THEN
        RETURN QUERY
        WITH RECURSIVE ancestors AS (
            SELECT parent_code as code, 1 as lvl
            FROM icd10_codes
            WHERE code = concept_code
            
            UNION ALL
            
            SELECT i.parent_code, a.lvl + 1
            FROM icd10_codes i
            JOIN ancestors a ON i.code = a.code
            WHERE i.parent_code IS NOT NULL
              AND a.lvl < 10
        )
        SELECT 
            a.code,
            i.description,
            a.lvl
        FROM ancestors a
        JOIN icd10_codes i ON i.code = a.code
        WHERE a.code IS NOT NULL;
    END IF;
END;
$$ LANGUAGE plpgsql STABLE;

-- Function: Get concept descendants
CREATE OR REPLACE FUNCTION get_concept_descendants(
    concept_code TEXT,
    code_system_name TEXT,
    max_depth INT DEFAULT 10
)
RETURNS TABLE (
    descendant_code TEXT,
    descendant_display TEXT,
    level INT
) AS $$
BEGIN
    IF code_system_name = 'SNOMED' THEN
        RETURN QUERY
        WITH RECURSIVE descendants AS (
            SELECT CAST(source_id AS TEXT) as code, 1 as lvl
            FROM snomed_relationships
            WHERE destination_id = CAST(concept_code AS BIGINT)
              AND type_id = 116680003
              AND active = true
            
            UNION ALL
            
            SELECT CAST(r.source_id AS TEXT), d.lvl + 1
            FROM snomed_relationships r
            JOIN descendants d ON r.destination_id = CAST(d.code AS BIGINT)
            WHERE r.type_id = 116680003
              AND r.active = true
              AND d.lvl < max_depth
        )
        SELECT 
            d.code,
            desc.term,
            d.lvl
        FROM descendants d
        JOIN snomed_descriptions desc ON desc.concept_id = CAST(d.code AS BIGINT)
        WHERE desc.type_id = 900000000000003001 AND desc.active = true;
    END IF;
END;
$$ LANGUAGE plpgsql STABLE;

-- Function: Refresh materialized view
CREATE OR REPLACE FUNCTION refresh_terminology_views()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW unified_terminology_search;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- 9. Performance Tuning
-- ============================================================================

-- Set optimal PostgreSQL parameters for terminology database
-- These will be applied on database startup

COMMENT ON DATABASE terminology IS 'Multi-terminology database supporting SNOMED CT, LOINC, ICD-10, CPT, FHIR, and more. NO LLM required - uses PostgreSQL full-text search.';

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO terminology;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO terminology;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO terminology;

-- Success message
DO $$
BEGIN
    RAISE NOTICE '✅ Terminology database schema created successfully!';
    RAISE NOTICE '   Tables: SNOMED CT, LOINC, ICD-10-CM, CPT, FHIR';
    RAISE NOTICE '   Functions: search_all_terminologies, get_concept_ancestors, get_concept_descendants';
    RAISE NOTICE '   Views: unified_terminology_search';
    RAISE NOTICE '   Ready for data ingestion!';
END $$;
