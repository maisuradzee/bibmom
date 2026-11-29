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
        self.assertIn("86fabf40ce8d17161c476ed9183d23a770901bb5", readme)
        self.assertIn("86fabf40ce8d17161c476ed9183d23a770901bb5", status)

    def test_catalogue_contains_run94_and_run95_records(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in catalogue["research"]}
        self.assertEqual(len(catalogue["research"]), 52)
        self.assertIn("NOEMA-2026-060", by_id)
        self.assertIn("NOEMA-2026-061", by_id)
        self.assertEqual(by_id["NOEMA-2026-060"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-061"]["status"], "preliminary")
        self.assertIn("38,400", by_id["NOEMA-2026-060"]["summary"])
        self.assertIn("9,600/9,600", by_id["NOEMA-2026-060"]["summary"])

    def test_five_stream_portfolio_preserves_historical_evidence(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        by_id = {item["id"]: item for item in portfolio["streams"]}
        self.assertEqual(set(by_id), {
            "NOEMA-2026-006", "NOEMA-2026-005", "NOEMA-2026-007",
            "NOEMA-INFRA-001", "NOEMA-2026-009"
        })
        self.assertTrue(all(item["status"] == "active" for item in portfolio["streams"]))
        self.assertTrue(any("Run95" in x for x in by_id["NOEMA-2026-005"]["methodology"]))
        self.assertTrue(any("Run95" in x for x in by_id["NOEMA-2026-007"]["methodology"]))
        self.assertIn("independent security review", by_id["NOEMA-INFRA-001"]["status_detail"].casefold())
        self.assertIn("appendix c", by_id["NOEMA-2026-007"]["status_detail"].casefold())
        self.assertIn("not a new sample", by_id["NOEMA-2026-007"]["status_detail"].casefold())

    def test_run95_audit_and_privacy_boundary(self):
        audit = (ROOT / "docs/run-audits/2026-11-29-run-95.md").read_text(encoding="utf-8")
        self.assertIn("NOEMA-2026-060", audit)
        self.assertIn("NOEMA-2026-061", audit)
        self.assertIn("all 20", audit.casefold())
        self.assertIn("143 commits behind", audit)
        self.assertIn("no direct main write", audit.casefold())
        record = json.loads((ROOT / "data/noema-007/georgia-mhews-progress-reconciliation-2026-11-29.json").read_text(encoding="utf-8"))
        self.assertTrue(all(value is False for value in record["privacy"].values()))


if __name__ == "__main__":
    unittest.main()
