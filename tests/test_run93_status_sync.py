from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run93StatusSyncTests(unittest.TestCase):
    def test_five_stream_portfolio_and_catalogue_are_current(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        ids = {stream["id"] for stream in portfolio["streams"]}
        self.assertEqual(ids, {
            "NOEMA-2026-006",
            "NOEMA-2026-005",
            "NOEMA-2026-007",
            "NOEMA-INFRA-001",
            "NOEMA-2026-009",
        })
        noema005 = next(item for item in catalogue["research"] if item["id"] == "NOEMA-2026-005")
        noema058 = next(item for item in catalogue["research"] if item["id"] == "NOEMA-2026-058")
        self.assertEqual(noema005["status"], "preliminary")
        self.assertIn("576/576", noema005["summary"])
        self.assertIn("Run51", noema005["summary"])
        self.assertIn("Run52", noema005["summary"])
        self.assertIn("Run58", noema005["summary"])
        self.assertEqual(noema058["status"], "preliminary")
        self.assertIn("97.4026%", noema058["summary"])
        self.assertIn("not commissioning", noema058["summary"])

    def test_three_arm64_batches_and_georgia_contract_are_present(self):
        for suffix in ("run89", "run52", "run58"):
            base = ROOT / f"data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-{suffix}"
            self.assertTrue(base.with_suffix(".json").is_file())
            self.assertTrue(base.with_suffix(".schema.json").is_file())
        self.assertTrue((ROOT / "scripts/reproduce_noema005_arm64_run89.py").is_file())
        self.assertTrue((ROOT / "tests/test_noema005_arm64_run89_summary.py").is_file())
        self.assertTrue((ROOT / "tests/test_noema005_arm64_run52_summary.py").is_file())
        self.assertTrue((ROOT / "tests/test_noema005_arm64_run58_summary.py").is_file())
        self.assertTrue((ROOT / "tests/test_noema007_georgia_mhrm_readiness_contract.py").is_file())

    def test_publication_and_status_documents_are_explicit(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        audit = (ROOT / "docs/run-audits/2026-11-29-run-93.md").read_text(encoding="utf-8")
        self.assertIn("NOEMA Run93", readme)
        self.assertIn("NOEMA Run93", status)
        self.assertIn("Post-merge Main push CI and GitHub Pages deployment are **not verified**", audit)
        self.assertIn("No robust wall-time speedup is established", audit)


if __name__ == "__main__":
    unittest.main()
