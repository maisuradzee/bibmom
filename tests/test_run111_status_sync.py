from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run111StatusSyncTests(unittest.TestCase):
    def test_project_status_preserves_run110_contract_and_appends_run111(self):
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(status.startswith("## Run113 — 2026-11-30"))
        self.assertIn("## Run110 — 2026-11-30", status)
        self.assertIn("## Run111 — 2026-11-30", status)
        self.assertIn("8ab1338b8599eea36db89869377199ac4dd1884c", status)
        self.assertIn("PR #507 merged at `14cade5ca34eb0f0cedf294779c34b4f3aa73016`", status)
        self.assertIn("26797b64d88f933e54649f031068d97b105a1799", status)
        self.assertNotIn("no merge was performed", status)
        self.assertIn("NOT VERIFIABLE", status)
        self.assertIn("No record was promoted to Published", status)

    def test_run_audit_records_both_independent_streams_and_execution_limits(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-111.md").read_text(encoding="utf-8")
        self.assertIn("NOEMA-005 source-contract correction", audit)
        self.assertIn("NOEMA-009 local EIA evidence boundary", audit)
        self.assertIn("no physical-host benchmark was executed", audit)
        self.assertIn("NOT VERIFIABLE", audit)
        self.assertIn("PR #507 merged at exact checked head", audit)
        self.assertIn("14cade5ca34eb0f0cedf294779c34b4f3aa73016", audit)

    def test_catalogue_and_portfolio_remain_five_streams_and_preliminary(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        self.assertEqual(portfolio["streams"][0]["id"], "NOEMA-2026-006")
        noema009 = next(s for s in portfolio["streams"] if s["id"] == "NOEMA-2026-009")
        self.assertIn("JMP", noema009["next_step"])
        self.assertIn("GLAAS", noema009["next_step"])
        eia = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-065")
        numeric = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-078")
        self.assertEqual(eia["status"], "preliminary")
        self.assertEqual(numeric["status"], "preliminary")
        self.assertEqual(eia["version"], "1.2")
        self.assertEqual(numeric["version"], "1.2")


if __name__ == "__main__":
    unittest.main()
