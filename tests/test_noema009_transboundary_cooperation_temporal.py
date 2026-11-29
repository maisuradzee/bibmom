from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/georgia-transboundary-cooperation-followup-2026-11-29.json"
SCHEMA = ROOT / "data/noema-009/georgia-transboundary-cooperation-followup.schema.json"


class GeorgiaTransboundaryTemporalEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_unique_source_ids(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])
        ids = [item["id"] for item in self.record["sources"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_2023_zero_remains_historical_not_current(self):
        baseline = self.record["baseline_indicator"]
        self.assertEqual((baseline["value"], baseline["reference_period"]), (0, "2023"))
        self.assertIn("not a current", baseline["interpretation"])
        self.assertIsNone(self.record["indicator_update"]["new_value"])
        self.assertFalse(self.record["indicator_update"]["recalculation_permitted"])

    def test_official_sources_keep_the_mou_signing_date_discrepancy(self):
        event = next(item for item in self.record["post_baseline_developments"] if item["id"] == "KHRAMI-DEBEDA-MOU-2025")
        self.assertEqual(event["date_reported_by_unece"], "2025-12-03")
        self.assertEqual(event["date_reported_by_nea"], "2025-12-04")
        self.assertIn("preserves both", event["date_discrepancy"])

    def test_all_four_operational_criteria_are_separately_unverified(self):
        criteria = {item["id"]: item for item in self.record["operational_criteria"]}
        self.assertEqual(set(criteria), {"joint_body", "annual_formal_communication", "joint_coordinated_plans", "annual_data_exchange"})
        self.assertTrue(all(item["status"] == "not_verified" for item in criteria.values()))

    def test_2026_implementation_evidence_is_not_a_new_indicator_value(self):
        event = next(item for item in self.record["post_baseline_developments"] if item["id"] == "UNECE-WG2-2026-05")
        self.assertIn("joint monitoring activities", event["reported_progress"])
        self.assertIsNone(self.record["indicator_update"]["new_value"])
        self.assertIn("all four operational criteria", self.record["indicator_update"]["reason"])

    def test_fourth_reporting_round_status_is_not_inferred(self):
        event = next(item for item in self.record["post_baseline_developments"] if item["id"] == "SDG652-FOURTH-REPORTING-ROUND-2026")
        self.assertEqual(event["submission_deadline"], "2026-06-30")
        self.assertEqual(event["national_georgia_report_publication"], "not_verified")
        self.assertIn("no conclusion", event["note"])

    def test_no_sensitive_data_is_present(self):
        self.assertEqual(self.record["privacy"], {
            "personal_data_included": False,
            "private_operational_data_included": False,
            "exact_site_coordinates_included": False,
            "raw_measurements_included": False,
        })


if __name__ == "__main__":
    unittest.main()
