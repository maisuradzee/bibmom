from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run105StatusSyncTests(unittest.TestCase):
    def test_readme_and_project_status_preserve_run105_history_and_identify_run107(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("## Latest research run — 2026-11-30"))
        self.assertIn("### Run109 — AquaSignal authority separation", readme)
        self.assertIn("### Run108 — Decree 424", readme)
        self.assertIn("### Run107 — 2026-11-30", readme)
        self.assertIn("**Run105**", readme)
        self.assertTrue(status.startswith("## Run110 — 2026-11-30"))
        self.assertIn("## Run113 — 2026-11-30", status)
        self.assertIn("## Run110 — 2026-11-30", status)
        self.assertIn("## Run108 — 2026-11-30", status)
        self.assertIn("## Run105 — 2026-11-30", status)
        self.assertIn("## Run107 — 2026-11-30", status)
        self.assertIn("bd0d6d056bff4689b324bad852d610b00124f183", readme)
        self.assertIn("bd0d6d056bff4689b324bad852d610b00124f183", status)
        self.assertIn("Run104 archive", readme)
        self.assertIn("Run104 archive", status)

    def test_portfolio_and_catalogue_counts(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        # Historical Run105 counts must not freeze the live catalogue length.
        by_id = {item["id"]: item for item in catalogue["research"]}
        self.assertIn("NOEMA-2026-076", by_id)
        self.assertIn("NOEMA-2026-077", by_id)
        self.assertEqual(by_id["NOEMA-2026-076"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-077"]["status"], "preliminary")
        self.assertEqual(sum(x["status"] == "preliminary" for x in catalogue["research"]), len(catalogue["research"]))
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)

    def test_infra_readback_and_exact_main_pages_deployment(self):
        snapshot = json.loads((ROOT / "data/infra-001/run105-governance-readback-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot["main"]["sha"], "fe14700adc022dcec0cedbc31ab5585c1ab1a978")
        self.assertFalse(snapshot["branch_protection"]["branch_api_protected"])
        self.assertEqual(snapshot["branch_protection"]["repository_rulesets_count"], 0)
        self.assertEqual(snapshot["pull_request"]["behind_by"], 478)
        self.assertFalse(snapshot["pull_request"]["mergeable"])
        self.assertTrue(snapshot["post_merge_ci"]["pages_deployment"]["verified"])
        self.assertEqual(snapshot["post_merge_ci"]["pages_deployment"]["head_sha"], snapshot["main"]["sha"])

    def test_run105_audit_and_governance_correction_are_recorded(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-105.md").read_text(encoding="utf-8")
        self.assertIn("NOEMA-2026-073", audit)
        self.assertIn("NOEMA-2026-074", audit)
        self.assertIn("7fd822dfd968ca61784f116e5389b74187ee074d", audit)
        self.assertIn("PR #492", audit)
        self.assertIn("1,553 tests", audit)


if __name__ == "__main__":
    unittest.main()
