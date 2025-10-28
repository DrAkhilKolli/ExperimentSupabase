"""
MCP Terminology Tools for FHIR-MCP Server.

This module provides MCP tools that connect to the local PostgreSQL terminology database
and expose terminology operations for search, lookup, validation, and hierarchy traversal.

Supported terminologies:
- SNOMED CT (RF2 format)
- LOINC (CSV format)
- ICD-10-CM (XML format)
- CPT codes
- FHIR CodeSystem/ValueSet/ConceptMap

Features:
- Multi-terminology unified search (no LLM required)
- Code lookup with details and properties
- Hierarchy traversal (ancestors, descendants)
- Code validation
- Concept mapping between systems
- Full-text search with PostgreSQL GIN indices
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncpg
import os
from loguru import logger

from ..error_handling import FHIROperationError


class TerminologyDatabase:
    """PostgreSQL terminology database connection manager."""
    
    _pool: Optional[asyncpg.Pool] = None
    
    @classmethod
    async def get_pool(cls) -> asyncpg.Pool:
        """Get or create the database connection pool."""
        if cls._pool is None:
            # Connection parameters from environment
            db_host = os.getenv("TERMINOLOGY_DB_HOST", "localhost")
            db_port = int(os.getenv("TERMINOLOGY_DB_PORT", "5433"))
            db_user = os.getenv("TERMINOLOGY_DB_USER", "terminology")
            db_password = os.getenv("TERMINOLOGY_DB_PASSWORD", "changeme123")
            db_name = os.getenv("TERMINOLOGY_DB_NAME", "terminology")
            
            try:
                cls._pool = await asyncpg.create_pool(
                    host=db_host,
                    port=db_port,
                    user=db_user,
                    password=db_password,
                    database=db_name,
                    min_size=2,
                    max_size=10,
                    command_timeout=60,
                )
                logger.info(f"Connected to terminology database at {db_host}:{db_port}")
            except Exception as e:
                logger.error(f"Failed to connect to terminology database: {e}")
                raise FHIROperationError(f"Terminology database connection failed: {str(e)}")
        
        return cls._pool
    
    @classmethod
    async def close_pool(cls):
        """Close the database connection pool."""
        if cls._pool:
            await cls._pool.close()
            cls._pool = None
            logger.info("Closed terminology database connection pool")


# ============================================================================
# MCP Terminology Tools
# ============================================================================

async def search_terminology(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Search across all terminology systems using full-text search.
    
    This tool searches SNOMED CT, LOINC, ICD-10, CPT, and FHIR CodeSystems
    simultaneously and returns unified results.
    
    Args:
        payload: {
            "query": str,              # Search query text (required)
            "system": str,             # Filter by system URI (optional)
            "language": str,           # Language code, default "en" (optional)
            "limit": int,              # Max results, default 20 (optional)
            "offset": int,             # Pagination offset, default 0 (optional)
            "includeInactive": bool    # Include inactive codes, default false (optional)
        }
    
    Returns:
        {
            "total": int,
            "offset": int,
            "limit": int,
            "results": [
                {
                    "system": str,          # System URI
                    "code": str,            # Code value
                    "display": str,         # Preferred term/display
                    "definition": str,      # Definition (if available)
                    "status": str,          # active/inactive
                    "rank": float           # Search relevance rank
                }
            ]
        }
    """
    try:
        query = payload.get("query", "").strip()
        if not query:
            raise ValueError("Search query is required")
        
        system = payload.get("system")
        language = payload.get("language", "en")
        limit = min(payload.get("limit", 20), 100)  # Cap at 100
        offset = payload.get("offset", 0)
        include_inactive = payload.get("includeInactive", False)
        
        pool = await TerminologyDatabase.get_pool()
        
        async with pool.acquire() as conn:
            # Use the materialized view for unified search
            sql = """
                SELECT 
                    system,
                    code,
                    display,
                    definition,
                    status,
                    ts_rank(search_vector, plainto_tsquery('english', $1)) as rank
                FROM unified_terminology_search
                WHERE search_vector @@ plainto_tsquery('english', $1)
            """
            
            params = [query]
            param_idx = 2
            
            # Filter by system if specified
            if system:
                sql += f" AND system = ${param_idx}"
                params.append(system)
                param_idx += 1
            
            # Filter by language (mainly for SNOMED)
            if language != "en":
                sql += f" AND (language IS NULL OR language = ${param_idx})"
                params.append(language)
                param_idx += 1
            
            # Filter inactive codes
            if not include_inactive:
                sql += " AND status = 'active'"
            
            # Order by relevance and limit
            sql += f" ORDER BY rank DESC, display LIMIT ${param_idx} OFFSET ${param_idx + 1}"
            params.extend([limit, offset])
            
            rows = await conn.fetch(sql, *params)
            
            # Count total matches
            count_sql = """
                SELECT COUNT(*) 
                FROM unified_terminology_search
                WHERE search_vector @@ plainto_tsquery('english', $1)
            """
            count_params = [query]
            
            if system:
                count_sql += " AND system = $2"
                count_params.append(system)
            
            if not include_inactive:
                count_sql += " AND status = 'active'"
            
            total = await conn.fetchval(count_sql, *count_params)
            
            results = [
                {
                    "system": row["system"],
                    "code": row["code"],
                    "display": row["display"],
                    "definition": row["definition"],
                    "status": row["status"],
                    "rank": float(row["rank"]) if row["rank"] else 0.0
                }
                for row in rows
            ]
            
            return {
                "total": total,
                "offset": offset,
                "limit": limit,
                "results": results
            }
    
    except Exception as e:
        logger.error(f"Terminology search failed: {e}")
        raise FHIROperationError(f"Terminology search failed: {str(e)}")


