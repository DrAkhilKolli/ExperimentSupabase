import os
from datetime import UTC, datetime
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from dotenv import load_dotenv
from loguru import logger
import uvicorn

# Rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Internal core imports
from . import config, auth
from .auth import verify_token
from .dynamic_schemas import DynamicFHIRValidator
from .content_negotiation import FHIRContentNegotiator
from .audit import audit
from .rbac import check_rbac

# Import error handling helpers
from .error_handling import (
    FHIROperationError,
    FHIRIssueSeverity,
    FHIRIssueType,
    create_operation_outcome
)

# Tool registry builder
from .context_store import ContextStore, safe_initialize
from .tools import setup as tools_setup

load_dotenv()

"""Main FastAPI application."""

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

# Initialize FastAPI app
app = FastAPI(
    title=config.settings.API_TITLE,
    description=config.settings.API_DESCRIPTION,
    version=config.settings.API_VERSION,
    docs_url=f"{config.settings.API_PREFIX}/docs",
    redoc_url=f"{config.settings.API_PREFIX}/redoc",
    openapi_url=f"{config.settings.API_PREFIX}/openapi.json"
)

# Initialize settings
app.state.settings = config.settings
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.settings.get_cors_origins(),
    allow_credentials=config.settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=config.settings.CORS_ALLOW_METHODS,
    allow_headers=config.settings.CORS_ALLOW_HEADERS,
)

# Include GraphQL router
try:
    from .graphql_router import graphql_router
    app.include_router(graphql_router)
    logger.info("GraphQL endpoint enabled at /graphql")
except ImportError as e:
    logger.warning(f"GraphQL not available: {e}. Install strawberry-graphql to enable.")
except Exception as e:
    logger.error(f"Failed to load GraphQL router: {e}")

# Include CDS Hooks router
try:
    from .cds_router import cds_router
    app.include_router(cds_router)
    logger.info("CDS Hooks endpoint enabled at /cds-services")
except ImportError as e:
    logger.warning(f"CDS Hooks not available: {e}")
except Exception as e:
    logger.error(f"Failed to load CDS Hooks router: {e}")

# Include FHIR Webhook router
try:
    from .fhir_subscription_manager import webhook_router
    app.include_router(webhook_router)
    logger.info("FHIR Webhook endpoints enabled at /api/v1/fhir-webhooks")
except ImportError as e:
    logger.warning(f"FHIR Webhooks not available: {e}")
except Exception as e:
    logger.error(f"Failed to load FHIR Webhook router: {e}")

# Include Storage router
try:
    from .routers.storage import router as storage_router
    app.include_router(storage_router, prefix=config.settings.API_PREFIX)
    logger.info("Storage endpoints enabled at /api/v1/storage")
except ImportError as e:
    logger.warning(f"Storage router not available: {e}")
except Exception as e:
    logger.error(f"Failed to load Storage router: {e}")


