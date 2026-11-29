from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Infra001Run103Pr429AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((ROOT / "data/infra-001/run103-pr429-audit.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((ROOT / "data/infra-001/run103-pr429-audit.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema).validate(self.snapshot)

    def test_current_main_comparison_is_exact_and_diverged(self):
        pr = self.snapshot["pull_request"]
        self.assertEqual(self.snapshot["main_sha"], "b7733454a6bf963263e530b233206d780749c877")
        self.assertEqual(pr["head_sha"], "0b2116c3c6109b398ac5ee450e8ae32dd79c5039")
        self.assertEqual(pr["merge_base_sha"], "50aac5e905fcf09b13c433acd82824d56c5d9231")
        self.assertEqual((pr["ahead_by"], pr["behind_by"]), (14, 406))
        previous = self.snapshot["previous_comparisons"][0]
        self.assertEqual(previous["main_sha"], "8909810806593c7c0234242ae8ce7f880a8c2194")
        self.assertEqual((previous["ahead_by"], previous["behind_by"]), (14, 399))
        self.assertEqual(pr["comparison_status"], "diverged")
        self.assertFalse(pr["mergeable"])
        self.assertEqual(pr["submitted_review_count"], 0)

    def test_last_known_protection_readback_is_not_current_owner_verification(self):
        protection = self.snapshot["branch_protection"]
        self.assertFalse(protection["current_owner_readback_available"])
        self.assertEqual(protection["last_recorded_readback"]["source_run"], "Run102")
        self.assertFalse(protection["last_recorded_readback"]["protected"])
        self.assertEqual(protection["last_recorded_readback"]["detailed_classic_endpoint_http_status"], 403)

    def test_restore_assurance_is_not_overclaimed(self):
        assurance = self.snapshot["restore_assurance"]
        self.assertFalse(assurance["independent_security_review_completed"])
        self.assertFalse(assurance["clean_host_restore_drill_completed"])
        self.assertFalse(assurance["external_trust_and_anti_rollback_verified"])
        self.assertFalse(assurance["production_restore_performed"])
        self.assertEqual(self.snapshot["decision"], "keep_open_unmerged")


if __name__ == "__main__":
    unittest.main()
