"""Small utilities for working with FHIR resources.

This is intentionally minimal: provides a function to extract patient id from
a FHIR Patient resource (dict-like).
"""
from typing import Any, Dict, Optional


def extract_patient_id(resource: Dict[str, Any]) -> Optional[str]:
    """Return the patient id from a FHIR Patient resource dict.

    Accepts either a dict with 'id' at the top-level or an 'identifier'
    list where one of the identifiers has a 'value'.

    Returns None if no id can be found.
    """
    if not isinstance(resource, dict):
        return None

    # direct id
    if "id" in resource and isinstance(resource["id"], str) and resource["id"]:
        return resource["id"]

    # search identifiers
    identifiers = resource.get("identifier")
    if isinstance(identifiers, list):
        for ident in identifiers:
            if isinstance(ident, dict):
                val = ident.get("value")
                if isinstance(val, str) and val:
                    return val

    return None