# Startup event to initialize FHIR subscriptions
@app.on_event("startup")
async def startup_event():
    """Initialize services on application startup."""
    logger.info("🚀 Starting FHIR-MCP Server...")
    await safe_initialize(app.state.context_store)
    
    # Initialize FHIR subscriptions if enabled
    if config.settings.FHIR_SUBSCRIPTION_ENABLED:
        try:
            from .fhir_subscription_bridge import initialize_fhir_subscriptions
            
            await initialize_fhir_subscriptions(
                setup_defaults=config.settings.FHIR_SUBSCRIPTION_AUTO_SETUP,
                resource_types=config.settings.FHIR_SUBSCRIPTION_RESOURCES
            )
            logger.info("✅ FHIR Subscription system initialized")
        except Exception as e:
            logger.error(f"❌ Failed to initialize FHIR subscriptions: {e}")
            logger.warning("   Server will continue without FHIR event listening")
    
    logger.info("✅ FHIR-MCP Server started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    logger.info("Shutting down FHIR-MCP Server...")
    
    # Clean up subscriptions if needed
    if config.settings.FHIR_SUBSCRIPTION_ENABLED:
        try:
            from .fhir_subscription_manager import get_subscription_manager
            manager = get_subscription_manager()
            
            # Optionally deactivate subscriptions on shutdown
            for sub_id in list(manager.active_subscriptions.keys()):
                try:
                    from .fhir_subscription_manager import SubscriptionStatus
                    await manager.update_subscription_status(sub_id, SubscriptionStatus.OFF)
                except Exception as e:
                    logger.warning(f"Failed to deactivate subscription {sub_id}: {e}")
            
            logger.info("✅ FHIR subscriptions cleaned up")
        except Exception as e:
            logger.error(f"Error during subscription cleanup: {e}")
    try:
        await app.state.context_store.dispose()
    except Exception as e:
        logger.error(f"Error closing context store: {e}")
    
    logger.info("Server shutdown complete")


# Health check endpoint

@app.get(f"{config.settings.API_PREFIX}/health")
@limiter.limit("100/minute")  # Rate limit: 100 requests per minute
async def health_check(request: Request):
    """Health check endpoint returning service status."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": config.settings.API_VERSION,
    }


# Metrics endpoint for Prometheus
@app.get(f"{config.settings.API_PREFIX}/metrics")
async def metrics(request: Request):
    """
    Prometheus metrics endpoint.
    Returns metrics in Prometheus text format.
    """
    from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
    from starlette.responses import Response
    
    # Return Prometheus metrics
    try:
        metrics_output = generate_latest()
        return Response(content=metrics_output, media_type=CONTENT_TYPE_LATEST)
    except Exception as e:
        logger.error(f"Error generating metrics: {e}")
        # Return basic metrics if prometheus_client fails
        return Response(
            content="# HELP fhir_mcp_up Service is up\n# TYPE fhir_mcp_up gauge\nfhir_mcp_up 1\n",
            media_type="text/plain"
        )


# Version endpoint

@app.get(f"{config.settings.API_PREFIX}/version")
@limiter.limit("100/minute")  # Rate limit: 100 requests per minute
async def version(request: Request):
    """Get API version information."""
    return {
        "version": config.settings.API_VERSION,
        "api_title": config.settings.API_TITLE,
        "api_description": config.settings.API_DESCRIPTION
    }


# Bulk Operations Endpoints
@app.post(f"{config.settings.API_PREFIX}/bulk/export")
async def start_bulk_export(
    request: Request,
    resource_types: Optional[List[str]] = None,
    since: Optional[str] = None,
    output_format: str = "ndjson",
    compression: str = "gzip"
):
    """
    Start a bulk data export operation.
    
    Returns a job ID that can be used to check status.
    """
    from .bulk_operations import get_bulk_exporter, BulkDataFormat, BulkDataCompression
    from .fhir_client import get_fhir_client
    
    try:
        fhir_client = await get_fhir_client()
        exporter = await get_bulk_exporter(fhir_client)
        
        job = await exporter.start_export(
            resource_types=resource_types,
            since=since,
            output_format=BulkDataFormat(output_format),
            compression=BulkDataCompression(compression)
        )
        
        return {
            "job_id": job.job_id,
            "status": job.status.value,
            "status_url": f"{config.settings.API_PREFIX}/bulk/export/{job.job_id}/status"
        }
    except Exception as e:
        logger.error(f"Failed to start bulk export: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{config.settings.API_PREFIX}/bulk/export/{{job_id}}/status")
async def get_bulk_export_status(job_id: str):
    """Get status of a bulk export job."""
    from .bulk_operations import get_bulk_exporter
    from .fhir_client import get_fhir_client
    
    try:
        fhir_client = await get_fhir_client()
        exporter = await get_bulk_exporter(fhir_client)
        job = exporter.get_job(job_id)
        
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return job.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get bulk export status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{config.settings.API_PREFIX}/bulk/export/jobs")
async def list_bulk_export_jobs(status: Optional[str] = None):
    """List all bulk export jobs."""
    from .bulk_operations import get_bulk_exporter, BulkJobStatus
    from .fhir_client import get_fhir_client
    
    try:
        fhir_client = await get_fhir_client()
        exporter = await get_bulk_exporter(fhir_client)
        
        job_status = BulkJobStatus(status) if status else None
        jobs = exporter.list_jobs(status=job_status)
        
        return {
            "total": len(jobs),
            "jobs": [job.to_dict() for job in jobs]
        }
    except Exception as e:
        logger.error(f"Failed to list bulk export jobs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post(f"{config.settings.API_PREFIX}/bulk/import")
async def start_bulk_import(
    request: Request,
    input_files: List[str],
    input_format: str = "ndjson",
    compression: str = "gzip",
    update_existing: bool = False
):
    """
    Start a bulk data import operation.
    
    Returns a job ID that can be used to check status.
    """
    from .bulk_operations import get_bulk_importer, BulkDataFormat, BulkDataCompression
    from .fhir_client import get_fhir_client
    from pathlib import Path
    
    try:
        fhir_client = await get_fhir_client()
        importer = await get_bulk_importer(fhir_client)
        
        file_paths = [Path(f) for f in input_files]
        
        job = await importer.start_import(
            input_files=file_paths,
            input_format=BulkDataFormat(input_format),
            compression=BulkDataCompression(compression),
            update_existing=update_existing
        )
        
        return {
            "job_id": job.job_id,
            "status": job.status.value,
            "status_url": f"{config.settings.API_PREFIX}/bulk/import/{job.job_id}/status"
        }
    except Exception as e:
        logger.error(f"Failed to start bulk import: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{config.settings.API_PREFIX}/bulk/import/{{job_id}}/status")
async def get_bulk_import_status(job_id: str):
    """Get status of a bulk import job."""
    from .bulk_operations import get_bulk_importer
    from .fhir_client import get_fhir_client
    
    try:
        fhir_client = await get_fhir_client()
        importer = await get_bulk_importer(fhir_client)
        job = importer.get_job(job_id)
        
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return job.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get bulk import status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{config.settings.API_PREFIX}/bulk/import/jobs")
async def list_bulk_import_jobs(status: Optional[str] = None):
    """List all bulk import jobs."""
    from .bulk_operations import get_bulk_importer, BulkJobStatus
    from .fhir_client import get_fhir_client
    
    try:
        fhir_client = await get_fhir_client()
        importer = await get_bulk_importer(fhir_client)
        
        job_status = BulkJobStatus(status) if status else None
        jobs = importer.list_jobs(status=job_status)
        
        return {
            "total": len(jobs),
            "jobs": [job.to_dict() for job in jobs]
        }
    except Exception as e:
        logger.error(f"Failed to list bulk import jobs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Setup application components
auth.setup(app)
app.state.context_store = ContextStore(
    config.settings.CONTEXT_STORE_URL,
    echo=config.settings.CONTEXT_STORE_ECHO,
    cache_ttl_seconds=config.settings.CONTEXT_CACHE_TTL_SECONDS,
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Configure from env
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TOOLS = tools_setup(app)

# Public endpoints that don't require auth
PUBLIC_PATHS = {
    "/.well-known/mcp",
    "/.well-known/mcp/manifest.json",
    "/metadata"
}


@app.get(f"{config.settings.API_PREFIX}/metadata")
@limiter.limit("100/minute")  # Rate limit: 100 requests per minute
async def metadata(request: Request):
    """FHIR metadata endpoint returning capability statement"""
    try:
        from .metadata import generate_capability_statement
        capability = generate_capability_statement()
        return FHIRContentNegotiator.negotiate_response(request, capability)
    except Exception as e:
        logger.exception("Error generating capability statement")
        raise FHIROperationError(
            {
                "resourceType": "OperationOutcome",
                "issue": [{
                    "severity": "error",
                    "code": "processing",
                    "diagnostics": f"Error generating capability statement: {str(e)}"
                }]
            },
            status_code=500
        )


async def get_current_user(request: Request):
    """Dependency for getting authenticated user"""
    if request.url.path in PUBLIC_PATHS:
        return None
        
    auth = request.headers.get("authorization")
    if not auth:
        raise FHIROperationError(
            {
                "resourceType": "OperationOutcome",
                "issue": [{
                    "severity": FHIRIssueSeverity.ERROR,
                    "code": FHIRIssueType.LOGIN,
                    "diagnostics": "Missing Authorization header"
                }]
            },
            status_code=401
        )
        
    try:
        token = auth.split()[1]
        claims = await verify_token(token)
        return claims
    except Exception:
        logger.exception("Token verification failed")
        raise FHIROperationError(
            {
                "resourceType": "OperationOutcome",
                "issue": [{
                    "severity": FHIRIssueSeverity.ERROR,
                    "code": FHIRIssueType.LOGIN,
                    "diagnostics": "Invalid token"
                }]
            },
            status_code=401
        )


async def error_handling_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except HTTPException:
        # Re-raise HTTP exceptions for proper status code handling
        raise
    except Exception as error:
        # Log unhandled errors
        logger.error(f"Unhandled error: {str(error)}")
        fhir_error = FHIROperationError(
            {
                "resourceType": "OperationOutcome",
                "issue": [{
                    "severity": FHIRIssueSeverity.ERROR,
                    "code": FHIRIssueType.EXCEPTION,
                    "diagnostics": f"Internal server error: {str(error)}"
                }]
            },
            status_code=500
        )
        return create_operation_outcome(fhir_error)


@app.post("/mcp/{tool_name}")
async def invoke_tool(
    tool_name: str,
    request: Request,
    user: Optional[Dict[str, Any]] = Depends(get_current_user)
):
    """MCP tool invocation endpoint"""
    
    # Verify tool exists
    context_store = getattr(request.app.state, "context_store", None)

    if tool_name not in TOOLS:
        raise FHIROperationError(
            {
                "resourceType": "OperationOutcome",
                "issue": [{
                    "severity": FHIRIssueSeverity.ERROR,
                    "code": FHIRIssueType.NOT_FOUND,
                    "diagnostics": f"Tool not found: {tool_name}"
                }]
            },
            status_code=404
        )
    
    if user is not None:
        request.state.user = user

    tool = TOOLS[tool_name]
    
    try:
        # Parse request content
        payload, _content_type = await FHIRContentNegotiator.parse_request_content(request)
        
        # Validate input if required
        if tool["requires_validation"]:
            if tool.get("validate_bundle"):
                payload = DynamicFHIRValidator.validate_bundle(payload)
            elif "resource" in payload:
                payload["resource"] = DynamicFHIRValidator.validate_resource(payload["resource"])
        
        # Check RBAC permissions
        await check_rbac(request.state.user, tool_name, payload)

        user_claims = getattr(request.state, "user", None) if hasattr(request.state, "user") else None
        user_id = None
        if isinstance(user_claims, dict):
            user_id = user_claims.get("sub") or user_claims.get("preferred_username")
        session_id = request.headers.get("x-session-id") or user_id or "default"
        correlation_id = request.headers.get("x-correlation-id")

        if context_store and tool_name.lower().startswith("search"):
            try:
                cached_result = await context_store.get_cached_response(
                    tool_name=tool_name,
                    payload=payload,
                )
            except Exception as cache_error:  # pragma: no cover - observational logging
                logger.warning(f"Context cache read failed: {cache_error}")
            else:
                if cached_result is not None:
                    audit(request.state.user, tool_name, {"payload": payload, "result": cached_result, "cached": True})
                    if context_store:
                        try:
                            await context_store.record_invocation(
                                user_id=user_id,
                                session_id=session_id,
                                tool_name=tool_name,
                                payload=payload,
                                result=cached_result,
                                correlation_id=correlation_id,
                            )
                        except Exception as context_error:  # pragma: no cover - observational logging
                            logger.warning(f"Context store write failed: {context_error}")
                    return await FHIRContentNegotiator.negotiate_response(
                        request=request,
                        data=cached_result
                    )
        
        # Execute tool
        result = await tool["func"](payload)
        
        # Audit the operation
        audit(request.state.user, tool_name, {"payload": payload, "result": result})

        if context_store:
            try:
                await context_store.record_invocation(
                    user_id=user_id,
                    session_id=session_id,
                    tool_name=tool_name,
                    payload=payload,
                    result=result,
                    correlation_id=correlation_id,
                )
            except Exception as context_error:  # pragma: no cover - observational logging
                logger.warning(f"Context store write failed: {context_error}")
            if tool_name.lower().startswith("search"):
                try:
                    await context_store.cache_response(
                        tool_name=tool_name,
                        payload=payload,
                        response=result,
                    )
                except Exception as cache_error:  # pragma: no cover - observational logging
                    logger.warning(f"Context cache write failed: {cache_error}")
        
        # Return negotiated response
        return await FHIRContentNegotiator.negotiate_response(
            request=request,
            data=result
        )
        
    except FHIROperationError:
        raise
    except Exception as e:
        logger.exception(f"Tool execution failed: {tool_name}")
        raise FHIROperationError({
            "resourceType": "OperationOutcome",
            "issue": [{
                "severity": "error",
                "code": "processing",
                "diagnostics": f"Tool execution failed: {tool_name}\n{str(e)}"
            }]
        })


@app.get("/.well-known/mcp")
async def discovery():
    """MCP discovery listing available tools and their input shapes using Pydantic JSON Schema.
    This returns a JSON object with tool metadata and full JSON Schema for the input.
    """
    # Build tools response from TOOLS dictionary
    tools = {}
    for tool_name, tool_config in TOOLS.items():
        tools[tool_name] = {
            "input_schema": tool_config["input_schema"]
        }
        # Add description if available
        if "description" in tool_config:
            tools[tool_name]["description"] = tool_config["description"]
    
    return {"tools": tools}


@app.get("/.well-known/mcp/manifest.json")
async def manifest():
    """
    MCP manifest endpoint for OpenAI Agent Builder.
    Provides metadata about the server, version, capabilities, and auth method.
    """
    manifest_data = {
        "name": "MCP FHIR FastAPI Server",
        "description": "Secure MCP server exposing FHIR tools with RBAC and scope enforcement",
        "version": "1.0.0",
        "base_url": os.getenv("MCP_BASE_URL", "https://your-domain.com"),
        "auth": {
            "type": "bearer",
            "token_type": "JWT",
            "authorization_url": os.getenv("KEYCLOAK_TOKEN_URL", ""),
        },
        "capabilities": {
            "discovery": "/.well-known/mcp",
            "tools": list(TOOLS.keys()),
            "supports_bulk_export": True,
            "supports_transaction": True,
            "rbac": True,
            "scopes": True,
        },
        "contact": {
            "name": "MCP Admin",
            "email": "admin@example.com",
        },
        "last_updated": datetime.now(UTC).isoformat().replace('+00:00', 'Z')
    }
    return JSONResponse(manifest_data)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    uvicorn.run("src.main:app", host="0.0.0.0", port=port, reload=True)
