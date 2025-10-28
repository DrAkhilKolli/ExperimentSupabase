"""
CDS Hooks API Router for FHIR-MCP.

This module provides RESTful endpoints for CDS Hooks specification:
- Discovery endpoint
- Hook invocation endpoints
- Feedback endpoint
"""

from typing import Dict, Any
from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import JSONResponse, HTMLResponse
from loguru import logger

from .cds_service import (
    get_cds_service,
    CDSService,
    CDSRequest,
    CDSResponse,
    CDSHook
)
from .auth import verify_token
from .audit import audit


# CDS Hooks Router
cds_router = APIRouter(prefix="/cds-services", tags=["CDS Hooks"])


async def get_cds_service_dependency() -> CDSService:
    """Dependency to get CDS service."""
    return await get_cds_service()


@cds_router.get("")
async def cds_discovery(
    cds_service: CDSService = Depends(get_cds_service_dependency)
):
    """
    CDS Hooks Discovery Endpoint.
    
    Returns list of available CDS services/hooks.
    
    Specification: https://cds-hooks.org/specification/current/#discovery
    """
    hooks = cds_service.get_hooks()
    
    services = []
    for hook in hooks:
        service = {
            "hook": hook.hook,
            "title": hook.title,
            "description": hook.description,
            "id": hook.id
        }
        
        if hook.prefetch:
            service["prefetch"] = hook.prefetch
        
        services.append(service)
    
    logger.info(f"CDS discovery returned {len(services)} services")
    
    return {
        "services": services
    }


