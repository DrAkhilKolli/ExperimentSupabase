#!/usr/bin/env python3
"""
Quick verification script for MCP Terminology Tools integration.

This script tests that:
1. Terminology tools are properly registered in MCP server
2. Database connection can be established
3. Basic operations work correctly

Usage:
    python scripts/verify_terminology_tools.py
"""

import asyncio
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fhir_mcp.tools import terminology_tools
from fhir_mcp.tools import build_tool_registry
from loguru import logger


async def verify_tool_registration():
    """Verify that terminology tools are registered in the MCP registry."""
    print("\n" + "="*70)
    print("STEP 1: Verify Tool Registration")
    print("="*70)
    
    registry = build_tool_registry()
    
    expected_tools = [
        "searchLocalTerminology",
        "lookupLocalCode",
        "validateLocalCode",
        "getConceptHierarchy",
        "expandLocalValueSet",
        "translateLocalCode",
        "getTerminologyStatistics",
    ]
    
    print(f"\nChecking for {len(expected_tools)} terminology tools...")
    
    all_found = True
    for tool_name in expected_tools:
        if tool_name in registry:
            print(f"  ✓ {tool_name} - REGISTERED")
        else:
            print(f"  ✗ {tool_name} - NOT FOUND")
            all_found = False
    
    if all_found:
        print("\n✅ All terminology tools are properly registered!")
        return True
    else:
        print("\n❌ Some terminology tools are missing from registry!")
        return False


async def verify_database_connection():
    """Verify database connection can be established."""
    print("\n" + "="*70)
    print("STEP 2: Verify Database Connection")
    print("="*70)
    
    # Get connection parameters
    db_host = os.getenv("TERMINOLOGY_DB_HOST", "localhost")
    db_port = os.getenv("TERMINOLOGY_DB_PORT", "5433")
    db_user = os.getenv("TERMINOLOGY_DB_USER", "terminology")
    db_name = os.getenv("TERMINOLOGY_DB_NAME", "terminology")
    
    print(f"\nConnection parameters:")
    print(f"  Host: {db_host}")
    print(f"  Port: {db_port}")
    print(f"  User: {db_user}")
    print(f"  Database: {db_name}")
    
    try:
        pool = await terminology_tools.TerminologyDatabase.get_pool()
        print("\n✅ Database connection pool created successfully!")
        
        # Test a simple query
        async with pool.acquire() as conn:
            result = await conn.fetchval("SELECT 1")
            if result == 1:
                print("✅ Test query executed successfully!")
                return True
            else:
                print("❌ Test query returned unexpected result!")
                return False
                
    except Exception as e:
        print(f"\n❌ Database connection failed: {e}")
        print("\nTroubleshooting:")
        print("  1. Ensure PostgreSQL container is running:")
        print("     docker ps | grep postgres-terminology")
        print("  2. Check if port 5433 is accessible:")
        print("     nc -zv localhost 5433")
        print("  3. Verify credentials in environment variables")
        return False


async def verify_basic_operations():
    """Test basic terminology operations."""
    print("\n" + "="*70)
    print("STEP 3: Verify Basic Operations")
    print("="*70)
    
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Get Statistics
    print("\nTest 1: Get Terminology Statistics")
    tests_total += 1
    try:
        result = await terminology_tools.get_terminology_statistics({})
        if "systems" in result and "timestamp" in result:
            print(f"  ✓ Statistics retrieved successfully")
            print(f"  Found {len(result['systems'])} terminology systems:")
            for system in result['systems'][:3]:  # Show first 3
                print(f"    - {system['name']}: {system['totalCodes']} codes")
            tests_passed += 1
        else:
            print("  ✗ Invalid statistics format")
    except Exception as e:
        print(f"  ✗ Failed: {e}")
    
    # Test 2: Search (if data loaded)
    print("\nTest 2: Search Terminology")
    tests_total += 1
    try:
        result = await terminology_tools.search_terminology({
            "query": "diabetes",
            "limit": 5
        })
        if "results" in result:
            print(f"  ✓ Search executed successfully")
            print(f"  Found {result['total']} results, showing {len(result['results'])}")
            if len(result['results']) > 0:
                first = result['results'][0]
                print(f"  First result: {first['code']} - {first['display']}")
            tests_passed += 1
        else:
            print("  ✗ Invalid search result format")
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        print("  Note: This may be expected if no data is loaded yet")
    
    # Test 3: Validate Code (if data loaded)
    print("\nTest 3: Validate Code")
    tests_total += 1
    try:
        # Try to validate a common SNOMED code
        result = await terminology_tools.validate_code({
            "system": "http://snomed.info/sct",
            "code": "73211009"  # Diabetes mellitus
        })
        if "result" in result:
            print(f"  ✓ Validation executed successfully")
            print(f"  Code valid: {result['result']}")
            if result['result']:
                print(f"  Display: {result.get('display', 'N/A')}")
            tests_passed += 1
        else:
            print("  ✗ Invalid validation result format")
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        print("  Note: This may be expected if SNOMED data is not loaded yet")
    
    print(f"\n{'='*70}")
    print(f"Tests Passed: {tests_passed}/{tests_total}")
    print("="*70)
    
    return tests_passed == tests_total


async def main():
    """Run all verification checks."""
    print("\n" + "="*70)
    print("MCP TERMINOLOGY TOOLS VERIFICATION")
    print("="*70)
    
    results = []
    
    # Step 1: Tool registration
    results.append(await verify_tool_registration())
    
    # Step 2: Database connection
    results.append(await verify_database_connection())
    
    # Step 3: Basic operations (only if connection works)
    if results[-1]:
        results.append(await verify_basic_operations())
    else:
        print("\n⚠️  Skipping operation tests due to connection failure")
        results.append(False)
    
    # Summary
    print("\n" + "="*70)
    print("VERIFICATION SUMMARY")
    print("="*70)
    
    checks = [
        "Tool Registration",
        "Database Connection",
        "Basic Operations"
    ]
    
    for i, (check, result) in enumerate(zip(checks, results), 1):
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{i}. {check}: {status}")
    
    all_passed = all(results)
    
    print("\n" + "="*70)
    if all_passed:
        print("✅ ALL CHECKS PASSED!")
        print("\nYour MCP terminology tools are ready to use!")
        print("\nNext steps:")
        print("  1. Load terminology data (see TERMINOLOGY_QUICK_START.md)")
        print("  2. Test with MCP client (Claude Desktop, VSCode, etc.)")
        print("  3. Review integration guide (TERMINOLOGY_MCP_INTEGRATION_GUIDE.md)")
    else:
        print("❌ SOME CHECKS FAILED")
        print("\nTroubleshooting:")
        if not results[0]:
            print("  - Tool registration failed: Check tools/__init__.py")
        if not results[1]:
            print("  - Database connection failed: Check docker-compose and environment variables")
        if not results[2]:
            print("  - Operations failed: Check database schema and data")
        print("\nRefer to TERMINOLOGY_QUICK_START.md for setup instructions")
    print("="*70 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
