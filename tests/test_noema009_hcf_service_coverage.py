from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/jmp-hcf-2026-coverage-2026-11-30.json"
SCHEMA = ROOT / "data/noema-009/jmp-hcf-2026-coverage-2026-11-30.schema.json"
sys.path.insert(0, str(ROOT / "scripts"))

from reproduce_noema009_hcf_coverage import validate_record  # noqa: E402


class NOEMA009HCFServiceCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_closed_schema_and_frozen_record(self):
        self.validator.validate(self.record)
        self.assertEqual(validate_record()["record_id"], self.record["record_id"])

    def test_country_and_region_coverage_remain_service_specific(self):
        c = self.record["coverage"]
        self.assertEqual(c["countries_with_estimates"], {
            "water": 84, "sanitation": 70, "hygiene": 67,
            "environmental_cleaning": 54, "waste_management": 79,
        })
        self.assertEqual(c["sdg_regions_with_estimates"], {
            "water": 3, "sanitation": 3, "hygiene": 3,
            "environmental_cleaning": 2, "waste_management": 4,
        })

    def test_environmental_cleaning_population_coverage_is_unknown_not_zero(self):
        self.assertIsNone(self.record["coverage"]["global_population_covered_pct"]["environmental_cleaning"])

    def test_other_population_coverage_values_match_official_page(self):
        self.assertEqual(self.record["coverage"]["global_population_covered_pct"], {
            "water": 52, "sanitation": 48, "hygiene": 46,
            "environmental_cleaning": None, "waste_management": 52,
        })

    def test_schema_rejects_false_cleaning_coverage(self):
        altered = copy.deepcopy(self.record)
        altered["coverage"]["global_population_covered_pct"]["environmental_cleaning"] = 40
        with self.assertRaises(ValidationError):
            self.validator.validate(altered)

    def test_schema_rejects_merged_denominators(self):
        altered = copy.deepcopy(self.record)
        altered["coverage"]["countries_with_estimates"]["sanitation"] = 84
        with self.assertRaises(ValidationError):
            self.validator.validate(altered)

    def test_no_workbook_reproduction_is_claimed(self):
        self.assertTrue(self.record["interpretation"]["REPRODUCED_RESULT"].startswith("Not claimed"))


if __name__ == "__main__":
    unittest.main()
