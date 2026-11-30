from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run114StatusSyncTests(unittest.TestCase):
    def test_run114_readme_and_project_status_preserve_history(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertIn("## Run114", readme)
        self.assertIn("## Run114 — 2026-11-30", readme)
        self.assertIn("## Run114", status)
        self.assertIn("## Run113 — 2026-11-30", status)
        self.assertIn("## Run114 — 2026-11-30", status)

    def test_portfolio_and_catalogue_remain_complete_and_preliminary(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        required = ["id", "problem", "research_question", "human_benefit", "hypothesis", "methodology", "sources", "data_needs", "risks", "status", "next_step", "success_metrics"]
        self.assertEqual(len(portfolio["streams"]), 5)
        for stream in portfolio["streams"]:
            for field in required:
                self.assertIn(field, stream)
                self.assertIsNotNone(stream[field])
        self.assertGreaterEqual(sum(x["status"] == "preliminary" for x in catalogue["research"]), 76)
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)
        self.assertIn("NOEMA-2026-079", {x["id"] for x in catalogue["research"]})
        self.assertIn("NOEMA-2026-080", {x["id"] for x in catalogue["research"]})
        self.assertIn("NOEMA-2026-081", {x["id"] for x in catalogue["research"]})
        self.assertIn("NOEMA-2026-082", {x["id"] for x in catalogue["research"]})
        self.assertIn("NOEMA-2026-083", {x["id"] for x in catalogue["research"]})
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)

    def test_readbacks_are_pinned_and_cross_runner_comparison_has_three_runs(self):
        infra = json.loads((ROOT / "data/infra001/pr429-readback-run114-2026-11-30.json").read_text(encoding="utf-8"))
        noema005 = json.loads((ROOT / "data/noema005/pr87-readback-run114-2026-11-30.json").read_text(encoding="utf-8"))
        pinned = "49c2aeacd518e6bc1cfc632655bf07e9e7e5b6c1"
        self.assertEqual(infra["main_sha"], pinned)
        self.assertEqual((infra["pull_request"]["ahead_by"], infra["pull_request"]["behind_by"]), (14, 833))
        self.assertIsNone(infra["pull_request"]["mergeable"])
        self.assertEqual(noema005["main_sha"], pinned)
        self.assertEqual((noema005["pull_request"]["ahead_by"], noema005["pull_request"]["behind_by"]), (25, 1629))
        self.assertIsNone(noema005["pull_request"]["mergeable"])
        current_429 = json.loads((ROOT / "data/infra001/pr429-readback-current-main-2026-11-30.json").read_text(encoding="utf-8"))
        current_87 = json.loads((ROOT / "data/noema005/pr87-readback-current-main-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(current_429["main_sha"], "1d5df613e0c7bb510a2f2bb701cbd787d4058a79")
        self.assertEqual((current_429["compare"]["ahead_by"], current_429["compare"]["behind_by"]), (14, 843))
        self.assertFalse(current_429["pull_request"]["mergeable"])
        self.assertEqual(current_87["main_sha"], "1d5df613e0c7bb510a2f2bb701cbd787d4058a79")
        self.assertEqual((current_87["compare"]["ahead_by"], current_87["compare"]["behind_by"]), (25, 1639))
        self.assertFalse(current_87["pull_request"]["mergeable"])
        comparison = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-cross-runner-comparison-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(len(comparison["runs"]), 3)
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        study = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-005")
        sweep = study["methodology"]["memory_backed_working_set_sweep"]
        self.assertIn("Fixed:", sweep["case_order"])
        self.assertTrue(sweep["input_array_reused_across_cases"])
        self.assertIn("No explicit cache flush", sweep["cache_state_control"])
        self.assertEqual({x["l3_cache_bytes"] for x in comparison["runs"]}, {33554432, 503316480})

    def test_run114_audit_records_final_main_ci_and_pages(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-114.md").read_text(encoding="utf-8")
        self.assertIn("1d5df613e0c7bb510a2f2bb701cbd787d4058a79", audit)
        self.assertIn("#524", audit)
        self.assertIn("#525", audit)
        self.assertIn("1,701 passed / 1 optional skip", audit)
        self.assertIn("46360803405", audit)


if __name__ == "__main__":
    unittest.main()
