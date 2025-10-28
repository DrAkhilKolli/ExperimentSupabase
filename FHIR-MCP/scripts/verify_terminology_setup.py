#!/usr/bin/env python3
"""
Terminology Setup Verification Script
=====================================
Verifies that all files and directories are in place for terminology service setup.

Usage:
    python scripts/verify_terminology_setup.py
"""

import sys
from pathlib import Path
from typing import List, Tuple

# Color codes
GREEN = '\033[0;32m'
RED = '\033[0;31m'
YELLOW = '\033[1;33m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color

def print_header(text: str):
    print(f"\n{BLUE}{'=' * 80}{NC}")
    print(f"{BLUE}{text}{NC}")
    print(f"{BLUE}{'=' * 80}{NC}\n")

def print_success(text: str):
    print(f"{GREEN}✓{NC} {text}")

def print_error(text: str):
    print(f"{RED}✗{NC} {text}")

def print_warning(text: str):
    print(f"{YELLOW}⚠{NC} {text}")

def print_info(text: str):
    print(f"{BLUE}ℹ{NC} {text}")

def check_file_exists(file_path: Path, description: str) -> bool:
    """Check if a file exists."""
    if file_path.exists():
        print_success(f"{description}: {file_path}")
        return True
    else:
        print_error(f"{description} NOT FOUND: {file_path}")
        return False

def check_directory_exists(dir_path: Path, description: str) -> bool:
    """Check if a directory exists."""
    if dir_path.exists() and dir_path.is_dir():
        print_success(f"{description}: {dir_path}")
        return True
    else:
        print_error(f"{description} NOT FOUND: {dir_path}")
        return False

def check_python_modules() -> Tuple[int, int]:
    """Check if Python modules are present."""
    print_header("Python Modules")
    
    passed = 0
    total = 0
    
    project_root = Path(__file__).parent.parent
    
    # Check __init__.py
    total += 1
    if check_file_exists(
        project_root / "src/fhir_mcp/terminology/__init__.py",
        "Package initialization"
    ):
        passed += 1
    
    # Check rf2_models.py
    total += 1
    rf2_file = project_root / "src/fhir_mcp/terminology/rf2_models.py"
    if check_file_exists(rf2_file, "RF2 models"):
        passed += 1
        # Check file size (should be ~450+ lines)
        try:
            lines = len(rf2_file.read_text().splitlines())
            print_info(f"  Contains {lines} lines")
            if lines < 400:
                print_warning(f"  File seems incomplete (expected 450+ lines)")
        except:
            pass
    
    # Check ingestion_manager.py
    total += 1
    ingestion_file = project_root / "src/fhir_mcp/terminology/ingestion_manager.py"
    if check_file_exists(ingestion_file, "Ingestion manager"):
        passed += 1
        # Check file size (should be ~870+ lines)
        try:
            lines = len(ingestion_file.read_text().splitlines())
            print_info(f"  Contains {lines} lines")
            if lines < 800:
                print_warning(f"  File seems incomplete (expected 870+ lines)")
        except:
            pass
    
    return passed, total

def check_database_schema() -> Tuple[int, int]:
    """Check if database schema file exists."""
    print_header("Database Schema")
    
    passed = 0
    total = 1
    
    project_root = Path(__file__).parent.parent
    schema_file = project_root / "terminology/init-scripts/001_create_schemas.sql"
    
    if check_file_exists(schema_file, "Database schema"):
        passed += 1
        # Check file size (should be ~450+ lines)
        try:
            content = schema_file.read_text()
            lines = len(content.splitlines())
            print_info(f"  Contains {lines} lines")
            
            if lines < 400:
                print_warning(f"  File seems incomplete (expected 450+ lines)")
            
            # Check for key tables
            tables = [
                "snomed_concepts", "snomed_descriptions", "snomed_relationships",
                "loinc_codes", "icd10_codes", "cpt_codes",
                "fhir_code_systems", "fhir_value_sets", "fhir_concept_maps"
            ]
            
            missing_tables = [t for t in tables if t not in content]
            if missing_tables:
                print_warning(f"  Missing tables: {', '.join(missing_tables)}")
            else:
                print_success(f"  All {len(tables)} core tables defined")
            
            # Check for functions
            functions = [
                "search_all_terminologies",
                "get_concept_ancestors",
                "get_concept_descendants"
            ]
            
            missing_functions = [f for f in functions if f not in content]
            if missing_functions:
                print_warning(f"  Missing functions: {', '.join(missing_functions)}")
            else:
                print_success(f"  All {len(functions)} functions defined")
            
        except Exception as e:
            print_warning(f"  Could not analyze file: {e}")
    
    return passed, total

