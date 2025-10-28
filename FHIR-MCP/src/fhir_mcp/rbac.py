from typing import Dict, Any
from .error_handling import FHIROperationError, FHIRIssueSeverity, FHIRIssueType

# Simple RBAC policy map: tool_name -> required roles (realm roles) or scopes
# In production, you'd map to scopes and granular permissions.
RBAC_POLICIES: Dict[str, Dict[str, Any]] = {
    "searchPatient": {"roles": ["fhir_reader"], "scopes": ["patient:read"]},
    "getObservations": {"roles": ["fhir_reader"], "scopes": ["observation:read"]},
    "createObservation": {"roles": ["fhir_writer"], "scopes": ["observation:write"]},
    "bulkExport": {"roles": ["fhir_bulk_exporter"], "scopes": ["bulk:export"]},
    "transaction": {"roles": ["fhir_writer"], "scopes": ["transaction:write"]},
}

def extract_scopes(claims: Dict[str, Any]) -> set:
    # Keycloak may put scopes in 'scope' as space-separated string or 'scp' list
    scopes = set()
    scp = claims.get("scope")
    if isinstance(scp, str):
        scopes.update(scp.split())
    elif isinstance(scp, list):
        scopes.update(scp)
    if claims.get("scp"):
        scp2 = claims.get("scp")
        if isinstance(scp2, str):
            scopes.update(scp2.split())
        elif isinstance(scp2, list):
            scopes.update(scp2)
    return scopes


async def check_rbac(claims: Dict[str, Any], tool_name: str, payload: Dict[str, Any] = None):
    """Check RBAC policy for a tool."""
    if not claims:
        raise FHIROperationError({
            "resourceType": "OperationOutcome",
            "issue": [{
                "severity": FHIRIssueSeverity.ERROR,
                "code": FHIRIssueType.LOGIN,
                "diagnostics": "Authentication required"
            }]
        }, status_code=401)

    policy = RBAC_POLICIES.get(tool_name)
    if not policy:
        return True

    required_roles = set(policy.get("roles", []))
    required_scopes = set(policy.get("scopes", []))

    # Keycloak commonly provides realm_access.roles or scope in token
    roles = set()
    realm_access = claims.get("realm_access")
    if realm_access and isinstance(realm_access, dict):
        roles.update(realm_access.get("roles", []))
    # Also look for 'roles' at top level
    if claims.get("roles"):
        roles.update(claims.get("roles"))

    scopes = extract_scopes(claims)

    if not required_roles.issubset(roles):
        raise FHIROperationError({
            "resourceType": "OperationOutcome",
            "issue": [{
                "severity": FHIRIssueSeverity.ERROR,
                "code": FHIRIssueType.FORBIDDEN,
                "diagnostics": "Insufficient role to invoke this tool"
            }]
        }, status_code=403)
        
    if not required_scopes.issubset(scopes):
        raise FHIROperationError({
            "resourceType": "OperationOutcome",
            "issue": [{
                "severity": FHIRIssueSeverity.ERROR,
                "code": FHIRIssueType.FORBIDDEN,
                "diagnostics": "Insufficient scopes to invoke this tool"
            }]
        }, status_code=403)

    return True