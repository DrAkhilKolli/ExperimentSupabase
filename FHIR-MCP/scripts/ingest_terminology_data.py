#!/usr/bin/env python3
"""
Terminology Data Ingestion Script
=================================
Ingests terminology data from multiple sources into PostgreSQL.

Supported Formats:
- SNOMED CT (RF2 tab-separated files)
- LOINC (CSV format)
- ICD-10-CM (XML format)
- FHIR CodeSystem/ValueSet/ConceptMap (JSON format)

Usage:
    python scripts/ingest_terminology_data.py [--terminology NAME] [--batch-size N]

Examples:
    # Ingest all terminologies
    python scripts/ingest_terminology_data.py
    
    # Ingest only SNOMED CT
    python scripts/ingest_terminology_data.py --terminology snomed
    
    # Ingest with custom batch size
    python scripts/ingest_terminology_data.py --batch-size 5000
"""

import asyncio
import asyncpg
import argparse
import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.fhir_mcp.terminology.ingestion_manager import TerminologyIngestionManager
from loguru import logger

# =============================================================================
# Configuration
# =============================================================================

# Default data directory
DEFAULT_DATA_DIR = Path(__file__).parent.parent / "terminology-data"

# Database connection parameters
DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "database": "terminology",
    "user": "terminology",
    "password": "changeme123",  # Change this in production!
}

# Terminology data paths (relative to DEFAULT_DATA_DIR)
TERMINOLOGY_PATHS = {
    "snomed": "snomed",
    "loinc": "loinc",
    "icd10": "icd10",
    "cpt": "cpt",
    "fhir": "fhir",
    "rxnorm": "rxnorm",
    "cvx": "cvx",
}

# =============================================================================
# Helper Functions
# =============================================================================

def print_banner():
    """Print welcome banner."""
    print("=" * 80)
    print("  Terminology Data Ingestion")
    print("  Supports: SNOMED CT, LOINC, ICD-10-CM, CPT, FHIR, RxNorm, CVX")
    print("=" * 80)
    print()


def validate_data_directory(data_dir: Path, terminology: Optional[str] = None) -> bool:
    """Validate that data directory exists and has expected structure."""
    if not data_dir.exists():
        logger.error(f"Data directory not found: {data_dir}")
        logger.info(f"Please create directory and add terminology data:")
        logger.info(f"  mkdir -p {data_dir}")
        return False
    
    if terminology:
        # Check specific terminology
        term_path = data_dir / TERMINOLOGY_PATHS.get(terminology, terminology)
        if not term_path.exists():
            logger.warning(f"Terminology directory not found: {term_path}")
            logger.info(f"Create it with: mkdir -p {term_path}")
            return False
    else:
        # Check for any terminology data
        has_data = False
        for term_name, term_path in TERMINOLOGY_PATHS.items():
            full_path = data_dir / term_path
            if full_path.exists() and any(full_path.iterdir()):
                has_data = True
                break
        
        if not has_data:
            logger.warning("No terminology data found in any subdirectory")
            logger.info(f"Please add data to: {data_dir}")
            logger.info("See INGESTION_SCRIPTS_GUIDE.md for download instructions")
            return False
    
    return True


async def test_connection(db_config: dict) -> bool:
    """Test database connection."""
    try:
        conn = await asyncpg.connect(**db_config)
        
        # Verify required tables exist
        table_check = await conn.fetchval("""
            SELECT COUNT(*) 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('snomed_concepts', 'loinc_codes', 'icd10_codes')
        """)
        
        await conn.close()
        
        if table_check < 3:
            logger.error("Required tables not found in database")
            logger.info("Run setup script first: ./scripts/setup_terminology_service.sh")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        logger.info("Ensure terminology database is running:")
        logger.info("  docker-compose up -d postgres-terminology")
        return False


def print_statistics(stats: dict):
    """Print ingestion statistics in a formatted way."""
    print("\n" + "=" * 80)
    print("  Ingestion Statistics")
    print("=" * 80)
    
    for terminology, term_stats in stats.items():
        print(f"\n{terminology.upper()}:")
        if isinstance(term_stats, dict):
            for key, value in term_stats.items():
                if isinstance(value, (int, float)):
                    print(f"  {key:30s}: {value:,}")
                elif isinstance(value, str):
                    print(f"  {key:30s}: {value}")
        else:
            print(f"  {term_stats}")
    
    print("\n" + "=" * 80)


# =============================================================================
# Main Ingestion Function
# =============================================================================

