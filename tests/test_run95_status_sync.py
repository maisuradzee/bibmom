from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run95StatusSyncTests(unittest.TestCase):
    def test_readme_and_project_status_identify_run95(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("# NOEMA Run95"))
        self.assertTrue(status.startswith("# NOEMA Run95"))
        self.assertIn("f881b7f2ef1f2c2e0cce5dd47e0f25a016713375", readme)
        self.assertIn("f881b7f2ef1f2c2e0cce5dd47e0f25a016713375", status)
        self.assertIn("Merged PR #452", readme)
        self.assertIn("Merged PR #452", status)
        self.assertIn("a59be47443f9a88531d441ec1d745590a1a29439", readme)
        self.assertIn("a59be47443f9a88531d441ec1d745590a1a29439", status)

    def test_catalogue_contains_new_preliminary_records(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in catalogue["research"]}
        self.assertIn("NOEMA-2026-060", by_id)
        self.assertIn("NOEMA-2026-061", by_id)
        self.assertEqual(by_id["NOEMA-2026-060"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-061"]["status"], "preliminary")
        self.assertEqual(len(catalogue["research"]), 52)

    def test_five_stream_portfolio_is_preserved_and_updated(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        by_id = {item["id"]: item for item in portfolio["streams"]}
        self.assertEqual(set(by_id), {
            "NOEMA-2026-006", "NOEMA-2026-005", "NOEMA-2026-007",
            "NOEMA-INFRA-001", "NOEMA-2026-009"
        })
        self.assertTrue(any("Run95" in x for x in by_id["NOEMA-2026-005"]["methodology"]))
        self.assertTrue(any("Run95" in x for x in by_id["NOEMA-2026-007"]["methodology"]))
        self.assertEqual(by_id["NOEMA-2026-007"]["status"], "active")

    def test_run95_audit_and_privacy_boundary(self):
        audit = (ROOT / "docs/run-audits/2026-11-29-run-95.md").read_text(encoding="utf-8")
        self.assertIn("NOEMA-2026-061", audit)
        self.assertIn("NOEMA-2026-060", audit)
        self.assertIn("143 commits behind", audit)
        self.assertIn("no direct main write", audit.lower())
        record = json.loads((ROOT / "data/noema-007/georgia-mhews-progress-reconciliation-2026-11-29.json").read_text(encoding="utf-8"))
        self.assertTrue(all(value is False for value in record["privacy"].values()))


if __name__ == "__main__":
    unittest.main()
