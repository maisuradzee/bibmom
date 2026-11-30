from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run122StatusSyncTests(unittest.TestCase):
    def test_portfolio_and_catalogue_are_current_and_preliminary(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        self.assertTrue(all(stream["status"] == "active" for stream in portfolio["streams"]))
        self.assertEqual(sum(item["status"] == "preliminary" for item in catalogue["research"]), 77)
        self.assertEqual(sum(item["status"] == "published" for item in catalogue["research"]), 0)
        study = next(item for item in catalogue["research"] if item["id"] == "NOEMA-2026-087")
        self.assertEqual(study["status"], "preliminary")
        self.assertEqual(study["methodology"]["latest_run"]["workflow_run_id"], 46406441258)
        self.assertEqual(study["methodology"]["latest_run"]["tested_head_sha"], "4208df8f593e243dc6935a2e0d01c9e3a82c53a4")

    def test_run122_audit_and_status_files_preserve_exact_main_and_limits(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-122.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        for content in (audit, readme, status):
            self.assertIn("Run122", content)
            self.assertIn("ad2484d28d1081623148245b67142863b5035537", content)
            self.assertIn("428284e2eaa08ce5c0a07e236822927d7876eb2a", content)
            self.assertIn("77 Preliminary / 0 Published", content)
        self.assertIn("46406441258", audit)
        self.assertIn("1,258 behind", audit)
        self.assertIn("1,479 behind", audit)
        self.assertIn("not DRAM bandwidth", audit)
        infra = json.loads((ROOT / "data/infra001/run122-post-merge-governance-readback-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(infra["protection_readback"]["state"], "unknown")
        self.assertTrue(next(x for x in infra["pull_requests"] if x["number"] == 358)["mergeable"])

    def test_noema005_next_step_is_physical_host_replication(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        stream = next(item for item in portfolio["streams"] if item["id"] == "NOEMA-2026-005")
        self.assertIn("Run122", stream["next_step"])
        self.assertIn("physical x86-64", stream["next_step"])
        self.assertIn("physical ARM64", stream["next_step"])


if __name__ == "__main__":
    unittest.main()
