from __future__ import annotations
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-006" / "water-monitoring-plan-milestones-2027-run130-2026-11-30.json"
SCHEMA = ROOT / "data" / "noema-006" / "water-monitoring-plan-milestones-2027-run130-2026-11-30.schema.json"
SCRIPT = ROOT / "scripts" / "reproduce_noema006_2027_plan_milestones.py"
class AquaSignal2027PlanMilestoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_closed_schema_and_frozen_snapshot(self):
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(list(self.validator.iter_errors(self.record)), [])

    def test_five_milestones_are_separate_and_unverified(self):
        expected = {"submission", "ministerial_approval", "public_release", "implementation", "monitoring_data_access"}
        self.assertEqual(set(self.record["milestones"]), expected)
        for item in self.record["milestones"].values():
            self.assertEqual(item["status"], "unverified")
            self.assertIsNone(item["evidence"])

    def test_deadline_is_upcoming_at_snapshot_not_a_non_submission_claim(self):
        self.assertEqual(self.record["deadline"]["date"], "2026-12-01")
        self.assertEqual(self.record["deadline"]["status_at_snapshot"], "upcoming_at_snapshot")
        self.assertFalse(self.record["rules"]["absence_of_public_document_is_non_submission_evidence"])
        self.assertFalse(self.record["rules"]["deadline_expiry_alone_proves_non_submission"])

    def test_verified_milestone_requires_source_evidence(self):
        changed = copy.deepcopy(self.record)
        changed["milestones"]["submission"]["status"] = "verified"
        self.assertTrue(list(self.validator.iter_errors(changed)))

    def test_unverified_milestone_cannot_carry_unreviewed_evidence(self):
        changed = copy.deepcopy(self.record)
        changed["milestones"]["public_release"]["evidence"] = {"source_url": "https://example.org"}
        self.assertTrue(list(self.validator.iter_errors(changed)))

    def test_elapsed_deadline_does_not_infer_non_submission(self):
        changed = copy.deepcopy(self.record)
        changed["snapshot_date"] = "2026-12-02"
        changed["observed_at"] = "2026-12-02T10:00:00+04:00"
        changed["deadline"]["status_at_snapshot"] = "elapsed_at_snapshot"
        self.assertEqual(list(self.validator.iter_errors(changed)), [])
        self.assertTrue(all(item["status"] == "unverified" for item in changed["milestones"].values()))
        self.assertFalse(changed["rules"]["absence_of_public_document_is_non_submission_evidence"])
        self.assertFalse(changed["rules"]["deadline_expiry_alone_proves_non_submission"])

    def test_frozen_reproducer(self):
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), "--check"],
            cwd=ROOT, check=True, capture_output=True, text=True, timeout=30,
        )
        self.assertIn("AquaSignal 2027 plan milestone snapshot reproduction OK", completed.stdout)

if __name__ == "__main__":
    unittest.main()
