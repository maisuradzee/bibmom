from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/georgia-healthcare-wash-2025-2026-11-30.json"
DATA_SCHEMA = ROOT / "data/noema-009/georgia-healthcare-wash-2025-2026-11-30.schema.json"
FACILITY_SCHEMA = ROOT / "data/noema-009/healthcare-facility-wash-observation.schema.json"


class NOEMA009GeorgiaHealthcareWASH2025Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.data_schema = json.loads(DATA_SCHEMA.read_text(encoding="utf-8"))
        cls.facility_schema = json.loads(FACILITY_SCHEMA.read_text(encoding="utf-8"))

    def test_country_estimates_match_closed_schema(self):
        Draft202012Validator.check_schema(self.data_schema)
        Draft202012Validator(self.data_schema, format_checker=FormatChecker()).validate(self.record)

    def test_rural_urban_gaps_reproduce_from_published_rounded_values(self):
        for service, values in self.record["service_estimates"].items():
            urban = values["basic_service_pct"]["urban"]
            rural = values["basic_service_pct"]["rural"]
            self.assertEqual(urban - rural, self.record["rural_urban_basic_gap_pp"][service])

    def test_country_file_and_facility_denominator_are_explicitly_unverified(self):
        self.assertEqual(self.record["data_access"]["retrieval_status"], "not_retrieved")
        self.assertFalse(self.record["data_access"]["raw_bytes_retrieved"])
        self.assertIsNone(self.record["data_access"]["sha256"])
        self.assertIsNone(self.record["country_context"]["facility_count_denominator"])
        self.assertFalse(self.record["data_access"]["source_inventory_verified"])

    def test_reference_year_is_not_misrepresented_as_observation_year(self):
        self.assertIn("does not establish", self.record["methodology"]["reference_year_note"])
        self.assertIn("observation", self.record["methodology"]["reference_year_note"])

    def test_definitions_preserve_service_ladder_meaning(self):
        definitions = self.record["service_definitions"]
        self.assertIn("menstrual", definitions["sanitation"].lower())
        self.assertIn("training", definitions["environmental_cleaning"].lower())
        self.assertIn("three bins", definitions["waste_management"].lower())
        self.assertIn("general purposes", definitions["water"].lower())

    def test_facility_schema_accepts_only_synthetic_privacy_safe_example(self):
        Draft202012Validator.check_schema(self.facility_schema)
        validator = Draft202012Validator(self.facility_schema, format_checker=FormatChecker())
        example = {
                "schema_version": 1,
                "record_status": "synthetic_example_only",
                "facility_ref": "hmac:v1:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
                "reference_period": {
                        "start_date": "2025-01-01",
                        "end_date": "2025-12-31"
                },
                "facility_type": "hospital",
                "ownership": "government",
                "geography": {
                        "region_code": "SYN-REGION-01",
                        "municipality_code": "SYN-MUN-001",
                        "settlement_type": "rural"
                },
                "service_domain": "water",
                "indicator_id": "wat_basic",
                "numerator": 4,
                "denominator": 10,
                "coverage_pct": 40,
                "measurement_date": "2025-12-31",
                "source": {
                        "source_type": "synthetic_example",
                        "source_uri": null,
                        "source_sha256": null,
                        "rights_status": "not_applicable",
                        "methodology_version": "synthetic-v0.1",
                        "retrieved_at": null
                },
                "review": {
                        "status": "unreviewed",
                        "reviewer_role": "synthetic_test",
                        "reviewed_at": null
                },
                "privacy": {
                        "patient_level_data": false,
                        "direct_identifiers": false,
                        "exact_coordinates": false,
                        "facility_name_stored": false
                }
        }
        validator.validate(example)
        self.assertAlmostEqual(100 * example["numerator"] / example["denominator"], example["coverage_pct"], places=8)

        patient_leak = copy.deepcopy(example)
        patient_leak["patient_name"] = "synthetic"
        with self.assertRaises(ValidationError):
            validator.validate(patient_leak)

        exact_location = copy.deepcopy(example)
        exact_location["geography"]["latitude"] = 41.0
        with self.assertRaises(ValidationError):
            validator.validate(exact_location)

        privacy_leak = copy.deepcopy(example)
        privacy_leak["privacy"]["patient_level_data"] = True
        with self.assertRaises(ValidationError):
            validator.validate(privacy_leak)


    def test_observed_records_require_retrieved_source_hash_and_approved_rights(self):
        validator = Draft202012Validator(self.facility_schema, format_checker=FormatChecker())
        example = {
            "schema_version": 1,
            "record_status": "observed",
            "facility_ref": "hmac:v1:" + "a" * 64,
            "reference_period": {"start_date": "2025-01-01", "end_date": "2025-12-31"},
            "facility_type": "hospital",
            "ownership": "government",
            "geography": {"region_code": "GEO-IM", "municipality_code": "GEO-IM-001", "settlement_type": "rural"},
            "service_domain": "water",
            "indicator_id": "wat_basic",
            "numerator": 4,
            "denominator": 10,
            "coverage_pct": 40,
            "measurement_date": "2025-12-31",
            "source": {
                "source_type": "assessment",
                "source_uri": "https://example.invalid/test-only",
                "source_sha256": None,
                "rights_status": "approved",
                "methodology_version": "test-v1",
                "retrieved_at": "2025-12-31"
            },
            "review": {"status": "unreviewed", "reviewer_role": "test-only", "reviewed_at": None},
            "privacy": {"patient_level_data": False, "direct_identifiers": False, "exact_coordinates": False, "facility_name_stored": False}
        }
        with self.assertRaises(ValidationError):
            validator.validate(example)
        example["source"]["source_sha256"] = "0" * 64
        validator.validate(example)
        example["source"]["rights_status"] = "pending"
        with self.assertRaises(ValidationError):
            validator.validate(example)

    def test_no_facility_level_records_are_committed(self):
        self.assertEqual(self.record["research_status"], "preliminary")
        self.assertFalse(self.record["data_access"]["raw_bytes_retrieved"])


if __name__ == "__main__":
    unittest.main()
