"""Test error handling functionality."""
import pytest
from fhir_mcp.error_handling import (
    FHIROperationError,
    FHIRIssueSeverity,
    FHIRIssueType,
    create_operation_outcome
)

def test_fhir_operation_error_creation():
    """Test creating a FHIROperationError."""
    error = FHIROperationError(
        status_code=400,
        severity=FHIRIssueSeverity.ERROR,
        code=FHIRIssueType.INVALID,
        diagnostics="Test error"
    )
    
    assert error.status_code == 400
    assert error.severity == FHIRIssueSeverity.ERROR
    assert error.code == FHIRIssueType.INVALID
    assert error.diagnostics == "Test error"

def test_fhir_operation_error_with_examples():
    """Test FHIROperationError with validation examples."""
    error = FHIROperationError(
        status_code=400,
        severity=FHIRIssueSeverity.ERROR,
        code=FHIRIssueType.INVALID,
        diagnostics="Validation failed"
    )
    
    error.add_example(
        "Invalid format",
        {
            "correct": "2023-10-14",
            "incorrect": "14-10-2023"
        }
    )
    
    assert len(error.examples) == 1
    assert "correct" in error.examples[0]["example"]
    assert "incorrect" in error.examples[0]["example"]

def test_create_operation_outcome():
    """Test creating an OperationOutcome resource."""
    outcome = create_operation_outcome(
        severity=FHIRIssueSeverity.ERROR,
        code=FHIRIssueType.INVALID,
        diagnostics="Test error"
    )
    
    assert outcome["resourceType"] == "OperationOutcome"
    assert len(outcome["issue"]) == 1
    assert outcome["issue"][0]["severity"] == FHIRIssueSeverity.ERROR
    assert outcome["issue"][0]["code"] == FHIRIssueType.INVALID
    assert outcome["issue"][0]["diagnostics"] == "Test error"

def test_multiple_issues_operation_outcome():
    """Test OperationOutcome with multiple issues."""
    error = FHIROperationError(
        status_code=400,
        severity=FHIRIssueSeverity.ERROR,
        code=FHIRIssueType.INVALID,
        diagnostics="Multiple issues"
    )
    
    error.add_issue(
        severity=FHIRIssueSeverity.WARNING,
        code=FHIRIssueType.INCOMPLETE,
        diagnostics="Missing optional field"
    )
    
    outcome = error.to_operation_outcome()
    assert len(outcome["issue"]) == 2
    assert outcome["issue"][0]["severity"] == FHIRIssueSeverity.ERROR
    assert outcome["issue"][1]["severity"] == FHIRIssueSeverity.WARNING

def test_error_response_format():
    """Test error response format."""
    error = FHIROperationError(
        status_code=400,
        severity=FHIRIssueSeverity.ERROR,
        code=FHIRIssueType.INVALID,
        diagnostics="Validation error"
    )
    
    error.add_example(
        "Invalid date format",
        {"expected": "YYYY-MM-DD", "received": "DD-MM-YYYY"}
    )
    
    response = error.to_dict()
    assert response["status_code"] == 400
    assert "operation_outcome" in response
    assert "examples" in response