from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Run114PostMergeInfraReadbackTests(unittest.TestCase):
    def test_current_readbacks_validate_and_pin_exact_post_merge_main(self):
        schema = json.loads((ROOT / "data/infra001/pr-readback-current-main.schema.json").read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        expected_main = "27b9b9e6269789197f1309fb024c706739b8252c"
        cases = [
            ("data/infra001/pr429-readback-post-merge-main-2026-11-30.json", 429, 14, 951),
            ("data/noema005/pr87-readback-post-merge-main-2026-11-30.json", 87, 25, 1747),
        ]
        for path, number, ahead, behind in cases:
            item = json.loads((ROOT / path).read_text(encoding="utf-8"))
            validator.validate(item)
            self.assertEqual(item["main_sha"], expected_main)
            self.assertEqual(item["pull_request"]["number"], number)
            self.assertEqual(item["compare"]["base_sha"], expected_main)
            self.assertEqual((item["compare"]["ahead_by"], item["compare"]["behind_by"]), (ahead, behind))
            self.assertEqual(item["compare"]["status"], "diverged")
            self.assertFalse(item["pull_request"]["mergeable"])
            self.assertEqual(item["pull_request"]["mergeable_state"], "dirty")
            self.assertEqual(item["decision"], "do_not_merge_or_rebase")

    def test_portfolio_keeps_run114_counts_historical_and_run130_counts_current(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        infra = next(x for x in portfolio["streams"] if x["id"] == "NOEMA-INFRA-001")
        numeric = next(x for x in portfolio["streams"] if x["id"] == "NOEMA-2026-005")
        audit = (ROOT / "docs/run-audits/2026-11-30-run-114-post-merge-infra-readback.md").read_text(encoding="utf-8")
        self.assertIn("14 / 951", audit)
        self.assertIn("25 / 1,747", audit)
        self.assertIn("27b9b9e6269789197f1309fb024c706739b8252c", audit)
        self.assertIn("`false` / dirty", audit)
        self.assertIn("Do not interpret the 403", audit)
        self.assertIn("14 ahead / 1,487 behind", infra["status_detail"])
        self.assertIn("mergeable=false", infra["status_detail"])
        self.assertIn("no bare-metal", numeric["status_detail"].casefold())


    def test_post_merge_audit_preserves_evidence_boundary(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-114-post-merge-infra-readback.md").read_text(encoding="utf-8")
        self.assertIn("27b9b9e6269789197f1309fb024c706739b8252c", audit)
        self.assertIn("14 / 951", audit)
        self.assertIn("25 / 1,747", audit)
        self.assertIn("`false` / dirty", audit)
        self.assertIn("Do not interpret the 403", audit)


if __name__ == "__main__":
    unittest.main()
