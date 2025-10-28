"""
Integration tests for MCP Terminology Tools.

These tests verify that the terminology tools correctly integrate with the
PostgreSQL terminology database and return expected results.

Run with: pytest tests/test_terminology_tools_integration.py -v
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime

# Import terminology tools
from fhir_mcp.tools import terminology_tools
from fhir_mcp.schemas.terminology_schemas import (
    SearchTerminologyInput,
    LookupCodeInput,
    ValidateCodeInput,
    ConceptHierarchyInput,
    ExpandValueSetInput,
    TranslateCodeInput,
    GetTerminologyStatisticsInput,
)


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def mock_db_pool():
    """Mock database connection pool."""
    pool = MagicMock()
    pool.acquire = AsyncMock()
    return pool


@pytest.fixture
def mock_db_connection():
    """Mock database connection."""
    conn = MagicMock()
    conn.fetch = AsyncMock()
    conn.fetchrow = AsyncMock()
    conn.fetchval = AsyncMock()
    conn.close = AsyncMock()
    return conn


@pytest.fixture
async def setup_db_pool(mock_db_pool, mock_db_connection):
    """Setup mock database pool for tests."""
    mock_db_pool.acquire.return_value.__aenter__.return_value = mock_db_connection
    
    with patch.object(terminology_tools.TerminologyDatabase, '_pool', mock_db_pool):
        yield mock_db_connection


# ============================================================================
# Search Terminology Tests
# ============================================================================

@pytest.mark.asyncio
async def test_search_terminology_basic(setup_db_pool):
    """Test basic terminology search."""
    mock_conn = setup_db_pool
    
    # Mock search results
    mock_conn.fetch.return_value = [
        {
            "code": "73211009",
            "system": "http://snomed.info/sct",
            "display": "Diabetes mellitus",
            "definition": "A metabolic disorder",
            "status": "active",
            "rank": 0.9
        },
        {
            "code": "E11",
            "system": "http://hl7.org/fhir/sid/icd-10-cm",
            "display": "Type 2 diabetes mellitus",
            "definition": None,
            "status": "active",
            "rank": 0.8
        }
    ]
    mock_conn.fetchval.return_value = 2
    
    # Call search function
    result = await terminology_tools.search_terminology({
        "query": "diabetes",
        "limit": 20,
        "offset": 0,
        "includeInactive": False
    })
    
    # Assertions
    assert "results" in result
    assert len(result["results"]) == 2
    assert result["results"][0]["code"] == "73211009"
    assert result["results"][0]["system"] == "http://snomed.info/sct"
    assert result["total"] == 2
    assert result["hasMore"] is False


@pytest.mark.asyncio
async def test_search_terminology_with_system_filter(setup_db_pool):
    """Test search with system filter."""
    mock_conn = setup_db_pool
    
    mock_conn.fetch.return_value = [
        {
            "code": "73211009",
            "system": "http://snomed.info/sct",
            "display": "Diabetes mellitus",
            "definition": "A metabolic disorder",
            "status": "active",
            "rank": 0.9
        }
    ]
    mock_conn.fetchval.return_value = 1
    
    result = await terminology_tools.search_terminology({
        "query": "diabetes",
        "system": "http://snomed.info/sct",
        "limit": 20
    })
    
    assert len(result["results"]) == 1
    assert result["results"][0]["system"] == "http://snomed.info/sct"


@pytest.mark.asyncio
async def test_search_terminology_pagination(setup_db_pool):
    """Test search with pagination."""
    mock_conn = setup_db_pool
    
    # Mock 15 results but only return 10 (limit)
    mock_results = [
        {
            "code": f"CODE{i}",
            "system": "http://snomed.info/sct",
            "display": f"Concept {i}",
            "definition": None,
            "status": "active",
            "rank": 0.5
        }
        for i in range(10)
    ]
    mock_conn.fetch.return_value = mock_results
    mock_conn.fetchval.return_value = 15  # Total count
    
    result = await terminology_tools.search_terminology({
        "query": "test",
        "limit": 10,
        "offset": 0
    })
    
    assert len(result["results"]) == 10
    assert result["total"] == 15
    assert result["hasMore"] is True


# ============================================================================
# Lookup Code Tests
# ============================================================================

@pytest.mark.asyncio
async def test_lookup_code_snomed(setup_db_pool):
    """Test SNOMED CT code lookup."""
    mock_conn = setup_db_pool
    
    # Mock SNOMED concept
    mock_conn.fetchrow.side_effect = [
        {
            "code": "73211009",
            "display": "Diabetes mellitus",
            "definition": "A metabolic disorder",
            "active": True,
            "effective_time": "20020131",
            "module_id": "900000000000207008"
        },
        None,  # No LOINC match
        None,  # No ICD-10 match
        None,  # No FHIR match
    ]
    
    # Mock descriptions
    mock_conn.fetch.return_value = [
        {
            "type": "FSN",
            "term": "Diabetes mellitus (disorder)",
            "language_code": "en",
            "case_significance": "ci"
        },
        {
            "type": "SYNONYM",
            "term": "DM",
            "language_code": "en",
            "case_significance": "ci"
        }
    ]
    
    result = await terminology_tools.lookup_code({
        "system": "http://snomed.info/sct",
        "code": "73211009"
    })
    
    assert result["code"] == "73211009"
    assert result["system"] == "http://snomed.info/sct"
    assert result["display"] == "Diabetes mellitus"
    assert result["status"] == "active"
    assert len(result["designations"]) == 2


@pytest.mark.asyncio
async def test_lookup_code_not_found(setup_db_pool):
    """Test lookup with non-existent code."""
    mock_conn = setup_db_pool
    
    # All queries return None (code not found)
    mock_conn.fetchrow.return_value = None
    
    with pytest.raises(Exception, match="Code.*not found"):
        await terminology_tools.lookup_code({
            "system": "http://snomed.info/sct",
            "code": "INVALID"
        })


# ============================================================================
# Validate Code Tests
# ============================================================================

@pytest.mark.asyncio
async def test_validate_code_valid(setup_db_pool):
    """Test validation of valid code."""
    mock_conn = setup_db_pool
    
    mock_conn.fetchrow.side_effect = [
        {
            "code": "2339-0",
            "display": "Glucose [Mass/volume] in Blood",
            "active": True
        },
        None, None, None  # Other systems
    ]
    
    result = await terminology_tools.validate_code({
        "system": "http://loinc.org",
        "code": "2339-0"
    })
    
    assert result["result"] is True
    assert result["display"] == "Glucose [Mass/volume] in Blood"


@pytest.mark.asyncio
async def test_validate_code_invalid(setup_db_pool):
    """Test validation of invalid code."""
    mock_conn = setup_db_pool
    
    # Code not found in any system
    mock_conn.fetchrow.return_value = None
    
    result = await terminology_tools.validate_code({
        "system": "http://loinc.org",
        "code": "INVALID"
    })
    
    assert result["result"] is False
    assert "not found" in result["message"].lower()


@pytest.mark.asyncio
async def test_validate_code_with_display_mismatch(setup_db_pool):
    """Test validation with incorrect display text."""
    mock_conn = setup_db_pool
    
    mock_conn.fetchrow.side_effect = [
        {
            "code": "2339-0",
            "display": "Glucose [Mass/volume] in Blood",
            "active": True
        },
        None, None, None
    ]
    
    result = await terminology_tools.validate_code({
        "system": "http://loinc.org",
        "code": "2339-0",
        "display": "Wrong Display Text"
    })
    
    assert result["result"] is False
    assert "does not match" in result["message"].lower()


# ============================================================================
# Concept Hierarchy Tests
# ============================================================================

@pytest.mark.asyncio
async def test_get_concept_ancestors(setup_db_pool):
    """Test getting concept ancestors (SNOMED)."""
    mock_conn = setup_db_pool
    
    mock_conn.fetch.return_value = [
        {
            "concept_code": "362969004",
            "concept_display": "Disorder of glucose metabolism",
            "relationship_type": "is-a",
            "depth": 1
        },
        {
            "concept_code": "64572001",
            "concept_display": "Disease",
            "relationship_type": "is-a",
            "depth": 2
        }
    ]
    
    result = await terminology_tools.get_concept_hierarchy({
        "system": "http://snomed.info/sct",
        "code": "73211009",
        "direction": "ancestors",
        "maxDepth": 3
    })
    
    assert result["concept"]["code"] == "73211009"
    assert len(result["relations"]) == 2
    assert result["relations"][0]["code"] == "362969004"
    assert result["relations"][0]["depth"] == 1


@pytest.mark.asyncio
async def test_get_concept_descendants(setup_db_pool):
    """Test getting concept descendants (SNOMED)."""
    mock_conn = setup_db_pool
    
    mock_conn.fetch.return_value = [
        {
            "concept_code": "44054006",
            "concept_display": "Type 2 diabetes mellitus",
            "relationship_type": "is-a",
            "depth": 1
        },
        {
            "concept_code": "46635009",
            "concept_display": "Type 1 diabetes mellitus",
            "relationship_type": "is-a",
            "depth": 1
        }
    ]
    
    result = await terminology_tools.get_concept_hierarchy({
        "system": "http://snomed.info/sct",
        "code": "73211009",
        "direction": "descendants",
        "maxDepth": 2
    })
    
    assert len(result["relations"]) == 2


# ============================================================================
# Expand ValueSet Tests
# ============================================================================

@pytest.mark.asyncio
async def test_expand_valueset(setup_db_pool):
    """Test ValueSet expansion."""
    mock_conn = setup_db_pool
    
    # Mock ValueSet
    mock_conn.fetchrow.return_value = {
        "id": 1,
        "url": "http://example.org/ValueSet/diabetes",
        "name": "Diabetes Codes",
        "version": "1.0.0",
        "status": "active"
    }
    
    # Mock codes in ValueSet
    mock_conn.fetch.return_value = [
        {
            "system": "http://snomed.info/sct",
            "code": "73211009",
            "display": "Diabetes mellitus"
        },
        {
            "system": "http://snomed.info/sct",
            "code": "44054006",
            "display": "Type 2 diabetes mellitus"
        }
    ]
    
    mock_conn.fetchval.return_value = 2
    
    result = await terminology_tools.expand_valueset({
        "url": "http://example.org/ValueSet/diabetes",
        "count": 50
    })
    
    assert "expansion" in result
    assert len(result["expansion"]["contains"]) == 2
    assert result["expansion"]["total"] == 2


# ============================================================================
# Translate Code Tests
# ============================================================================

@pytest.mark.asyncio
async def test_translate_code(setup_db_pool):
    """Test code translation between systems."""
    mock_conn = setup_db_pool
    
    mock_conn.fetch.return_value = [
        {
            "target_code": "E11.9",
            "target_display": "Type 2 diabetes mellitus without complications",
            "equivalence": "equivalent"
        },
        {
            "target_code": "E11.65",
            "target_display": "Type 2 diabetes mellitus with hyperglycemia",
            "equivalence": "narrower"
        }
    ]
    
    result = await terminology_tools.translate_code({
        "code": "44054006",
        "system": "http://snomed.info/sct",
        "targetSystem": "http://hl7.org/fhir/sid/icd-10-cm"
    })
    
    assert len(result["matches"]) == 2
    assert result["matches"][0]["equivalence"] == "equivalent"
    assert result["matches"][0]["concept"]["code"] == "E11.9"


# ============================================================================
# Statistics Tests
# ============================================================================

@pytest.mark.asyncio
async def test_get_terminology_statistics(setup_db_pool):
    """Test getting terminology statistics."""
    mock_conn = setup_db_pool
    
    # Mock system stats
    mock_conn.fetch.side_effect = [
        # SNOMED stats
        [{
            "total_concepts": 352483,
            "active_concepts": 349821,
            "version": "US Edition 20240901",
            "effective_date": "20240901"
        }],
        # LOINC stats
        [{
            "total_codes": 95000,
            "version": "2.76"
        }],
        # ICD-10 stats
        [{
            "total_codes": 72185,
            "version": "2024"
        }],
        # FHIR stats
        [
            {
                "url": "http://example.org/CodeSystem/custom",
                "name": "Custom Codes",
                "total_codes": 100
            }
        ]
    ]
    
    result = await terminology_tools.get_terminology_statistics({})
    
    assert "timestamp" in result
    assert "systems" in result
    assert len(result["systems"]) >= 3  # At least SNOMED, LOINC, ICD-10


# ============================================================================
# Error Handling Tests
# ============================================================================

@pytest.mark.asyncio
async def test_database_connection_error():
    """Test handling of database connection errors."""
    with patch.object(terminology_tools.TerminologyDatabase, 'get_pool', 
                     side_effect=Exception("Connection failed")):
        with pytest.raises(Exception, match="Connection failed"):
            await terminology_tools.search_terminology({
                "query": "test"
            })


@pytest.mark.asyncio
async def test_invalid_system_uri(setup_db_pool):
    """Test handling of invalid system URI."""
    mock_conn = setup_db_pool
    mock_conn.fetchrow.return_value = None
    
    with pytest.raises(Exception, match="not found"):
        await terminology_tools.lookup_code({
            "system": "http://invalid.system/uri",
            "code": "12345"
        })


# ============================================================================
# Integration Test (requires actual database)
# ============================================================================

@pytest.mark.integration
@pytest.mark.skipif(
    not pytest.config.getoption("--run-integration"),
    reason="Requires --run-integration flag and running database"
)
async def test_real_database_integration():
    """
    Integration test with actual database.
    
    Run with: pytest tests/test_terminology_tools_integration.py --run-integration
    Requires: PostgreSQL on localhost:5433 with data loaded
    """
    import os
    os.environ["TERMINOLOGY_DB_HOST"] = "localhost"
    os.environ["TERMINOLOGY_DB_PORT"] = "5433"
    
    # Search for diabetes
    result = await terminology_tools.search_terminology({
        "query": "diabetes",
        "limit": 5
    })
    
    assert "results" in result
    assert len(result["results"]) > 0
    
    # Get stats
    stats = await terminology_tools.get_terminology_statistics({})
    assert "systems" in stats
    assert len(stats["systems"]) > 0


def pytest_addoption(parser):
    """Add custom pytest option for integration tests."""
    parser.addoption(
        "--run-integration",
        action="store_true",
        default=False,
        help="Run integration tests that require database"
    )
