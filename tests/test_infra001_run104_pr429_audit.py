from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Infra001Run104Pr429AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((ROOT / "data/infra-001/run104-pr429-audit.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((ROOT / "data/infra-001/run104-pr429-audit.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema).validate(self.snapshot)

    def test_exact_current_main_comparison_is_diverged(self):
        pr = self.snapshot["pull_request"]
        self.assertEqual(self.snapshot["main_sha"], "b4fda23c3b1f2e5e8448f70341ae25cec6a949c3")
        self.assertEqual(pr["head_sha"], "0b2116c3c6109b398ac5ee450e8ae32dd79c5039")
        self.assertEqual(pr["merge_base_sha"], "50aac5e905fcf09b13c433acd82824d56c5d9231")
        self.assertEqual((pr["ahead_by"], pr["behind_by"]), (14, 446))
        self.assertEqual(pr["changed_files"], 8)
        self.assertFalse(pr["mergeable"])
        self.assertEqual(pr["submitted_review_count"], 0)

    def test_previous_main_comparisons_are_preserved(self):
        previous = self.snapshot["previous_comparisons"]
        self.assertEqual((previous[0]["ahead_by"], previous[0]["behind_by"]), (14, 422))
        self.assertEqual(previous[0]["observed_after_merge_of_pr"], 485)
        self.assertEqual((previous[1]["ahead_by"], previous[1]["behind_by"]), (14, 406))
        self.assertEqual(previous[1]["observed_after_merge_of_pr"], 484)

    def test_stale_protection_readback_is_not_presented_as_current(self):
        protection = self.snapshot["branch_protection"]
        self.assertFalse(protection["current_owner_readback_available"])
        self.assertEqual(protection["last_recorded_readback"]["source_run"], "Run102")
        self.assertFalse(protection["last_recorded_readback"]["protected"])
        self.assertIn("stale", protection["interpretation"])

    def test_restore_assurance_remains_unproven_and_pr_stays_open(self):
        assurance = self.snapshot["restore_assurance"]
        self.assertFalse(assurance["independent_security_review_completed"])
        self.assertFalse(assurance["clean_host_restore_drill_completed"])
        self.assertFalse(assurance["external_trust_and_anti_rollback_verified"])
        self.assertFalse(assurance["production_restore_performed"])
        self.assertEqual(self.snapshot["decision"], "keep_open_unmerged")


if __name__ == "__main__":
    unittest.main()
