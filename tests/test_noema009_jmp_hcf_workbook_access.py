from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/jmp-hcf-2026-workbook-access-2026-11-30.json"
SCHEMA = ROOT / "data/noema-009/jmp-hcf-2026-workbook-access-2026-11-30.schema.json"


class NOEMA009JMPHCFWorkbookAccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_metadata_snapshot_matches_closed_schema(self):
        self.validator.validate(self.record)

    def test_workbook_payload_is_explicitly_not_retrieved(self):
        retrieval = self.record["retrieval"]
        self.assertFalse(retrieval["raw_bytes_retrieved"])
        self.assertEqual(retrieval["bytes_received"], 0)
        self.assertIsNone(retrieval["sha256"])
        self.assertIsNone(retrieval["workbook_row_count"])
        self.assertFalse(retrieval["georgia_country_rows_verified"])

    def test_dataset_specific_license_is_pinned_to_catalogue_notice(self):
        source = self.record["source"]
        self.assertEqual(source["dataset_license"], "CC BY 3.0 IGO")
        self.assertEqual(source["license_notice_url"], source["dataset_catalogue_url"])

    def test_global_service_denominators_are_kept_separate(self):
        coverage = self.record["global_summary"]["countries_with_estimates"]
        self.assertEqual(coverage, {
            "water": 84,
            "sanitation": 70,
            "hygiene": 67,
            "environmental_cleaning": 54,
            "waste_management": 79,
        })
        self.assertEqual(len(set(coverage.values())), 5)

    def test_no_workbook_reproduction_is_claimed(self):
        self.assertTrue(self.record["interpretation"]["REPRODUCED_RESULT"].startswith("Not claimed"))

    def test_schema_rejects_a_fabricated_hash(self):
        altered = json.loads(json.dumps(self.record))
        altered["retrieval"]["sha256"] = "0" * 64
        with self.assertRaises(ValidationError):
            self.validator.validate(altered)

    def test_schema_rejects_unretrieved_rows(self):
        altered = json.loads(json.dumps(self.record))
        altered["retrieval"]["workbook_row_count"] = 100
        with self.assertRaises(ValidationError):
            self.validator.validate(altered)


if __name__ == "__main__":
    unittest.main()
