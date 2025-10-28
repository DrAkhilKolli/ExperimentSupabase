import unittest

from fhir_mcp.utils import extract_patient_id


class TestUtils(unittest.TestCase):
    def test_extract_id_from_top_level(self):
        resource = {"resourceType": "Patient", "id": "patient-123"}
        self.assertEqual(extract_patient_id(resource), "patient-123")

    def test_extract_id_from_identifier_value(self):
        resource = {
            "resourceType": "Patient",
            "identifier": [{"system": "urn:mrn", "value": "MRN-999"}],
        }
        self.assertEqual(extract_patient_id(resource), "MRN-999")

    def test_extract_id_missing(self):
        resource = {"resourceType": "Patient"}
        self.assertIsNone(extract_patient_id(resource))


if __name__ == "__main__":
    unittest.main()
