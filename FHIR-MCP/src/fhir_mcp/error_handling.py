from typing import Dict, Any, Optional, List, Union
from fastapi import HTTPException
from enum import Enum
from datetime import datetime
import json

class FHIRIssueSeverity(str, Enum):
    FATAL = "fatal"
    ERROR = "error"
    WARNING = "warning"
    INFORMATION = "information"

class FHIRIssueType(str, Enum):
    INVALID = "invalid"
    STRUCTURE = "structure"
    REQUIRED = "required"
    VALUE = "value"
    INVARIANT = "invariant"
    SECURITY = "security"
    LOGIN = "login"
    UNKNOWN = "unknown"
    EXPIRED = "expired"
    FORBIDDEN = "forbidden"
    PROCESSING = "processing"
    NOT_SUPPORTED = "not-supported"
    DUPLICATE = "duplicate"
    MULTIPLE_MATCHES = "multiple-matches"
    NOT_FOUND = "not-found"
    INCOMPLETE = "incomplete"

class FHIROperationError(HTTPException):
    """Custom exception for FHIR operation errors with examples"""
    
    def __init__(
        self,
        error: Union[Dict[str, Any], str] = None,
        status_code: int = 500,
        severity: Optional[FHIRIssueSeverity] = None,
        code: Optional[FHIRIssueType] = None, 
        diagnostics: Optional[str] = None,
        expression: Optional[List[str]] = None,
        examples: Optional[List[Dict[str, Any]]] = None
    ):
        # Set attributes based on direct parameters first if provided
        self.severity = severity if severity is not None else FHIRIssueSeverity.ERROR
        self.code = code if code is not None else FHIRIssueType.PROCESSING
        self.diagnostics = diagnostics

        # Override with values from error object if provided
        if error is not None:
            if isinstance(error, dict) and error.get("resourceType") == "OperationOutcome" and error.get("issue"):
                issue = error["issue"][0]  # Use first issue
                self.severity = FHIRIssueSeverity(issue.get("severity", self.severity))
                self.code = FHIRIssueType(issue.get("code", self.code))
                self.diagnostics = issue.get("diagnostics", str(error))
                if issue.get("code") == "not-found":
                    status_code = 404
            else:
                self.diagnostics = str(error)
        
        # Set final values and call parent constructor
        self.diagnostics = self.diagnostics or "Unknown error"
        self.expression = expression or []
        self.examples = examples or []
        super().__init__(status_code=status_code, detail=self.diagnostics)

    def add_example(self, description: str, example: Any) -> None:
        """Add an example fix to the error"""
        self.examples.append({
            "description": description,
            "example": example
        })

    def add_issue(self, severity: FHIRIssueSeverity, code: FHIRIssueType, diagnostics: str, expression: Optional[List[str]] = None) -> None:
        """Add an additional issue to the OperationOutcome"""
        if not hasattr(self, 'issues'):
            self.issues = []
        self.issues.append({
            'severity': severity,
            'code': code,
            'diagnostics': diagnostics,
            'expression': expression or []
        })

    def to_dict(self) -> Dict[str, Any]:
        """Convert the error to a dictionary format"""
        data = {
            "status_code": self.status_code,
            "operation_outcome": self.to_operation_outcome(),
            "primary_issue": {
                "severity": self.severity,
                "code": self.code,
                "diagnostics": self.diagnostics,
                "expression": self.expression
            },
            "examples": self.examples
        }
        if hasattr(self, 'issues'):
            data['additional_issues'] = self.issues
        return data

    def to_operation_outcome(self) -> Dict[str, Any]:
        """Convert error to FHIR OperationOutcome with examples"""
        issues = [{
            "severity": self.severity,
            "code": self.code,
            "diagnostics": self.diagnostics
        }]

        # Add primary expression if present
        if self.expression:
            issues[0]["expression"] = self.expression

        # Add any additional issues
        if hasattr(self, 'issues'):
            for issue in self.issues:
                issue_data = {
                    "severity": issue['severity'],
                    "code": issue['code'],
                    "diagnostics": issue['diagnostics']
                }
                if issue['expression']:
                    issue_data['expression'] = issue['expression']
                issues.append(issue_data)

        outcome = {
            "resourceType": "OperationOutcome",
            "issue": issues
        }

        # Add examples if present
        if self.examples:
            outcome["issue"][0]["details"] = {
                "text": "Example fixes:",
                "extension": [{
                    "url": "http://hl7.org/fhir/StructureDefinition/operationoutcome-example",
                    "extension": [
                        {
                            "url": "description",
                            "valueString": example["description"]
                        },
                        {
                            "url": "example",
                            "valueString": (
                                example["example"].strip() if isinstance(example["example"], str)
                                else json.dumps(example["example"], indent=2)
                            )
                        }
                    ]
                } for example in self.examples]
            }
            
        return outcome


def create_operation_outcome(
    severity: FHIRIssueSeverity,
    code: FHIRIssueType,
    diagnostics: str
) -> Dict[str, Any]:
    """Create a FHIR OperationOutcome resource"""
    return {
        "resourceType": "OperationOutcome",
        "issue": [{
            "severity": severity,
            "code": code,
            "diagnostics": diagnostics,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }]
    }