def check_scripts() -> Tuple[int, int]:
    """Check if scripts exist and are executable."""
    print_header("Scripts")
    
    passed = 0
    total = 0
    
    project_root = Path(__file__).parent.parent
    
    scripts = [
        ("Setup script", "scripts/setup_terminology_service.sh"),
        ("Ingestion script", "scripts/ingest_terminology_data.py"),
        ("Test script", "scripts/test_terminology_ingestion.py"),
    ]
    
    for description, script_path in scripts:
        total += 1
        full_path = project_root / script_path
        if check_file_exists(full_path, description):
            passed += 1
            # Check if executable
            if full_path.stat().st_mode & 0o111:
                print_info(f"  Executable: Yes")
            else:
                print_warning(f"  Not executable. Run: chmod +x {full_path}")
    
    return passed, total

def check_docker_config() -> Tuple[int, int]:
    """Check Docker Compose configuration."""
    print_header("Docker Configuration")
    
    passed = 0
    total = 1
    
    project_root = Path(__file__).parent.parent
    compose_file = project_root / "docker-compose.yml"
    
    if check_file_exists(compose_file, "Docker Compose file"):
        passed += 1
        # Check for postgres-terminology service
        try:
            content = compose_file.read_text()
            if "postgres-terminology" in content:
                print_success("  postgres-terminology service defined")
            else:
                print_error("  postgres-terminology service NOT FOUND")
                print_info("  Run: ./scripts/setup_terminology_service.sh")
            
            if "terminology-data" in content:
                print_success("  terminology-data volume defined")
            else:
                print_warning("  terminology-data volume not found")
            
        except Exception as e:
            print_warning(f"  Could not analyze file: {e}")
    
    return passed, total

def check_directories() -> Tuple[int, int]:
    """Check if directories are created."""
    print_header("Directories")
    
    passed = 0
    total = 0
    
    project_root = Path(__file__).parent.parent
    
    directories = [
        ("Init scripts directory", "terminology/init-scripts"),
        ("Data directory", "terminology-data"),
        ("SNOMED data directory", "terminology-data/snomed"),
        ("LOINC data directory", "terminology-data/loinc"),
        ("ICD-10 data directory", "terminology-data/icd10"),
        ("FHIR data directory", "terminology-data/fhir"),
    ]
    
    for description, dir_path in directories:
        total += 1
        full_path = project_root / dir_path
        if check_directory_exists(full_path, description):
            passed += 1
            # Check if directory has files
            try:
                file_count = sum(1 for _ in full_path.rglob('*') if _.is_file())
                if file_count > 0:
                    print_info(f"  Contains {file_count} file(s)")
                elif "data" in description.lower():
                    print_warning(f"  Empty - download data files")
            except:
                pass
    
    return passed, total

def check_documentation() -> Tuple[int, int]:
    """Check if documentation files exist."""
    print_header("Documentation")
    
    passed = 0
    total = 0
    
    project_root = Path(__file__).parent.parent
    
    docs = [
        ("Quick Start Guide", "TERMINOLOGY_QUICK_START.md"),
        ("Download Guide", "TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md"),
        ("Complete Solution", "COMPLETE_TERMINOLOGY_SOLUTION.md"),
        ("Ingestion Guide", "INGESTION_SCRIPTS_GUIDE.md"),
        ("Quick Reference", "TERMINOLOGY_QUICK_REFERENCE.md"),
        ("Setup Complete", "TERMINOLOGY_SETUP_COMPLETE.md"),
    ]
    
    for description, doc_path in docs:
        total += 1
        full_path = project_root / doc_path
        if check_file_exists(full_path, description):
            passed += 1
    
    return passed, total

