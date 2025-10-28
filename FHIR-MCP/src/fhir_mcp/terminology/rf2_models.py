"""
RF2 (Release Format 2) Data Models for SNOMED CT Ingestion.

RF2 is the standard format for SNOMED CT International Edition.
This module provides proper models for parsing and validating RF2 files.

References:
- SNOMED CT RF2 Specification: https://confluence.ihtsdotools.org/display/DOCRELFMT
- File naming: sct2_<ComponentType>_<ContentSubType>_<ContentType>_<CountryNamespace>_<VersionDate>
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional, List, Dict, Any
import csv
from loguru import logger


class RF2FileType(Enum):
    """RF2 file types based on SNOMED CT specification."""
    CONCEPT = "Concept"
    DESCRIPTION = "Description"
    RELATIONSHIP = "Relationship"
    STATED_RELATIONSHIP = "StatedRelationship"
    TEXT_DEFINITION = "TextDefinition"
    LANGUAGE_REFSET = "Language"
    SIMPLE_REFSET = "SimpleRefset"
    ASSOCIATION_REFSET = "AssociationRefset"
    ATTRIBUTE_VALUE_REFSET = "AttributeValueRefset"
    SIMPLE_MAP_REFSET = "SimpleMapRefset"
    COMPLEX_MAP_REFSET = "ComplexMapRefset"
    EXTENDED_MAP_REFSET = "ExtendedMapRefset"


class RF2ContentType(Enum):
    """RF2 content types (Snapshot, Delta, Full)."""
    SNAPSHOT = "Snapshot"
    DELTA = "Delta"
    FULL = "Full"


@dataclass
class RF2Concept:
    """
    SNOMED CT Concept file model.
    File: sct2_Concept_<ContentType>_<Country>_<Date>.txt
    """
    id: int
    effectiveTime: str  # YYYYMMDD format
    active: bool
    moduleId: int
    definitionStatusId: int
    
    @classmethod
    def from_row(cls, row: Dict[str, str]) -> 'RF2Concept':
        """Parse from RF2 TSV row."""
        return cls(
            id=int(row['id']),
            effectiveTime=row['effectiveTime'],
            active=row['active'] == '1',
            moduleId=int(row['moduleId']),
            definitionStatusId=int(row['definitionStatusId'])
        )
    
    def to_db_tuple(self) -> tuple:
        """Convert to database insert tuple."""
        return (
            self.id,
            self.effectiveTime,
            self.active,
            self.moduleId,
            self.definitionStatusId
        )


@dataclass
class RF2Description:
    """
    SNOMED CT Description file model.
    File: sct2_Description_<ContentType>_<Country>_<Date>.txt
    
    Description types:
    - 900000000000003001: Fully Specified Name (FSN)
    - 900000000000013009: Synonym
    - 900000000000550004: Definition
    """
    id: int
    effectiveTime: str
    active: bool
    moduleId: int
    conceptId: int
    languageCode: str  # e.g., "en"
    typeId: int
    term: str
    caseSignificanceId: int
    
    @classmethod
    def from_row(cls, row: Dict[str, str]) -> 'RF2Description':
        """Parse from RF2 TSV row."""
        return cls(
            id=int(row['id']),
            effectiveTime=row['effectiveTime'],
            active=row['active'] == '1',
            moduleId=int(row['moduleId']),
            conceptId=int(row['conceptId']),
            languageCode=row['languageCode'],
            typeId=int(row['typeId']),
            term=row['term'],
            caseSignificanceId=int(row['caseSignificanceId'])
        )
    
    def to_db_tuple(self) -> tuple:
        """Convert to database insert tuple."""
        return (
            self.id,
            self.effectiveTime,
            self.active,
            self.moduleId,
            self.conceptId,
            self.languageCode,
            self.typeId,
            self.term,
            self.caseSignificanceId
        )
    
    @property
    def is_fsn(self) -> bool:
        """Check if this is a Fully Specified Name."""
        return self.typeId == 900000000000003001
    
    @property
    def is_synonym(self) -> bool:
        """Check if this is a Synonym."""
        return self.typeId == 900000000000013009


@dataclass
class RF2Relationship:
    """
    SNOMED CT Relationship file model.
    File: sct2_Relationship_<ContentType>_<Country>_<Date>.txt
    
    Relationship types:
    - 116680003: Is a (parent-child)
    - Many others for semantic relationships
    """
    id: int
    effectiveTime: str
    active: bool
    moduleId: int
    sourceId: int
    destinationId: int
    relationshipGroup: int
    typeId: int
    characteristicTypeId: int
    modifierId: int
    
    @classmethod
    def from_row(cls, row: Dict[str, str]) -> 'RF2Relationship':
        """Parse from RF2 TSV row."""
        return cls(
            id=int(row['id']),
            effectiveTime=row['effectiveTime'],
            active=row['active'] == '1',
            moduleId=int(row['moduleId']),
            sourceId=int(row['sourceId']),
            destinationId=int(row['destinationId']),
            relationshipGroup=int(row['relationshipGroup']),
            typeId=int(row['typeId']),
            characteristicTypeId=int(row['characteristicTypeId']),
            modifierId=int(row['modifierId'])
        )
    
    def to_db_tuple(self) -> tuple:
        """Convert to database insert tuple."""
        return (
            self.id,
            self.effectiveTime,
            self.active,
            self.moduleId,
            self.sourceId,
            self.destinationId,
            self.relationshipGroup,
            self.typeId,
            self.characteristicTypeId,
            self.modifierId
        )
    
    @property
    def is_isa_relationship(self) -> bool:
        """Check if this is an 'Is a' (parent-child) relationship."""
        return self.typeId == 116680003


@dataclass
class RF2LanguageRefset:
    """
    SNOMED CT Language Reference Set.
    File: der2_cRefset_Language<Dialect>_<ContentType>_<Country>_<Date>.txt
    
    Maps descriptions to acceptability (preferred/acceptable).
    """
    id: str
    effectiveTime: str
    active: bool
    moduleId: int
    refsetId: int
    referencedComponentId: int  # description ID
    acceptabilityId: int  # 900000000000548007=Preferred, 900000000000549004=Acceptable
    
    @classmethod
    def from_row(cls, row: Dict[str, str]) -> 'RF2LanguageRefset':
        """Parse from RF2 TSV row."""
        return cls(
            id=row['id'],
            effectiveTime=row['effectiveTime'],
            active=row['active'] == '1',
            moduleId=int(row['moduleId']),
            refsetId=int(row['refsetId']),
            referencedComponentId=int(row['referencedComponentId']),
            acceptabilityId=int(row['acceptabilityId'])
        )
    
    @property
    def is_preferred(self) -> bool:
        """Check if this is a preferred term."""
        return self.acceptabilityId == 900000000000548007


class RF2FileReader:
    """
    RF2 file reader with proper validation and parsing.
    Handles all RF2 file types and content types.
    """
    
    def __init__(self, release_path: Path):
        """
        Initialize RF2 reader.
        
        Args:
            release_path: Path to RF2 release directory
                         (e.g., SnomedCT_InternationalRF2_PRODUCTION_20230901T120000Z)
        """
        self.release_path = Path(release_path)
        self.snapshot_path = self.release_path / "Snapshot"
        self.delta_path = self.release_path / "Delta"
        self.full_path = self.release_path / "Full"
        
        if not self.release_path.exists():
            raise ValueError(f"RF2 release path not found: {release_path}")
    
    def find_file(self, file_type: RF2FileType, content_type: RF2ContentType = RF2ContentType.SNAPSHOT) -> Optional[Path]:
        """
        Find RF2 file by type and content type.
        
        Args:
            file_type: Type of RF2 file (Concept, Description, etc.)
            content_type: Content type (Snapshot, Delta, Full)
        
        Returns:
            Path to file if found, None otherwise
        """
        base_path = {
            RF2ContentType.SNAPSHOT: self.snapshot_path,
            RF2ContentType.DELTA: self.delta_path,
            RF2ContentType.FULL: self.full_path
        }[content_type]
        
        # RF2 filename pattern: sct2_<Type>_<ContentType>_*.txt
        pattern = f"**/sct2_{file_type.value}_{content_type.value}_*.txt"
        files = list(base_path.glob(pattern))
        
        if files:
            return files[0]
        
        # Try alternative patterns for reference sets
        if "Refset" in file_type.value or file_type == RF2FileType.LANGUAGE_REFSET:
            pattern = f"**/der2_*{file_type.value}*{content_type.value}_*.txt"
            files = list(base_path.glob(pattern))
            if files:
                return files[0]
        
        logger.warning(f"RF2 file not found: {file_type.value} ({content_type.value})")
        return None
    
    def read_concepts(self, content_type: RF2ContentType = RF2ContentType.SNAPSHOT) -> List[RF2Concept]:
        """Read and parse concept file."""
        file_path = self.find_file(RF2FileType.CONCEPT, content_type)
        if not file_path:
            raise FileNotFoundError(f"Concept file not found")
        
        concepts = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter='\t')
            for row in reader:
                concepts.append(RF2Concept.from_row(row))
        
        logger.info(f"Read {len(concepts)} concepts from {file_path.name}")
        return concepts
    
    def read_descriptions(self, content_type: RF2ContentType = RF2ContentType.SNAPSHOT) -> List[RF2Description]:
        """Read and parse description file."""
        file_path = self.find_file(RF2FileType.DESCRIPTION, content_type)
        if not file_path:
            raise FileNotFoundError(f"Description file not found")
        
        descriptions = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter='\t')
            for row in reader:
                descriptions.append(RF2Description.from_row(row))
        
        logger.info(f"Read {len(descriptions)} descriptions from {file_path.name}")
        return descriptions
    
    def read_relationships(self, content_type: RF2ContentType = RF2ContentType.SNAPSHOT) -> List[RF2Relationship]:
        """Read and parse relationship file."""
        file_path = self.find_file(RF2FileType.RELATIONSHIP, content_type)
        if not file_path:
            raise FileNotFoundError(f"Relationship file not found")
        
        relationships = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter='\t')
            for row in reader:
                relationships.append(RF2Relationship.from_row(row))
        
        logger.info(f"Read {len(relationships)} relationships from {file_path.name}")
        return relationships
    
    def read_language_refset(self, dialect: str = "en", content_type: RF2ContentType = RF2ContentType.SNAPSHOT) -> List[RF2LanguageRefset]:
        """Read and parse language reference set."""
        # Try US English first, then GB English
        patterns = [
            f"**/der2_cRefset_Language{dialect}-US*{content_type.value}_*.txt",
            f"**/der2_cRefset_Language{dialect}-GB*{content_type.value}_*.txt",
            f"**/der2_cRefset_Language*{content_type.value}_*.txt"
        ]
        
        file_path = None
        base_path = {
            RF2ContentType.SNAPSHOT: self.snapshot_path,
            RF2ContentType.DELTA: self.delta_path,
            RF2ContentType.FULL: self.full_path
        }[content_type]
        
        for pattern in patterns:
            files = list(base_path.glob(pattern))
            if files:
                file_path = files[0]
                break
        
        if not file_path:
            logger.warning(f"Language refset not found for dialect: {dialect}")
            return []
        
        refsets = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter='\t')
            for row in reader:
                refsets.append(RF2LanguageRefset.from_row(row))
        
        logger.info(f"Read {len(refsets)} language refset entries from {file_path.name}")
        return refsets
    
    def validate_release(self) -> Dict[str, Any]:
        """
        Validate RF2 release structure and files.
        
        Returns:
            Dictionary with validation results
        """
        results = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "files_found": {}
        }
        
        # Check directory structure
        for content_type in [RF2ContentType.SNAPSHOT, RF2ContentType.DELTA, RF2ContentType.FULL]:
            path = {
                RF2ContentType.SNAPSHOT: self.snapshot_path,
                RF2ContentType.DELTA: self.delta_path,
                RF2ContentType.FULL: self.full_path
            }[content_type]
            
            if not path.exists():
                results["warnings"].append(f"Missing {content_type.value} directory")
        
        # Check for required files in Snapshot
        required_files = [
            RF2FileType.CONCEPT,
            RF2FileType.DESCRIPTION,
            RF2FileType.RELATIONSHIP
        ]
        
        for file_type in required_files:
            file_path = self.find_file(file_type, RF2ContentType.SNAPSHOT)
            if file_path:
                results["files_found"][file_type.value] = str(file_path)
            else:
                results["errors"].append(f"Missing required file: {file_type.value}")
                results["valid"] = False
        
        return results
