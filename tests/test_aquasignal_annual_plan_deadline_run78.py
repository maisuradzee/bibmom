from __future__ import annotations

import json
import unittest
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.annual_plan_deadline import AnnualPlanDeadlineStatus, assess_annual_plan_deadline

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "data/noema-006/annual-plan-deadline-status-2026-11-29.json"
SCHEMA = ROOT / "data/noema-006/annual-plan-deadline-status-2026-11-29.schema.json"


class AnnualPlanDeadlineRun78Tests(unittest.TestCase):
    def test_2026_11_29_snapshot_is_upcoming_and_not_a_non_submission_finding(self):
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
        assessment = assess_annual_plan_deadline(
            as_of=date.fromisoformat(record["as_of"]),
            due_date=date.fromisoformat(record["due_date"]),
        )
        self.assertEqual(record["as_of"], "2026-11-29")
        self.assertEqual(record["due_date"], "2026-12-01")
        self.assertEqual(assessment.status, AnnualPlanDeadlineStatus.UPCOMING)
        self.assertEqual(record["submission_evidence_status"], "not_verified")
        self.assertEqual(record["legal_compliance_conclusion"], "not_assessed")
        self.assertFalse(record["public_release_deadline_specified"])
        self.assertFalse(record["source"]["annex_downloaded_or_inspected"])


if __name__ == "__main__":
    unittest.main()