@cds_router.post("/{service_id}")
async def invoke_cds_service(
    service_id: str,
    request: Request,
    cds_service: CDSService = Depends(get_cds_service_dependency)
):
    """
    Invoke a CDS Hook service.
    
    Args:
        service_id: ID of the CDS service to invoke
        request: HTTP request with CDS Hook request body
        
    Returns:
        CDS Hook response with cards
        
    Specification: https://cds-hooks.org/specification/current/#calling-a-cds-service
    """
    try:
        # Parse request body
        body = await request.json()
        cds_request = CDSRequest(**body)
        
        # Log invocation
        logger.info(f"Invoking CDS service: {service_id}")
        logger.debug(f"Context: {cds_request.context.dict()}")
        
        # Audit log
        if hasattr(request.state, "user"):
            await audit(
                user_id=request.state.user.get("sub"),
                action="cds_invoke",
                resource_type="CDSHook",
                resource_id=service_id,
                details={
                    "hook": cds_request.hook,
                    "patientId": cds_request.context.patientId
                }
            )
        
        # Invoke the service
        response = await cds_service.invoke_hook(service_id, cds_request)
        
        # Return response
        return response.dict(exclude_none=True)
        
    except ValueError as e:
        logger.error(f"Invalid CDS request: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"CDS service invocation failed: {e}")
        raise HTTPException(status_code=500, detail=f"CDS service error: {str(e)}")


@cds_router.post("/{service_id}/feedback")
async def cds_feedback(
    service_id: str,
    request: Request,
    cds_service: CDSService = Depends(get_cds_service_dependency)
):
    """
    Receive feedback on CDS Cards.
    
    Args:
        service_id: ID of the CDS service
        request: HTTP request with feedback data
        
    Specification: https://cds-hooks.org/specification/current/#feedback
    """
    try:
        body = await request.json()
        
        logger.info(f"Received CDS feedback for service: {service_id}")
        logger.debug(f"Feedback: {body}")
        
        # Process feedback (could be stored for analytics/improvement)
        # For now, just acknowledge receipt
        
        return {"status": "received"}
        
    except Exception as e:
        logger.error(f"CDS feedback processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@cds_router.get("/{service_id}")
async def get_cds_service_info(
    service_id: str,
    cds_service: CDSService = Depends(get_cds_service_dependency)
):
    """Get information about a specific CDS service."""
    hook = cds_service.get_hook(service_id)
    
    if not hook:
        raise HTTPException(status_code=404, detail=f"Service not found: {service_id}")
    
    return {
        "id": hook.id,
        "hook": hook.hook,
        "title": hook.title,
        "description": hook.description,
        "prefetch": hook.prefetch or {}
    }


# Risk Assessment Endpoint
@cds_router.get("/risk-assessment/{patient_id}")
async def get_risk_assessment(
    patient_id: str,
    risk_type: str = "general",
    cds_service: CDSService = Depends(get_cds_service_dependency)
):
    """
    Get risk assessment for a patient.
    
    Args:
        patient_id: Patient ID
        risk_type: Type of risk assessment (general, cardiac, diabetes, etc.)
        
    Returns:
        Risk assessment with score, level, and recommendations
    """
    try:
        assessment = await cds_service.evaluate_risk_score(patient_id, risk_type)
        return assessment
    except Exception as e:
        logger.error(f"Risk assessment failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Documentation Endpoint
@cds_router.get("/docs", response_class=HTMLResponse)
async def cds_documentation():
    """CDS Hooks API documentation."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html>
    <head>
        <title>CDS Hooks API Documentation</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                line-height: 1.6;
            }
            h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
            h2 { color: #34495e; margin-top: 30px; }
            h3 { color: #555; }
            code {
                background: #f4f4f4;
                padding: 2px 6px;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
            }
            pre {
                background: #2c3e50;
                color: #ecf0f1;
                padding: 15px;
                border-radius: 5px;
                overflow-x: auto;
            }
            pre code {
                background: none;
                color: inherit;
            }
            .example {
                background: #e8f4f8;
                padding: 15px;
                border-left: 4px solid #3498db;
                margin: 15px 0;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }
            th {
                background: #3498db;
                color: white;
            }
            tr:nth-child(even) {
                background: #f2f2f2;
            }
        </style>
    </head>
    <body>
        <h1>🏥 CDS Hooks API Documentation</h1>
        
        <p>
            This API implements the CDS Hooks specification for integrating clinical decision support
            into electronic health record (EHR) workflows.
        </p>
        
        <h2>📋 Available Endpoints</h2>
        
        <table>
            <tr>
                <th>Endpoint</th>
                <th>Method</th>
                <th>Description</th>
            </tr>
            <tr>
                <td><code>/cds-services</code></td>
                <td>GET</td>
                <td>Discovery - list available CDS services</td>
            </tr>
            <tr>
                <td><code>/cds-services/{id}</code></td>
                <td>POST</td>
                <td>Invoke a CDS service</td>
            </tr>
            <tr>
                <td><code>/cds-services/{id}/feedback</code></td>
                <td>POST</td>
                <td>Send feedback on CDS cards</td>
            </tr>
            <tr>
                <td><code>/cds-services/risk-assessment/{patient_id}</code></td>
                <td>GET</td>
                <td>Get patient risk assessment</td>
            </tr>
        </table>
        
        <h2>🔍 Discovery</h2>
        
        <p>Get list of available CDS services:</p>
        
        <div class="example">
            <pre><code>GET /cds-services

Response:
{
  "services": [
    {
      "hook": "patient-view",
      "title": "Patient View",
      "description": "Invoked when a patient chart is opened",
      "id": "patient-view",
      "prefetch": {
        "patient": "Patient/{{context.patientId}}",
        "conditions": "Condition?patient={{context.patientId}}"
      }
    }
  ]
}</code></pre>
        </div>
        
        <h2>🎯 Invoke CDS Service</h2>
        
        <p>Invoke a CDS Hook to get clinical decision support:</p>
        
        <div class="example">
            <pre><code>POST /cds-services/patient-view
Content-Type: application/json

{
  "hook": "patient-view",
  "hookInstance": "unique-id-123",
  "context": {
    "userId": "Practitioner/example",
    "patientId": "Patient/123"
  },
  "prefetch": {
    "patient": {
      "resourceType": "Patient",
      "id": "123"
    }
  }
}

Response:
{
  "cards": [
    {
      "uuid": "card-123",
      "summary": "Elevated Blood Pressure Detected",
      "detail": "Patient has blood pressure readings above 140/90 mmHg.",
      "indicator": "warning",
      "source": {
        "label": "Clinical Guidelines"
      },
      "links": [
        {
          "label": "Hypertension Guidelines",
          "url": "https://www.heart.org/...",
          "type": "absolute"
        }
      ]
    }
  ]
}</code></pre>
        </div>
        
        <h2>📊 Risk Assessment</h2>
        
        <p>Get comprehensive risk assessment for a patient:</p>
        
        <div class="example">
            <pre><code>GET /cds-services/risk-assessment/Patient/123?risk_type=general

Response:
{
  "patientId": "Patient/123",
  "riskType": "general",
  "score": 45,
  "level": "moderate",
  "factors": [
    {
      "factor": "Age > 65",
      "weight": 10
    },
    {
      "factor": "3 chronic conditions",
      "weight": 15
    }
  ],
  "assessmentDate": "2025-10-15T12:00:00Z",
  "recommendations": [
    "Monitor vital signs regularly",
    "Review chronic disease management"
  ]
}</code></pre>
        </div>
        
        <h2>📝 CDS Card Structure</h2>
        
        <p>Cards are the primary response format:</p>
        
        <table>
            <tr>
                <th>Field</th>
                <th>Type</th>
                <th>Description</th>
            </tr>
            <tr>
                <td><code>uuid</code></td>
                <td>string</td>
                <td>Unique identifier for the card</td>
            </tr>
            <tr>
                <td><code>summary</code></td>
                <td>string</td>
                <td>Brief summary (max 140 characters)</td>
            </tr>
            <tr>
                <td><code>indicator</code></td>
                <td>enum</td>
                <td>info | warning | critical | error</td>
            </tr>
            <tr>
                <td><code>source</code></td>
                <td>object</td>
                <td>Source of the advice</td>
            </tr>
            <tr>
                <td><code>suggestions</code></td>
                <td>array</td>
                <td>Suggested actions</td>
            </tr>
            <tr>
                <td><code>links</code></td>
                <td>array</td>
                <td>Related hyperlinks</td>
            </tr>
        </table>
        
        <h2>🎣 Available Hooks</h2>
        
        <table>
            <tr>
                <th>Hook</th>
                <th>When Invoked</th>
            </tr>
            <tr>
                <td><code>patient-view</code></td>
                <td>When patient chart is opened</td>
            </tr>
            <tr>
                <td><code>medication-prescribe</code></td>
                <td>When prescribing medications</td>
            </tr>
            <tr>
                <td><code>order-select</code></td>
                <td>When orders are selected</td>
            </tr>
            <tr>
                <td><code>order-sign</code></td>
                <td>Before orders are signed</td>
            </tr>
            <tr>
                <td><code>encounter-start</code></td>
                <td>At encounter start</td>
            </tr>
            <tr>
                <td><code>encounter-discharge</code></td>
                <td>At encounter discharge</td>
            </tr>
        </table>
        
        <h2>🔗 Resources</h2>
        
        <ul>
            <li><a href="https://cds-hooks.org/">CDS Hooks Specification</a></li>
            <li><a href="https://cds-hooks.hl7.org/ballots/2020Sep/">HL7 CDS Hooks</a></li>
            <li><a href="/api/v1/docs">FHIR-MCP API Docs</a></li>
        </ul>
    </body>
    </html>
    """)


# Export router
__all__ = ["cds_router"]