async def ingest_terminology(
    terminology: Optional[str] = None,
    data_dir: Path = DEFAULT_DATA_DIR,
    batch_size: int = 10000,
    db_config: dict = DB_CONFIG,
) -> dict:
    """
    Ingest terminology data into the database.
    
    Args:
        terminology: Specific terminology to ingest (None = all)
        data_dir: Root directory containing terminology data
        batch_size: Number of records to process per batch
        db_config: Database connection configuration
    
    Returns:
        Dictionary of statistics for each terminology
    """
    # Validate data directory
    if not validate_data_directory(data_dir, terminology):
        return {}
    
    # Test database connection
    logger.info("Testing database connection...")
    if not await test_connection(db_config):
        return {}
    
    # Create ingestion manager
    conn = await asyncpg.connect(**db_config)
    manager = TerminologyIngestionManager(conn)
    
    try:
        all_stats = {}
        
        if terminology:
            # Ingest specific terminology
            logger.info(f"Starting ingestion for: {terminology}")
            term_path = data_dir / TERMINOLOGY_PATHS.get(terminology, terminology)
            
            if terminology == "snomed":
                stats = await manager.ingest_snomed_ct(term_path, batch_size)
            elif terminology == "loinc":
                loinc_file = term_path / "Loinc.csv"
                stats = await manager.ingest_loinc(loinc_file, batch_size)
            elif terminology == "icd10":
                icd10_file = next(term_path.glob("icd10cm_tabular_*.xml"), None)
                if icd10_file:
                    stats = await manager.ingest_icd10(icd10_file, batch_size)
                else:
                    logger.error(f"ICD-10-CM XML file not found in {term_path}")
                    stats = {"error": "File not found"}
            elif terminology == "fhir":
                stats = await manager.ingest_fhir_terminology(term_path)
            else:
                logger.error(f"Unknown terminology: {terminology}")
                stats = {"error": "Unknown terminology"}
            
            all_stats[terminology] = stats
        else:
            # Ingest all available terminologies
            logger.info("Starting ingestion for all available terminologies...")
            all_stats = await manager.ingest_all(data_dir, batch_size)
        
        return all_stats
        
    finally:
        await conn.close()


# =============================================================================
# CLI Interface
# =============================================================================

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Ingest terminology data into PostgreSQL",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          # Ingest all available terminologies
  %(prog)s --terminology snomed     # Ingest only SNOMED CT
  %(prog)s --terminology loinc      # Ingest only LOINC
  %(prog)s --batch-size 5000        # Use custom batch size
  %(prog)s --data-dir /path/to/data # Use custom data directory

Supported Terminologies:
  snomed  - SNOMED CT (RF2 format)
  loinc   - LOINC (CSV format)
  icd10   - ICD-10-CM (XML format)
  cpt     - CPT codes
  fhir    - FHIR CodeSystem/ValueSet/ConceptMap (JSON)
  rxnorm  - RxNorm
  cvx     - CVX (vaccine codes)
        """
    )
    
    parser.add_argument(
        "--terminology",
        "-t",
        type=str,
        choices=list(TERMINOLOGY_PATHS.keys()),
        help="Specific terminology to ingest (default: all available)"
    )
    
    parser.add_argument(
        "--data-dir",
        "-d",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help=f"Root directory containing terminology data (default: {DEFAULT_DATA_DIR})"
    )
    
    parser.add_argument(
        "--batch-size",
        "-b",
        type=int,
        default=10000,
        help="Number of records to process per batch (default: 10000)"
    )
    
    parser.add_argument(
        "--db-host",
        type=str,
        default="localhost",
        help="Database host (default: localhost)"
    )
    
    parser.add_argument(
        "--db-port",
        type=int,
        default=5433,
        help="Database port (default: 5433)"
    )
    
    parser.add_argument(
        "--db-name",
        type=str,
        default="terminology",
        help="Database name (default: terminology)"
    )
    
    parser.add_argument(
        "--db-user",
        type=str,
        default="terminology",
        help="Database user (default: terminology)"
    )
    
    parser.add_argument(
        "--db-password",
        type=str,
        default="changeme123",
        help="Database password (default: changeme123)"
    )
    
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    return parser.parse_args()


async def main():
    """Main entry point."""
    # Parse arguments
    args = parse_arguments()
    
    # Configure logging
    if args.verbose:
        logger.remove()
        logger.add(sys.stderr, level="DEBUG")
    
    # Print banner
    print_banner()
    
    # Build database config
    db_config = {
        "host": args.db_host,
        "port": args.db_port,
        "database": args.db_name,
        "user": args.db_user,
        "password": args.db_password,
    }
    
    # Log configuration
    logger.info("Configuration:")
    logger.info(f"  Data directory: {args.data_dir}")
    logger.info(f"  Database: {args.db_host}:{args.db_port}/{args.db_name}")
    logger.info(f"  Batch size: {args.batch_size}")
    if args.terminology:
        logger.info(f"  Terminology: {args.terminology}")
    else:
        logger.info(f"  Terminology: All available")
    print()
    
    # Run ingestion
    stats = await ingest_terminology(
        terminology=args.terminology,
        data_dir=args.data_dir,
        batch_size=args.batch_size,
        db_config=db_config,
    )
    
    # Print statistics
    if stats:
        print_statistics(stats)
        logger.success("Ingestion completed successfully!")
        
        # Suggest next steps
        print("\nNext Steps:")
        print("  1. Verify data: python scripts/test_terminology_ingestion.py")
        print("  2. Refresh search view: docker exec -it postgres-terminology psql \\")
        print("       -U terminology -d terminology -c 'SELECT refresh_terminology_views();'")
        print("  3. Test search: docker exec -it postgres-terminology psql \\")
        print("       -U terminology -d terminology -c \\")
        print("       \"SELECT * FROM search_all_terminologies('diabetes', ARRAY['snomed'], 10);\"")
        
        return 0
    else:
        logger.error("Ingestion failed or no data processed")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
