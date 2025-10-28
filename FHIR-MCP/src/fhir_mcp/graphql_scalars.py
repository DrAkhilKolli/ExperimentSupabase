"""
GraphQL scalar types shared across modules.

This module prevents circular imports by providing common scalar types
that can be imported by both schema and subscription modules.
"""

import strawberry
from datetime import datetime


@strawberry.scalar(
    serialize=lambda v: v,
    parse_value=lambda v: v,
    description="JSON scalar type for flexible FHIR content"
)
class JSON:
    """Custom JSON scalar type for arbitrary FHIR data structures."""
    pass


@strawberry.scalar(
    serialize=lambda v: v.isoformat() if isinstance(v, datetime) else v,
    parse_value=lambda v: datetime.fromisoformat(v) if isinstance(v, str) else v,
    description="DateTime scalar for FHIR date/time values"
)
class DateTime:
    """DateTime scalar for FHIR temporal data."""
    pass