async def lookup_code(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Lookup detailed information about a specific code.
    
    Args:
        payload: {
            "system": str,    # System URI (required)
            "code": str,      # Code value (required)
            "language": str,  # Language code, default "en" (optional)
            "properties": [str]  # Requested properties (optional)
        }
    
    Returns:
        {
            "system": str,
            "code": str,
            "display": str,
            "definition": str,
            "status": str,
            "properties": {
                "property_name": "property_value",
                ...
            },
            "designations": [
                {
                    "language": str,
                    "use": str,
                    "value": str
                }
            ]
        }
    """
    try:
        system = payload.get("system", "").strip()
        code = payload.get("code", "").strip()
        language = payload.get("language", "en")
        
        if not system or not code:
            raise ValueError("Both system and code are required")
        
        pool = await TerminologyDatabase.get_pool()
        
        async with pool.acquire() as conn:
            # Determine which table to query based on system
            result = None
            
            if "snomed.info/sct" in system:
                # SNOMED CT lookup
                result = await _lookup_snomed_code(conn, code, language)
            
            elif "loinc.org" in system:
                # LOINC lookup
                result = await _lookup_loinc_code(conn, code)
            
            elif "icd-10-cm" in system or "icd10cm" in system:
                # ICD-10-CM lookup
                result = await _lookup_icd10_code(conn, code)
            
            elif "cpt" in system.lower():
                # CPT lookup
                result = await _lookup_cpt_code(conn, code)
            
            else:
                # Try FHIR CodeSystem
                result = await _lookup_fhir_code(conn, system, code)
            
            if not result:
                raise FHIROperationError(f"Code {code} not found in system {system}")
            
            return result
    
    except Exception as e:
        logger.error(f"Code lookup failed: {e}")
        raise FHIROperationError(f"Code lookup failed: {str(e)}")


async def _lookup_snomed_code(conn: asyncpg.Connection, code: str, language: str) -> Optional[Dict[str, Any]]:
    """Lookup SNOMED CT concept."""
    # Get concept details
    concept_row = await conn.fetchrow("""
        SELECT concept_id, effective_time, active, module_id, definition_status_id
        FROM snomed_concepts
        WHERE concept_id = $1 AND active = true
        ORDER BY effective_time DESC
        LIMIT 1
    """, code)
    
    if not concept_row:
        return None
    
    # Get descriptions (FSN and preferred term)
    descriptions = await conn.fetch("""
        SELECT 
            description_id,
            type_id,
            term,
            language_code,
            CASE 
                WHEN type_id = '900000000000003001' THEN 'FSN'
                WHEN type_id = '900000000000013009' THEN 'Synonym'
                ELSE 'Other'
            END as designation_use
        FROM snomed_descriptions
        WHERE concept_id = $1 
        AND active = true
        AND (language_code = $2 OR language_code = 'en')
        ORDER BY 
            CASE WHEN type_id = '900000000000003001' THEN 0 ELSE 1 END,
            effective_time DESC
    """, code, language)
    
    # Get relationships (for properties)
    relationships = await conn.fetch("""
        SELECT relationship_id, type_id, destination_id
        FROM snomed_relationships
        WHERE source_id = $1 AND active = true
    """, code)
    
    # Build result
    display = descriptions[0]["term"] if descriptions else code
    definition = next((d["term"] for d in descriptions if d["designation_use"] == "FSN"), None)
    
    return {
        "system": "http://snomed.info/sct",
        "code": code,
        "display": display,
        "definition": definition,
        "status": "active" if concept_row["active"] else "inactive",
        "properties": {
            "effectiveTime": str(concept_row["effective_time"]),
            "moduleId": concept_row["module_id"],
            "definitionStatusId": concept_row["definition_status_id"],
            "relationshipCount": len(relationships)
        },
        "designations": [
            {
                "language": d["language_code"],
                "use": d["designation_use"],
                "value": d["term"]
            }
            for d in descriptions
        ]
    }


async def _lookup_loinc_code(conn: asyncpg.Connection, code: str) -> Optional[Dict[str, Any]]:
    """Lookup LOINC code."""
    row = await conn.fetchrow("""
        SELECT 
            loinc_num, component, property, time_aspct, system,
            scale_typ, method_typ, class, long_common_name, shortname,
            status, version_first_released
        FROM loinc_codes
        WHERE loinc_num = $1
    """, code)
    
    if not row:
        return None
    
    return {
        "system": "http://loinc.org",
        "code": code,
        "display": row["long_common_name"] or row["shortname"] or code,
        "definition": f"{row['component']} {row['property']} {row['time_aspct']} {row['system']} {row['scale_typ']}",
        "status": row["status"].lower() if row["status"] else "active",
        "properties": {
            "component": row["component"],
            "property": row["property"],
            "timeAspect": row["time_aspct"],
            "system": row["system"],
            "scaleType": row["scale_typ"],
            "methodType": row["method_typ"],
            "class": row["class"],
            "versionFirstReleased": row["version_first_released"]
        },
        "designations": [
            {"language": "en", "use": "long", "value": row["long_common_name"]},
            {"language": "en", "use": "short", "value": row["shortname"]}
        ] if row["long_common_name"] else []
    }


async def _lookup_icd10_code(conn: asyncpg.Connection, code: str) -> Optional[Dict[str, Any]]:
    """Lookup ICD-10-CM code."""
    row = await conn.fetchrow("""
        SELECT code, description, category_title, includes, excludes1, excludes2
        FROM icd10_codes
        WHERE code = $1
    """, code)
    
    if not row:
        return None
    
    return {
        "system": "http://hl7.org/fhir/sid/icd-10-cm",
        "code": code,
        "display": row["description"],
        "definition": row["category_title"],
        "status": "active",
        "properties": {
            "includes": row["includes"],
            "excludes1": row["excludes1"],
            "excludes2": row["excludes2"]
        },
        "designations": []
    }


async def _lookup_cpt_code(conn: asyncpg.Connection, code: str) -> Optional[Dict[str, Any]]:
    """Lookup CPT code."""
    row = await conn.fetchrow("""
        SELECT code, description, category, modifier_required, add_on_code
        FROM cpt_codes
        WHERE code = $1
    """, code)
    
    if not row:
        return None
    
    return {
        "system": "http://www.ama-assn.org/go/cpt",
        "code": code,
        "display": row["description"],
        "definition": None,
        "status": "active",
        "properties": {
            "category": row["category"],
            "modifierRequired": row["modifier_required"],
            "addOnCode": row["add_on_code"]
        },
        "designations": []
    }


async def _lookup_fhir_code(conn: asyncpg.Connection, system: str, code: str) -> Optional[Dict[str, Any]]:
    """Lookup code from FHIR CodeSystem."""
    row = await conn.fetchrow("""
        SELECT c.code, c.display, c.definition, c.properties, cs.status
        FROM fhir_code_system_concepts c
        JOIN fhir_code_systems cs ON c.code_system_url = cs.url
        WHERE c.code_system_url = $1 AND c.code = $2
    """, system, code)
    
    if not row:
        return None
    
    return {
        "system": system,
        "code": code,
        "display": row["display"],
        "definition": row["definition"],
        "status": row["status"],
        "properties": row["properties"] or {},
        "designations": []
    }


async def validate_code(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate that a code exists in a terminology system.
    
    Args:
        payload: {
            "system": str,    # System URI (required)
            "code": str,      # Code value (required)
            "display": str,   # Display text to validate (optional)
        }
    
    Returns:
        {
            "result": bool,       # True if valid
            "message": str,       # Validation message
            "display": str        # Correct display (if code is valid)
        }
    """
    try:
        system = payload.get("system", "").strip()
        code = payload.get("code", "").strip()
        display = payload.get("display", "").strip()
        
        if not system or not code:
            raise ValueError("Both system and code are required")
        
        # Try to lookup the code
        lookup_result = await lookup_code({"system": system, "code": code})
        
        if not lookup_result:
            return {
                "result": False,
                "message": f"Code {code} not found in system {system}",
                "display": None
            }
        
        # If display provided, check if it matches
        if display:
            correct_display = lookup_result.get("display", "")
            if display.lower() != correct_display.lower():
                return {
                    "result": True,
                    "message": f"Code is valid but display does not match. Expected: '{correct_display}'",
                    "display": correct_display
                }
        
        return {
            "result": True,
            "message": "Code is valid",
            "display": lookup_result.get("display")
        }
    
    except Exception as e:
        logger.error(f"Code validation failed: {e}")
        return {
            "result": False,
            "message": f"Validation error: {str(e)}",
            "display": None
        }


async def get_concept_hierarchy(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get the hierarchical relationships for a concept.
    
    Currently supports SNOMED CT hierarchy traversal (IS-A relationships).
    
    Args:
        payload: {
            "system": str,      # System URI (required)
            "code": str,        # Code value (required)
            "direction": str,   # "ancestors" or "descendants" (required)
            "maxDepth": int,    # Maximum depth to traverse, default 5 (optional)
        }
    
    Returns:
        {
            "system": str,
            "code": str,
            "direction": str,
            "hierarchy": [
                {
                    "code": str,
                    "display": str,
                    "level": int,     # Distance from source (0 = source)
                    "relationship": str
                }
            ]
        }
    """
    try:
        system = payload.get("system", "").strip()
        code = payload.get("code", "").strip()
        direction = payload.get("direction", "ancestors").lower()
        max_depth = min(payload.get("maxDepth", 5), 10)  # Cap at 10 levels
        
        if not system or not code:
            raise ValueError("Both system and code are required")
        
        if direction not in ["ancestors", "descendants"]:
            raise ValueError("Direction must be 'ancestors' or 'descendants'")
        
        if "snomed.info/sct" not in system:
            raise FHIROperationError("Hierarchy traversal currently only supported for SNOMED CT")
        
        pool = await TerminologyDatabase.get_pool()
        
        async with pool.acquire() as conn:
            if direction == "ancestors":
                function_name = "get_concept_ancestors"
            else:
                function_name = "get_concept_descendants"
            
            rows = await conn.fetch(f"""
                SELECT concept_id, display, level
                FROM {function_name}($1, $2)
            """, code, max_depth)
            
            hierarchy = [
                {
                    "code": row["concept_id"],
                    "display": row["display"],
                    "level": row["level"],
                    "relationship": "IS-A"
                }
                for row in rows
            ]
            
            return {
                "system": system,
                "code": code,
                "direction": direction,
                "hierarchy": hierarchy
            }
    
    except Exception as e:
        logger.error(f"Hierarchy traversal failed: {e}")
        raise FHIROperationError(f"Hierarchy traversal failed: {str(e)}")


async def expand_valueset(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Expand a FHIR ValueSet to get all codes.
    
    Args:
        payload: {
            "url": str,         # ValueSet URL (required)
            "filter": str,      # Filter text (optional)
            "limit": int,       # Max codes to return, default 100 (optional)
            "offset": int       # Pagination offset, default 0 (optional)
        }
    
    Returns:
        {
            "url": str,
            "name": str,
            "title": str,
            "status": str,
            "expansion": {
                "total": int,
                "offset": int,
                "contains": [
                    {
                        "system": str,
                        "code": str,
                        "display": str
                    }
                ]
            }
        }
    """
    try:
        url = payload.get("url", "").strip()
        filter_text = payload.get("filter", "").strip()
        limit = min(payload.get("limit", 100), 500)  # Cap at 500
        offset = payload.get("offset", 0)
        
        if not url:
            raise ValueError("ValueSet URL is required")
        
        pool = await TerminologyDatabase.get_pool()
        
        async with pool.acquire() as conn:
            # Get ValueSet metadata
            vs_row = await conn.fetchrow("""
                SELECT url, name, title, status, version, description
                FROM fhir_value_sets
                WHERE url = $1
            """, url)
            
            if not vs_row:
                raise FHIROperationError(f"ValueSet {url} not found")
            
            # Get ValueSet concepts (from compose.include)
            sql = """
                SELECT DISTINCT
                    vsc.system,
                    vsc.code,
                    vsc.display
                FROM fhir_value_set_concepts vsc
                WHERE vsc.value_set_url = $1
            """
            
            params = [url]
            param_idx = 2
            
            # Apply filter if provided
            if filter_text:
                sql += f" AND (vsc.display ILIKE ${param_idx} OR vsc.code ILIKE ${param_idx})"
                params.append(f"%{filter_text}%")
                param_idx += 1
            
            # Order and paginate
            sql += f" ORDER BY vsc.display LIMIT ${param_idx} OFFSET ${param_idx + 1}"
            params.extend([limit, offset])
            
            rows = await conn.fetch(sql, *params)
            
            # Count total
            count_sql = """
                SELECT COUNT(DISTINCT vsc.code)
                FROM fhir_value_set_concepts vsc
                WHERE vsc.value_set_url = $1
            """
            count_params = [url]
            
            if filter_text:
                count_sql += " AND (vsc.display ILIKE $2 OR vsc.code ILIKE $2)"
                count_params.append(f"%{filter_text}%")
            
            total = await conn.fetchval(count_sql, *count_params)
            
            return {
                "url": url,
                "name": vs_row["name"],
                "title": vs_row["title"],
                "status": vs_row["status"],
                "expansion": {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "total": total,
                    "offset": offset,
                    "contains": [
                        {
                            "system": row["system"],
                            "code": row["code"],
                            "display": row["display"]
                        }
                        for row in rows
                    ]
                }
            }
    
    except Exception as e:
        logger.error(f"ValueSet expansion failed: {e}")
        raise FHIROperationError(f"ValueSet expansion failed: {str(e)}")


async def translate_code(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Translate a code from one system to another using ConceptMap.
    
    Args:
        payload: {
            "system": str,      # Source system URI (required)
            "code": str,        # Source code (required)
            "targetSystem": str # Target system URI (optional)
        }
    
    Returns:
        {
            "result": bool,
            "message": str,
            "matches": [
                {
                    "equivalence": str,  # equivalent, equal, wider, narrower, etc.
                    "concept": {
                        "system": str,
                        "code": str,
                        "display": str
                    }
                }
            ]
        }
    """
    try:
        system = payload.get("system", "").strip()
        code = payload.get("code", "").strip()
        target_system = payload.get("targetSystem", "").strip()
        
        if not system or not code:
            raise ValueError("Both system and code are required")
        
        pool = await TerminologyDatabase.get_pool()
        
        async with pool.acquire() as conn:
            # Find ConceptMaps that map from this system
            sql = """
                SELECT DISTINCT
                    cm.url,
                    cm.name,
                    cme.target_system,
                    cme.target_code,
                    cme.target_display,
                    cme.equivalence
                FROM fhir_concept_maps cm
                JOIN fhir_concept_map_elements cme ON cm.url = cme.concept_map_url
                WHERE cme.source_system = $1 
                AND cme.source_code = $2
            """
            
            params = [system, code]
            
            if target_system:
                sql += " AND cme.target_system = $3"
                params.append(target_system)
            
            rows = await conn.fetch(sql, *params)
            
            if not rows:
                return {
                    "result": False,
                    "message": f"No mapping found for {system}|{code}",
                    "matches": []
                }
            
            matches = [
                {
                    "equivalence": row["equivalence"],
                    "concept": {
                        "system": row["target_system"],
                        "code": row["target_code"],
                        "display": row["target_display"]
                    }
                }
                for row in rows
            ]
            
            return {
                "result": True,
                "message": f"Found {len(matches)} mapping(s)",
                "matches": matches
            }
    
    except Exception as e:
        logger.error(f"Code translation failed: {e}")
        raise FHIROperationError(f"Code translation failed: {str(e)}")


async def get_terminology_statistics(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get statistics about loaded terminology data.
    
    Returns:
        {
            "timestamp": str,
            "systems": [
                {
                    "system": str,
                    "name": str,
                    "totalCodes": int,
                    "activeCodes": int,
                    "lastUpdated": str
                }
            ]
        }
    """
    try:
        pool = await TerminologyDatabase.get_pool()
        
        async with pool.acquire() as conn:
            stats = []
            
            # SNOMED CT stats
            snomed_total = await conn.fetchval("SELECT COUNT(*) FROM snomed_concepts")
            snomed_active = await conn.fetchval("SELECT COUNT(*) FROM snomed_concepts WHERE active = true")
            snomed_latest = await conn.fetchval("SELECT MAX(effective_time) FROM snomed_concepts")
            
            if snomed_total > 0:
                stats.append({
                    "system": "http://snomed.info/sct",
                    "name": "SNOMED CT",
                    "totalCodes": snomed_total,
                    "activeCodes": snomed_active,
                    "lastUpdated": str(snomed_latest) if snomed_latest else "unknown"
                })
            
            # LOINC stats
            loinc_total = await conn.fetchval("SELECT COUNT(*) FROM loinc_codes")
            loinc_active = await conn.fetchval("SELECT COUNT(*) FROM loinc_codes WHERE status = 'ACTIVE'")
            loinc_version = await conn.fetchval("SELECT MAX(version_first_released) FROM loinc_codes")
            
            if loinc_total > 0:
                stats.append({
                    "system": "http://loinc.org",
                    "name": "LOINC",
                    "totalCodes": loinc_total,
                    "activeCodes": loinc_active,
                    "lastUpdated": loinc_version or "unknown"
                })
            
            # ICD-10-CM stats
            icd10_total = await conn.fetchval("SELECT COUNT(*) FROM icd10_codes")
            
            if icd10_total > 0:
                stats.append({
                    "system": "http://hl7.org/fhir/sid/icd-10-cm",
                    "name": "ICD-10-CM",
                    "totalCodes": icd10_total,
                    "activeCodes": icd10_total,
                    "lastUpdated": "2024"
                })
            
            # CPT stats
            cpt_total = await conn.fetchval("SELECT COUNT(*) FROM cpt_codes")
            
            if cpt_total > 0:
                stats.append({
                    "system": "http://www.ama-assn.org/go/cpt",
                    "name": "CPT",
                    "totalCodes": cpt_total,
                    "activeCodes": cpt_total,
                    "lastUpdated": "2024"
                })
            
            # FHIR CodeSystems stats
            fhir_systems = await conn.fetch("""
                SELECT 
                    cs.url,
                    cs.name,
                    COUNT(c.code) as total_codes
                FROM fhir_code_systems cs
                LEFT JOIN fhir_code_system_concepts c ON cs.url = c.code_system_url
                GROUP BY cs.url, cs.name
            """)
            
            for row in fhir_systems:
                stats.append({
                    "system": row["url"],
                    "name": row["name"] or "FHIR CodeSystem",
                    "totalCodes": row["total_codes"],
                    "activeCodes": row["total_codes"],
                    "lastUpdated": "unknown"
                })
            
            return {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "systems": stats
            }
    
    except Exception as e:
        logger.error(f"Failed to get terminology statistics: {e}")
        raise FHIROperationError(f"Failed to get terminology statistics: {str(e)}")
