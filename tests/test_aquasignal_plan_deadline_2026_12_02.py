from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/aquasignal/monitoring-plan-2027-decree447-2026-12-02.json"
SCHEMA = ROOT / "data/aquasignal/monitoring-plan-2027-decree447-2026-12-02.schema.json"


class AquaSignalPlanDeadline20261202Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(
            self.schema, format_checker=FormatChecker()
        ).validate(self.record)

    def test_deadline_elapsed_without_claiming_non_submission(self):
        plan = self.record["annual_plan"]
        self.assertEqual(self.record["snapshot_date"], "2026-12-02")
        self.assertEqual(plan["submission_deadline"], "2026-12-01")
        self.assertEqual(plan["deadline_state"], "elapsed_not_verified")
        self.assertEqual(plan["submission_status"], "not_verified")
        self.assertIn("not evidence", plan["important_distinction"].lower())
        self.assertIn("not submitted", plan["important_distinction"].lower())

    def test_approval_publication_and_implementation_are_independent(self):
        plan = self.record["annual_plan"]
        self.assertEqual(plan["ministerial_approval_status"], "not_verified")
        self.assertEqual(plan["publication_status"], "not_verified")
        self.assertEqual(plan["implementation_status"], "not_verified")

    def test_decree_source_is_the_deadline_basis(self):
        source = self.record["sources"][0]
        self.assertEqual(source["url"], "https://matsne.gov.ge/ka/document/view/7000572")
        self.assertIn("3(2)(a)", source["article_references"])
        self.assertEqual(source["accessed_at"], "2026-12-02")

    def test_deadline_state_does_not_imply_water_quality_or_station_operation(self):
        text = " ".join(self.record["limitations"]).lower()
        self.assertIn("water quality", text)
        self.assertIn("station operation", text)
        self.assertEqual(
            self.record["interpretation"]["claim_of_submission_or_approval_permitted"],
            False,
        )


if __name__ == "__main__":
    unittest.main()
