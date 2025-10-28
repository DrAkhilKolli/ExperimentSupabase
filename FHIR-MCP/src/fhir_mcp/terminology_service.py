"""
Enhanced Terminology Service Client for FHIR-MCP.

This module provides a high-performance client for terminology operations with:
- Intelligent caching
- Batch operations
- Retry logic with exponential backoff
- Performance monitoring
- Async/await support
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import asyncio
import httpx
from loguru import logger
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from .fhir_client import FHIRClient
from .terminology_cache import (
    get_cache_manager,
    CachingStrategy,
    TerminologyCacheManager
)
from .error_handling import FHIROperationError


class EnhancedTerminologyService:
    """
    Enhanced terminology service with caching and batch operations.
    
    Features:
    - Automatic caching with intelligent TTL
    - Batch expansion and validation
    - Performance metrics
    - Retry logic for transient failures
    """
    
    def __init__(
        self,
        fhir_client: FHIRClient,
        cache_manager: Optional[TerminologyCacheManager] = None,
        enable_cache: bool = True
    ):
        """Initialize the terminology service."""
        self.fhir_client = fhir_client
        self.cache_manager = cache_manager
        self.enable_cache = enable_cache
        
        # Performance metrics
        self._metrics = {
            "expand_calls": 0,
            "lookup_calls": 0,
            "validate_calls": 0,
            "translate_calls": 0,
            "batch_calls": 0,
            "total_duration": 0.0,
            "cache_hits": 0,
            "cache_misses": 0
        }
    
    async def _get_cache_manager(self) -> Optional[TerminologyCacheManager]:
        """Get cache manager instance."""
        if not self.enable_cache:
            return None
        
        if self.cache_manager:
            return self.cache_manager
        
        # Initialize default cache manager
        self.cache_manager = await get_cache_manager()
        return self.cache_manager
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((httpx.HTTPError, FHIROperationError))
    )
    async def expand_value_set(
        self,
        url: Optional[str] = None,
        value_set_id: Optional[str] = None,
        filter: Optional[str] = None,
        count: Optional[int] = None,
        offset: Optional[int] = None,
        include_designations: Optional[bool] = None,
        active_only: Optional[bool] = None,
        display_language: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Expand a ValueSet with intelligent caching.
        
        Args:
            url: Canonical URL of the ValueSet
            value_set_id: ID of the ValueSet resource
            filter: Text filter for concepts
            count: Maximum number of concepts to return
            offset: Offset for pagination
            include_designations: Include concept designations
            active_only: Only include active concepts
            display_language: Language for displays
            use_cache: Whether to use caching
            
        Returns:
            Expanded ValueSet resource
        """
        start_time = datetime.now()
        operation = "expand"
        
        # Build parameters
        params = {
            k: v for k, v in {
                "url": url,
                "filter": filter,
                "count": count,
                "offset": offset,
                "includeDesignations": include_designations,
                "activeOnly": active_only,
                "displayLanguage": display_language
            }.items() if v is not None
        }
        
        # Check cache
        cache_manager = await self._get_cache_manager()
        if use_cache and cache_manager:
            cached = await cache_manager.get(operation, params)
            if cached:
                self._metrics["cache_hits"] += 1
                self._metrics["expand_calls"] += 1
                logger.debug(f"Cache hit for ValueSet expansion: {url or value_set_id}")
                return cached
            self._metrics["cache_misses"] += 1
        
        # Perform expansion
        try:
            if value_set_id:
                endpoint = f"ValueSet/{value_set_id}/$expand"
            else:
                endpoint = "ValueSet/$expand"
            
            result = await self.fhir_client.get(endpoint, params=params)
            
            # Cache result
            if use_cache and cache_manager and CachingStrategy.should_cache(operation, params, result):
                ttl = CachingStrategy.get_ttl(operation, params)
                await cache_manager.set(operation, params, result, ttl=ttl)
            
            # Update metrics
            duration = (datetime.now() - start_time).total_seconds()
            self._metrics["expand_calls"] += 1
            self._metrics["total_duration"] += duration
            
            logger.info(f"ValueSet expansion completed in {duration:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"ValueSet expansion failed: {e}")
            raise FHIROperationError(f"Failed to expand ValueSet: {str(e)}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10)
    )
    async def validate_code(
        self,
        url: Optional[str] = None,
        value_set_id: Optional[str] = None,
        code: Optional[str] = None,
        system: Optional[str] = None,
        version: Optional[str] = None,
        display: Optional[str] = None,
        coding: Optional[Dict[str, Any]] = None,
        codeable_concept: Optional[Dict[str, Any]] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Validate a code against a ValueSet.
        
        Args:
            url: Canonical URL of the ValueSet
            value_set_id: ID of the ValueSet resource
            code: Code to validate
            system: Code system
            version: Code system version
            display: Display text
            coding: Coding to validate
            codeable_concept: CodeableConcept to validate
            use_cache: Whether to use caching
            
        Returns:
            Parameters resource with validation result
        """
        start_time = datetime.now()
        operation = "validate_code"
        
        # Build parameters
        params = {
            k: v for k, v in {
                "url": url,
                "code": code,
                "system": system,
                "version": version,
                "display": display,
                "coding": coding,
                "codeableConcept": codeable_concept
            }.items() if v is not None
        }
        
        # Check cache
        cache_manager = await self._get_cache_manager()
        if use_cache and cache_manager:
            cached = await cache_manager.get(operation, params)
            if cached:
                self._metrics["cache_hits"] += 1
                self._metrics["validate_calls"] += 1
                return cached
            self._metrics["cache_misses"] += 1
        
        # Perform validation
        try:
            if value_set_id:
                endpoint = f"ValueSet/{value_set_id}/$validate-code"
            else:
                endpoint = "ValueSet/$validate-code"
            
            result = await self.fhir_client.get(endpoint, params=params)
            
            # Cache result
            if use_cache and cache_manager and CachingStrategy.should_cache(operation, params, result):
                ttl = CachingStrategy.get_ttl(operation, params)
                await cache_manager.set(operation, params, result, ttl=ttl)
            
            # Update metrics
            duration = (datetime.now() - start_time).total_seconds()
            self._metrics["validate_calls"] += 1
            self._metrics["total_duration"] += duration
            
            return result
            
        except Exception as e:
            logger.error(f"Code validation failed: {e}")
            raise FHIROperationError(f"Failed to validate code: {str(e)}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10)
    )
    async def lookup_code(
        self,
        code: str,
        system: str,
        version: Optional[str] = None,
        display_language: Optional[str] = None,
        property: Optional[List[str]] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Look up information about a code.
        
        Args:
            code: Code to lookup
            system: Code system URL
            version: Code system version
            display_language: Language for display
            property: Properties to return
            use_cache: Whether to use caching
            
        Returns:
            Parameters resource with code information
        """
        start_time = datetime.now()
        operation = "lookup"
        
        # Build parameters
        params = {
            k: v for k, v in {
                "code": code,
                "system": system,
                "version": version,
                "displayLanguage": display_language,
                "property": property
            }.items() if v is not None
        }
        
        # Check cache
        cache_manager = await self._get_cache_manager()
        if use_cache and cache_manager:
            cached = await cache_manager.get(operation, params)
            if cached:
                self._metrics["cache_hits"] += 1
                self._metrics["lookup_calls"] += 1
                return cached
            self._metrics["cache_misses"] += 1
        
        # Perform lookup
        try:
            endpoint = "CodeSystem/$lookup"
            result = await self.fhir_client.get(endpoint, params=params)
            
            # Cache result
            if use_cache and cache_manager and CachingStrategy.should_cache(operation, params, result):
                ttl = CachingStrategy.get_ttl(operation, params)
                await cache_manager.set(operation, params, result, ttl=ttl)
            
            # Update metrics
            duration = (datetime.now() - start_time).total_seconds()
            self._metrics["lookup_calls"] += 1
            self._metrics["total_duration"] += duration
            
            return result
            
        except Exception as e:
            logger.error(f"Code lookup failed: {e}")
            raise FHIROperationError(f"Failed to lookup code: {str(e)}")
    
    async def batch_expand(
        self,
        value_sets: List[Union[str, Dict[str, Any]]],
        filter: Optional[str] = None,
        count: Optional[int] = None
    ) -> Dict[str, Dict[str, Any]]:
        """
        Batch expand multiple ValueSets concurrently.
        
        Args:
            value_sets: List of ValueSet URLs or IDs
            filter: Common filter for all expansions
            count: Max concepts per expansion
            
        Returns:
            Dict mapping ValueSet URL/ID to expansion result
        """
        start_time = datetime.now()
        self._metrics["batch_calls"] += 1
        
        tasks = []
        for vs in value_sets:
            if isinstance(vs, str):
                # Assume it's a URL or ID
                if vs.startswith("http"):
                    task = self.expand_value_set(url=vs, filter=filter, count=count)
                else:
                    task = self.expand_value_set(value_set_id=vs, filter=filter, count=count)
            else:
                task = self.expand_value_set(**vs)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Map results
        result_map = {}
        for vs, result in zip(value_sets, results):
            key = vs if isinstance(vs, str) else vs.get("url") or vs.get("value_set_id")
            if isinstance(result, Exception):
                logger.error(f"Batch expansion failed for {key}: {result}")
                result_map[key] = {"error": str(result)}
            else:
                result_map[key] = result
        
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"Batch expanded {len(value_sets)} ValueSets in {duration:.2f}s")
        
        return result_map
    
    async def batch_validate(
        self,
        validations: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Batch validate multiple codes concurrently.
        
        Args:
            validations: List of validation requests, each with:
                - url or value_set_id
                - code, system, etc.
            
        Returns:
            List of validation results in same order
        """
        start_time = datetime.now()
        self._metrics["batch_calls"] += 1
        
        tasks = [self.validate_code(**val) for val in validations]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert exceptions to error dicts
        processed_results = []
        for result in results:
            if isinstance(result, Exception):
                processed_results.append({"error": str(result), "result": False})
            else:
                processed_results.append(result)
        
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"Batch validated {len(validations)} codes in {duration:.2f}s")
        
        return processed_results
    
    async def translate_code(
        self,
        url: Optional[str] = None,
        concept_map_id: Optional[str] = None,
        code: Optional[str] = None,
        system: Optional[str] = None,
        version: Optional[str] = None,
        source: Optional[str] = None,
        coding: Optional[Dict[str, Any]] = None,
        codeable_concept: Optional[Dict[str, Any]] = None,
        target: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Translate a code using a ConceptMap.
        
        Args:
            url: Canonical URL of the ConceptMap
            concept_map_id: ID of the ConceptMap resource
            code: Code to translate
            system: Source code system
            version: Source code system version
            source: Source ValueSet URL
            coding: Coding to translate
            codeable_concept: CodeableConcept to translate
            target: Target ValueSet URL
            use_cache: Whether to use caching
            
        Returns:
            Parameters resource with translation result
        """
        start_time = datetime.now()
        operation = "translate"
        
        # Build parameters
        params = {
            k: v for k, v in {
                "url": url,
                "code": code,
                "system": system,
                "version": version,
                "source": source,
                "coding": coding,
                "codeableConcept": codeable_concept,
                "target": target
            }.items() if v is not None
        }
        
        # Check cache
        cache_manager = await self._get_cache_manager()
        if use_cache and cache_manager:
            cached = await cache_manager.get(operation, params)
            if cached:
                self._metrics["cache_hits"] += 1
                self._metrics["translate_calls"] += 1
                return cached
            self._metrics["cache_misses"] += 1
        
        # Perform translation
        try:
            if concept_map_id:
                endpoint = f"ConceptMap/{concept_map_id}/$translate"
            else:
                endpoint = "ConceptMap/$translate"
            
            result = await self.fhir_client.get(endpoint, params=params)
            
            # Cache result
            if use_cache and cache_manager and CachingStrategy.should_cache(operation, params, result):
                ttl = CachingStrategy.get_ttl(operation, params)
                await cache_manager.set(operation, params, result, ttl=ttl)
            
            # Update metrics
            duration = (datetime.now() - start_time).total_seconds()
            self._metrics["translate_calls"] += 1
            self._metrics["total_duration"] += duration
            
            return result
            
        except Exception as e:
            logger.error(f"Code translation failed: {e}")
            raise FHIROperationError(f"Failed to translate code: {str(e)}")
    
    async def subsumes(
        self,
        code_a: str,
        code_b: str,
        system: str,
        version: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Test subsumption relationship between two codes.
        
        Args:
            code_a: Code that might subsume code_b
            code_b: Code that might be subsumed
            system: Code system URL
            version: Code system version
            use_cache: Whether to use caching
            
        Returns:
            Parameters resource with subsumption result
        """
        operation = "subsumes"
        
        params = {
            "codeA": code_a,
            "codeB": code_b,
            "system": system
        }
        if version:
            params["version"] = version
        
        # Check cache
        cache_manager = await self._get_cache_manager()
        if use_cache and cache_manager:
            cached = await cache_manager.get(operation, params)
            if cached:
                self._metrics["cache_hits"] += 1
                return cached
            self._metrics["cache_misses"] += 1
        
        # Perform subsumption test
        try:
            endpoint = "CodeSystem/$subsumes"
            result = await self.fhir_client.get(endpoint, params=params)
            
            # Cache result
            if use_cache and cache_manager:
                ttl = CachingStrategy.get_ttl(operation, params)
                await cache_manager.set(operation, params, result, ttl=ttl)
            
            return result
            
        except Exception as e:
            logger.error(f"Subsumption test failed: {e}")
            raise FHIROperationError(f"Failed to test subsumption: {str(e)}")
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        total_calls = (
            self._metrics["expand_calls"] +
            self._metrics["lookup_calls"] +
            self._metrics["validate_calls"] +
            self._metrics["translate_calls"]
        )
        
        avg_duration = (
            self._metrics["total_duration"] / total_calls
            if total_calls > 0 else 0
        )
        
        cache_hit_rate = (
            self._metrics["cache_hits"] / (self._metrics["cache_hits"] + self._metrics["cache_misses"]) * 100
            if (self._metrics["cache_hits"] + self._metrics["cache_misses"]) > 0 else 0
        )
        
        return {
            **self._metrics,
            "total_calls": total_calls,
            "avg_duration": round(avg_duration, 3),
            "cache_hit_rate": round(cache_hit_rate, 2)
        }
    
    def reset_metrics(self):
        """Reset performance metrics."""
        self._metrics = {
            "expand_calls": 0,
            "lookup_calls": 0,
            "validate_calls": 0,
            "translate_calls": 0,
            "batch_calls": 0,
            "total_duration": 0.0,
            "cache_hits": 0,
            "cache_misses": 0
        }
