"""
Routers package for FHIR-MCP Server

Contains API routers for different functionalities
"""

from .storage import router as storage_router

__all__ = ["storage_router"]
