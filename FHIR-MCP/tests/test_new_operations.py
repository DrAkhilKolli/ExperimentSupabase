"""
Unit tests for newly implemented FHIR operations.
Tests for: Composition, MedicationDispense, MedicationStatement, 
EvidenceReport, RiskAssessment, Invoice, ChargeItem
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from typing import Dict, Any


# ===== Composition Tests =====

class TestCompositionOperations:
    """Test Composition resource operations."""

    @pytest.mark.asyncio
    async def test_create_composition(self):
        """Test creating a Composition resource."""
        from src.fhir_mcp.tools.core import create_composition
        
        payload = {
            "status": "final",
            "type": {"coding": [{"system": "http://loinc.org", "code": "11488-4"}]},
            "subject": {"reference": "Patient/123"},
            "date": "2025-10-15T10:00:00Z",
            "author": [{"reference": "Practitioner/456"}],
            "title": "Discharge Summary"
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "Composition", "id": "comp-1", **payload}
            result = await create_composition(payload)
            
            assert result["resourceType"] == "Composition"
            assert result["id"] == "comp-1"
            mock_post.assert_called_once_with("Composition", payload)

    @pytest.mark.asyncio
    async def test_search_compositions(self):
        """Test searching Composition resources."""
        from src.fhir_mcp.tools.core import search_compositions
        
        payload = {"patient": "Patient/123", "status": "final"}
        
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [
                    {"resource": {"resourceType": "Composition", "id": "comp-1"}},
                    {"resource": {"resourceType": "Composition", "id": "comp-2"}}
                ]
            }
            result = await search_compositions(payload)
            
            assert "compositions" in result
            assert len(result["compositions"]) == 2

    @pytest.mark.asyncio
    async def test_read_composition(self):
        """Test reading a Composition resource."""
        from src.fhir_mcp.tools.core import read_composition
        
        with patch('src.fhir_mcp.tools.core.read_resource', new_callable=AsyncMock) as mock_read:
            mock_read.return_value = {"resourceType": "Composition", "id": "comp-1"}
            result = await read_composition("comp-1")
            
            assert result["id"] == "comp-1"
            mock_read.assert_called_once_with("Composition", "comp-1")

    @pytest.mark.asyncio
    async def test_update_composition(self):
        """Test updating a Composition resource."""
        from src.fhir_mcp.tools.core import update_composition
        
        payload = {"status": "amended"}
        
        with patch('src.fhir_mcp.tools.core.update_resource', new_callable=AsyncMock) as mock_update:
            mock_update.return_value = {"resourceType": "Composition", "id": "comp-1", **payload}
            result = await update_composition("comp-1", payload)
            
            assert result["status"] == "amended"

    @pytest.mark.asyncio
    async def test_delete_composition(self):
        """Test deleting a Composition resource."""
        from src.fhir_mcp.tools.core import delete_composition
        
        with patch('src.fhir_mcp.tools.core.delete_resource', new_callable=AsyncMock) as mock_delete:
            await delete_composition("comp-1")
            mock_delete.assert_called_once_with("Composition", "comp-1")


# ===== MedicationDispense Tests =====

class TestMedicationDispenseOperations:
    """Test MedicationDispense resource operations."""

    @pytest.mark.asyncio
    async def test_create_medication_dispense(self):
        """Test creating a MedicationDispense resource."""
        from src.fhir_mcp.tools.core import create_medication_dispense
        
        payload = {
            "status": "completed",
            "medicationCodeableConcept": {"coding": [{"system": "http://www.nlm.nih.gov/research/umls/rxnorm", "code": "1049502"}]},
            "subject": {"reference": "Patient/123"},
            "whenHandedOver": "2025-10-15T14:00:00Z"
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "MedicationDispense", "id": "md-1", **payload}
            result = await create_medication_dispense(payload)
            
            assert result["resourceType"] == "MedicationDispense"
            assert result["status"] == "completed"

    @pytest.mark.asyncio
    async def test_search_medication_dispenses(self):
        """Test searching MedicationDispense resources."""
        from src.fhir_mcp.tools.core import search_medication_dispenses
        
        payload = {"patient": "Patient/123", "status": "completed"}
        
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [{"resource": {"resourceType": "MedicationDispense", "id": "md-1"}}]
            }
            result = await search_medication_dispenses(payload)
            
            assert "medicationDispenses" in result
            assert len(result["medicationDispenses"]) == 1


# ===== MedicationStatement Tests =====

class TestMedicationStatementOperations:
    """Test MedicationStatement resource operations."""

    @pytest.mark.asyncio
    async def test_create_medication_statement(self):
        """Test creating a MedicationStatement resource."""
        from src.fhir_mcp.tools.core import create_medication_statement
        
        payload = {
            "status": "active",
            "medicationCodeableConcept": {"coding": [{"system": "http://www.nlm.nih.gov/research/umls/rxnorm", "code": "1049502"}]},
            "subject": {"reference": "Patient/123"},
            "effectiveDateTime": "2025-10-15"
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "MedicationStatement", "id": "ms-1", **payload}
            result = await create_medication_statement(payload)
            
            assert result["resourceType"] == "MedicationStatement"
            assert result["status"] == "active"

    @pytest.mark.asyncio
    async def test_search_medication_statements(self):
        """Test searching MedicationStatement resources."""
        from src.fhir_mcp.tools.core import search_medication_statements
        
        payload = {"patient": "Patient/123"}
        
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [{"resource": {"resourceType": "MedicationStatement", "id": "ms-1"}}]
            }
            result = await search_medication_statements(payload)
            
            assert "medicationStatements" in result


# ===== EvidenceReport Tests =====

class TestEvidenceReportOperations:
    """Test EvidenceReport resource operations."""

    @pytest.mark.asyncio
    async def test_create_evidence_report(self):
        """Test creating an EvidenceReport resource."""
        from src.fhir_mcp.tools.core import create_evidence_report
        
        payload = {
            "status": "active",
            "title": "Clinical Trial Results",
            "url": "http://example.org/evidence-report/1"
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "EvidenceReport", "id": "er-1", **payload}
            result = await create_evidence_report(payload)
            
            assert result["resourceType"] == "EvidenceReport"
            assert result["title"] == "Clinical Trial Results"

    @pytest.mark.asyncio
    async def test_search_evidence_reports(self):
        """Test searching EvidenceReport resources."""
        from src.fhir_mcp.tools.core import search_evidence_reports
        
        payload = {"status": "active"}
        
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [{"resource": {"resourceType": "EvidenceReport", "id": "er-1"}}]
            }
            result = await search_evidence_reports(payload)
            
            assert "evidenceReports" in result


# ===== RiskAssessment Tests =====

class TestRiskAssessmentOperations:
    """Test RiskAssessment resource operations."""

    @pytest.mark.asyncio
    async def test_create_risk_assessment(self):
        """Test creating a RiskAssessment resource."""
        from src.fhir_mcp.tools.core import create_risk_assessment
        
        payload = {
            "status": "final",
            "subject": {"reference": "Patient/123"},
            "prediction": [{"outcome": {"text": "Heart Attack"}, "probability": 0.3}]
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "RiskAssessment", "id": "ra-1", **payload}
            result = await create_risk_assessment(payload)
            
            assert result["resourceType"] == "RiskAssessment"
            assert result["status"] == "final"

    @pytest.mark.asyncio
    async def test_search_risk_assessments(self):
        """Test searching RiskAssessment resources."""
        from src.fhir_mcp.tools.core import search_risk_assessments
        
        payload = {"patient": "Patient/123"}
        
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [{"resource": {"resourceType": "RiskAssessment", "id": "ra-1"}}]
            }
            result = await search_risk_assessments(payload)
            
            assert "riskAssessments" in result


# ===== Invoice Tests =====

class TestInvoiceOperations:
    """Test Invoice resource operations."""

    @pytest.mark.asyncio
    async def test_create_invoice(self):
        """Test creating an Invoice resource."""
        from src.fhir_mcp.tools.core import create_invoice
        
        payload = {
            "status": "issued",
            "subject": {"reference": "Patient/123"},
            "date": "2025-10-15"
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "Invoice", "id": "inv-1", **payload}
            result = await create_invoice(payload)
            
            assert result["resourceType"] == "Invoice"
            assert result["status"] == "issued"

    @pytest.mark.asyncio
    async def test_search_invoices(self):
        """Test searching Invoice resources."""
        from src.fhir_mcp.tools.core import search_invoices
        
        payload = {"patient": "Patient/123"}
        
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [{"resource": {"resourceType": "Invoice", "id": "inv-1"}}]
            }
            result = await search_invoices(payload)
            
            assert "invoices" in result


# ===== ChargeItem Tests =====

class TestChargeItemOperations:
    """Test ChargeItem resource operations."""

    @pytest.mark.asyncio
    async def test_create_charge_item(self):
        """Test creating a ChargeItem resource."""
        from src.fhir_mcp.tools.core import create_charge_item
        
        payload = {
            "status": "billable",
            "code": {"coding": [{"system": "http://example.org/charges", "code": "12345"}]},
            "subject": {"reference": "Patient/123"}
        }
        
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = {"resourceType": "ChargeItem", "id": "ci-1", **payload}
            result = await create_charge_item(payload)
            
            assert result["resourceType"] == "ChargeItem"
            assert result["status"] == "billable"

    @pytest.mark.asyncio
    async def test_search_charge_items(self):
        """Test searching ChargeItem resources."""
        from src.fhir_mcp.tools.core import search_charge_items
        
        payload = {"patient": "Patient/123"}
        
        with patch('src.fhir_mcp.tools.core.fhir_get', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "resourceType": "Bundle",
                "entry": [{"resource": {"resourceType": "ChargeItem", "id": "ci-1"}}]
            }
            result = await search_charge_items(payload)
            
            assert "chargeItems" in result


# ===== Schema Validation Tests =====

class TestNewSchemas:
    """Test schema validation for new resources."""

    def test_composition_schema_validation(self):
        """Test Composition schema validation."""
        from src.fhir_mcp.schemas.clinical import CreateCompositionInput
        
        valid_data = {
            "status": "final",
            "type": {"coding": [{"system": "http://loinc.org", "code": "11488-4"}]},
            "date": "2025-10-15T10:00:00Z",
            "author": [{"reference": "Practitioner/456"}],
            "title": "Test Document"
        }
        
        schema = CreateCompositionInput(**valid_data)
        assert schema.status == "final"
        assert schema.title == "Test Document"

    def test_medication_dispense_schema_validation(self):
        """Test MedicationDispense schema validation."""
        from src.fhir_mcp.schemas.medication import CreateMedicationDispenseInput
        
        valid_data = {
            "status": "completed",
            "medicationCodeableConcept": {"text": "Aspirin 100mg"}
        }
        
        schema = CreateMedicationDispenseInput(**valid_data)
        assert schema.status == "completed"

    def test_risk_assessment_schema_validation(self):
        """Test RiskAssessment schema validation."""
        from src.fhir_mcp.schemas.clinical import CreateRiskAssessmentInput
        
        valid_data = {
            "status": "final",
            "subject": {"reference": "Patient/123"}
        }
        
        schema = CreateRiskAssessmentInput(**valid_data)
        assert schema.status == "final"

    def test_invoice_schema_validation(self):
        """Test Invoice schema validation."""
        from src.fhir_mcp.schemas.financial import CreateInvoiceInput
        
        valid_data = {
            "status": "issued"
        }
        
        schema = CreateInvoiceInput(**valid_data)
        assert schema.status == "issued"


# ===== Integration Tests =====

class TestNewOperationsIntegration:
    """Integration tests for new operations."""

    @pytest.mark.asyncio
    async def test_composition_workflow(self):
        """Test complete Composition workflow."""
        from src.fhir_mcp.tools.core import (
            create_composition, read_composition, 
            update_composition, delete_composition
        )
        
        # Mock all operations
        with patch('src.fhir_mcp.tools.core.fhir_post', new_callable=AsyncMock) as mock_post, \
             patch('src.fhir_mcp.tools.core.read_resource', new_callable=AsyncMock) as mock_read, \
             patch('src.fhir_mcp.tools.core.update_resource', new_callable=AsyncMock) as mock_update, \
             patch('src.fhir_mcp.tools.core.delete_resource', new_callable=AsyncMock) as mock_delete:
            
            # Create
            mock_post.return_value = {"id": "comp-1", "status": "preliminary"}
            created = await create_composition({"status": "preliminary", "type": {}, "date": "", "author": [], "title": ""})
            assert created["id"] == "comp-1"
            
            # Read
            mock_read.return_value = {"id": "comp-1", "status": "preliminary"}
            read = await read_composition("comp-1")
            assert read["status"] == "preliminary"
            
            # Update
            mock_update.return_value = {"id": "comp-1", "status": "final"}
            updated = await update_composition("comp-1", {"status": "final"})
            assert updated["status"] == "final"
            
            # Delete
            await delete_composition("comp-1")
            mock_delete.assert_called_once()

    def test_all_new_schemas_importable(self):
        """Test that all new schemas can be imported."""
        from src.fhir_mcp.schemas.clinical import (
            CreateCompositionInput, SearchCompositionInput,
            CreateRiskAssessmentInput, SearchRiskAssessmentInput
        )
        from src.fhir_mcp.schemas.medication import (
            CreateMedicationDispenseInput, SearchMedicationDispenseInput,
            CreateMedicationStatementInput, SearchMedicationStatementInput
        )
        from src.fhir_mcp.schemas.research import (
            CreateEvidenceReportInput, SearchEvidenceReportInput
        )
        from src.fhir_mcp.schemas.financial import (
            CreateInvoiceInput, SearchInvoiceInput,
            CreateChargeItemInput, SearchChargeItemInput
        )
        
        # If we get here, all imports succeeded
        assert True

    def test_all_new_operations_defined(self):
        """Test that all new operations are defined in core."""
        from src.fhir_mcp.tools import core
        
        expected_operations = [
            'create_composition', 'search_compositions', 'read_composition', 
            'update_composition', 'delete_composition',
            'create_medication_dispense', 'search_medication_dispenses', 
            'read_medication_dispense', 'update_medication_dispense', 'delete_medication_dispense',
            'create_medication_statement', 'search_medication_statements', 
            'read_medication_statement', 'update_medication_statement', 'delete_medication_statement',
            'create_evidence_report', 'search_evidence_reports', 
            'read_evidence_report', 'update_evidence_report', 'delete_evidence_report',
            'create_risk_assessment', 'search_risk_assessments', 
            'read_risk_assessment', 'update_risk_assessment', 'delete_risk_assessment',
            'create_invoice', 'search_invoices', 
            'read_invoice', 'update_invoice', 'delete_invoice',
            'create_charge_item', 'search_charge_items', 
            'read_charge_item', 'update_charge_item', 'delete_charge_item',
        ]
        
        for op in expected_operations:
            assert hasattr(core, op), f"Operation {op} not found in core module"
