from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run114StatusSyncTests(unittest.TestCase):
    def test_run114_readme_and_project_status_preserve_history(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("## Latest research run — 2026-11-30"))
        self.assertIn("### Run114 — current read-backs", readme)
        self.assertTrue(status.startswith("## Run110 — 2026-11-30"))
        self.assertIn("## Run113 — 2026-11-30", status)
        self.assertIn("## Run114 — 2026-11-30", status)

    def test_portfolio_has_five_complete_active_streams_and_catalogue_is_not_published(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        required = ["id", "problem", "research_question", "human_benefit", "hypothesis", "methodology", "sources", "data_needs", "risks", "status", "next_step", "success_metrics"]
        self.assertEqual(len(portfolio["streams"]), 5)
        for stream in portfolio["streams"]:
            for field in required:
                self.assertIn(field, stream)
                self.assertIsNotNone(stream[field])
        self.assertEqual(sum(1 for x in catalogue["research"] if x["status"] == "preliminary"), 68)
        self.assertEqual(sum(1 for x in catalogue["research"] if x["status"] == "published"), 0)

    def test_pr429_and_pr87_readbacks_are_pinned_to_their_exact_main_snapshot(self):
        infra = json.loads((ROOT / "data/infra001/pr429-readback-run114-2026-11-30.json").read_text(encoding="utf-8"))
        noema005 = json.loads((ROOT / "data/noema005/pr87-readback-run114-2026-11-30.json").read_text(encoding="utf-8"))
        pinned = "49c2aeacd518e6bc1cfc632655bf07e9e7e5b6c1"
        self.assertEqual(infra["main_sha"], pinned)
        self.assertEqual((infra["pull_request"]["ahead_by"], infra["pull_request"]["behind_by"]), (14, 833))
        self.assertIsNone(infra["pull_request"]["mergeable"])
        self.assertEqual(noema005["main_sha"], pinned)
        self.assertEqual((noema005["pull_request"]["ahead_by"], noema005["pull_request"]["behind_by"]), (25, 1629))
        self.assertIsNone(noema005["pull_request"]["mergeable"])

    def test_run114_audit_records_post_merge_main_and_ci(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-114.md").read_text(encoding="utf-8")
        self.assertIn("1d5df613e0c7bb510a2f2bb701cbd787d4058a79", audit)
        self.assertIn("PR #524", audit)
        self.assertIn("PR #525", audit)
        self.assertIn("1,701 passed / 1 optional skip", audit)


if __name__ == "__main__":
    unittest.main()