def check_python_dependencies() -> Tuple[int, int]:
    """Check if required Python packages are installed."""
    print_header("Python Dependencies")
    
    passed = 0
    total = 0
    
    dependencies = [
        ("asyncpg", "asyncpg"),
        ("loguru", "loguru"),
    ]
    
    for description, package_name in dependencies:
        total += 1
        try:
            __import__(package_name)
            print_success(f"{description} is installed")
            passed += 1
        except ImportError:
            print_error(f"{description} NOT installed")
            print_info(f"  Install with: pip install {package_name}")
    
    return passed, total

def check_docker_available() -> Tuple[int, int]:
    """Check if Docker is available."""
    print_header("Docker Availability")
    
    import subprocess
    
    passed = 0
    total = 2
    
    # Check Docker
    try:
        result = subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print_success(f"Docker is installed: {result.stdout.strip()}")
            passed += 1
        else:
            print_error("Docker is not working properly")
    except Exception as e:
        print_error(f"Docker is not available: {e}")
    
    # Check Docker Compose
    try:
        # Try docker compose (new)
        result = subprocess.run(
            ["docker", "compose", "version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print_success(f"Docker Compose is installed: {result.stdout.strip()}")
            passed += 1
        else:
            # Try docker-compose (old)
            result = subprocess.run(
                ["docker-compose", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                print_success(f"Docker Compose is installed: {result.stdout.strip()}")
                passed += 1
            else:
                print_error("Docker Compose is not working properly")
    except Exception as e:
        print_error(f"Docker Compose is not available: {e}")
    
    return passed, total

def main():
    """Main verification function."""
    print_header("Terminology Service Setup Verification")
    
    results = []
    
    # Run all checks
    results.append(("Python Modules", *check_python_modules()))
    results.append(("Database Schema", *check_database_schema()))
    results.append(("Scripts", *check_scripts()))
    results.append(("Docker Config", *check_docker_config()))
    results.append(("Directories", *check_directories()))
    results.append(("Documentation", *check_documentation()))
    results.append(("Python Dependencies", *check_python_dependencies()))
    results.append(("Docker", *check_docker_available()))
    
    # Print summary
    print_header("Summary")
    
    total_passed = 0
    total_checks = 0
    
    for category, passed, total in results:
        total_passed += passed
        total_checks += total
        
        if passed == total:
            print_success(f"{category}: {passed}/{total}")
        elif passed > 0:
            print_warning(f"{category}: {passed}/{total}")
        else:
            print_error(f"{category}: {passed}/{total}")
    
    print(f"\n{BLUE}{'=' * 80}{NC}")
    
    if total_passed == total_checks:
        print(f"{GREEN}✓ All checks passed! ({total_passed}/{total_checks}){NC}")
        print(f"\n{GREEN}You're ready to start!{NC}")
        print(f"\nNext steps:")
        print(f"  1. Download terminology data (see TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md)")
        print(f"  2. Run: ./scripts/setup_terminology_service.sh")
        print(f"  3. Run: python scripts/ingest_terminology_data.py")
        return 0
    else:
        percentage = (total_passed / total_checks * 100) if total_checks > 0 else 0
        print(f"{YELLOW}⚠ Some checks failed: {total_passed}/{total_checks} ({percentage:.1f}%){NC}")
        print(f"\n{YELLOW}Review the errors above and fix them.{NC}")
        print(f"\nSee: TERMINOLOGY_SETUP_COMPLETE.md for what's expected")
        return 1

if __name__ == "__main__":
    sys.exit(main())
