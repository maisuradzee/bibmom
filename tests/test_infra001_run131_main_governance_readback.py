from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from reproduce_infra001_run131_main_governance_readback import validate_snapshot


class Infra001Run131MainGovernanceReadbackTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads((ROOT / "data/infra001/run131-main-governance-readback-2026-11-30.json").read_text(encoding="utf-8"))
        self.schema = json.loads((ROOT / "data/infra001/run131-main-governance-readback-2026-11-30.schema.json").read_text(encoding="utf-8"))

    def test_frozen_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.snapshot)
        validate_snapshot(self.snapshot)

    def test_main_protection_and_ruleset_readback_are_not_overstated(self):
        self.assertFalse(self.snapshot["main_branch"]["protected"])
        self.assertEqual(self.snapshot["repository_rulesets"], {"count": 0, "ids": []})
        self.assertEqual(self.snapshot["classic_branch_protection_endpoint"]["http_status"], 403)
        self.assertIn("not evidence", self.snapshot["classic_branch_protection_endpoint"]["interpretation"])

    def test_all_three_diverged_prs_remain_held_with_unknown_mergeability(self):
        expected = {429: (14, 1548), 358: (6, 1769), 558: (31, 346)}
        for pr in self.snapshot["pull_requests"]:
            self.assertEqual((pr["compare"]["ahead_by"], pr["compare"]["behind_by"]), expected[pr["number"]])
            self.assertEqual(pr["compare"]["status"], "diverged")
            self.assertIsNone(pr["mergeability"]["mergeable"])
            self.assertEqual(pr["mergeability"]["state"], "unknown")
        self.assertEqual(self.snapshot["decision"], "hold_all")

    def test_commented_review_is_not_approval(self):
        pr558 = next(x for x in self.snapshot["pull_requests"] if x["number"] == 558)
        self.assertEqual(pr558["reviews"]["states"], ["COMMENTED"])
        self.assertEqual(pr558["reviews"]["approval_count"], 0)
        self.assertEqual(pr558["reviews"]["submitted_count"], 1)

    def test_mutated_main_sha_or_mergeability_is_rejected(self):
        changed = json.loads(json.dumps(self.snapshot))
        changed["main_branch"]["protected"] = True
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            validate_snapshot(changed)
        changed = json.loads(json.dumps(self.snapshot))
        changed["pull_requests"][0]["mergeability"]["mergeable"] = True
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            validate_snapshot(changed)

    def test_cli_check_validates_frozen_readback(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/reproduce_infra001_run131_main_governance_readback.py"), "--check"],
            cwd=ROOT, capture_output=True, text=True, timeout=15, check=True,
        )
        self.assertIn("hold decision match", result.stdout)


if __name__ == "__main__":
    unittest.main()
