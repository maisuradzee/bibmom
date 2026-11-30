from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/infra001/pr429-readback-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/pr429-readback-2026-11-30.schema.json"


class Infra001Run111PR429ReadbackTests(unittest.TestCase):
    def test_snapshot_matches_closed_schema(self):
        record = json.loads(DATA.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)

    def test_diverged_pr_is_not_safe_to_merge_or_rebase(self):
        record = json.loads(DATA.read_text(encoding="utf-8"))
        pr = record["pull_request"]
        self.assertEqual(pr["state"], "open")
        self.assertFalse(pr["merged"])
        self.assertFalse(pr["mergeable"])
        self.assertEqual(pr["commits"], 14)
        self.assertEqual(pr["changed_files"], 8)
        self.assertEqual(pr["submitted_reviews"], 0)
        self.assertIsNone(pr["ahead_by"])
        self.assertIsNone(pr["behind_by"])
        self.assertEqual(record["decision"], "do_not_merge_or_rebase")

    def test_portfolio_uses_run130_current_counts_and_preserves_run111_boundary(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        infra = next(x for x in portfolio["streams"] if x["id"] == "NOEMA-INFRA-001")
        historical_audit = (ROOT / "docs/run-audits/2026-11-30-run-111.md").read_text(encoding="utf-8")
        self.assertIn("did not return ahead/behind counts", historical_audit)
        self.assertNotIn("675 commits behind", historical_audit)
        self.assertNotIn("14 ahead / 964 behind", infra["next_step"])
        self.assertIn("Owner/admin action", infra["next_step"])
        self.assertIn("PR-only Main protection", infra["next_step"])
        self.assertIn("clean-host restore", infra["next_step"])
        self.assertIn("Run130 exact Main comparison", infra["status_detail"])
        self.assertIn("14 ahead / 1,487 behind", infra["status_detail"])
        self.assertNotIn("14 ahead / 1,154 behind", infra["status_detail"])

    def test_project_status_records_current_readback_without_claiming_protection_changed(self):
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertIn("PR #429", status)
        self.assertIn("14 commits", status)
        self.assertIn("zero submitted reviews", status)
        self.assertIn("ahead/behind counts were not returned", status)
        self.assertIn("No repository protection settings were changed", status)


if __name__ == "__main__":
    unittest.main()
