from __future__ import annotations

import json
import unittest
from pathlib import Path

from noema_core.jmp_sanitation_trend import analyze_series

ROOT = Path(__file__).resolve().parents[1]


class Run103StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        cls.portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        cls.trend = json.loads((ROOT / "data/noema-009/georgia-jmp-sanitation-trend-2015-2024-2026-11-30.json").read_text(encoding="utf-8"))
        cls.infra = json.loads((ROOT / "data/infra-001/run103-pr429-audit.json").read_text(encoding="utf-8"))

    def test_readme_and_project_status_identify_run104(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("## Run110 — 2026-11-30"))
        self.assertTrue(status.startswith("## Run110 — 2026-11-30"))
        self.assertIn("## Run108 — 2026-11-30", status)
        self.assertIn("## Run105 — 2026-11-30", status)
        self.assertIn("Run103", status)
        self.assertIn("Run102 archive", status)
        audit = (ROOT / "docs/run-audits/2026-11-30-run-103.md").read_text(encoding="utf-8")
        self.assertIn("#483", audit)
        self.assertIn("#484", audit)

    def test_five_streams_and_append_only_preliminary_catalogue(self):
        self.assertEqual(len(self.portfolio["streams"]), 5)
        records = self.catalogue["research"]
        self.assertGreaterEqual(len(records), 61)
        self.assertEqual(sum(x["status"] == "preliminary" for x in records), len(records))
        self.assertEqual(sum(x["status"] == "published" for x in records), 0)
        by_id = {x["id"]: x for x in records}
        self.assertEqual(by_id["NOEMA-2026-070"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-071"]["status"], "preliminary")

    def test_jmp_sanitation_trend_is_reproduced_without_causal_attribution(self):
        result = analyze_series(self.trend["series"][0])
        self.assertEqual(result["change_pp"], {"rural":10,"urban":65,"total":42})
        self.assertEqual(result["urban_minus_rural_pp"], {"2015":-34,"2024":21})
        self.assertEqual(result["urban_rural_gap_shift_pp"], 55)
        self.assertEqual(result["causal_attribution"], "not_established")

    def test_infra_snapshot_is_current_and_restore_remains_blocked(self):
        self.assertEqual(self.infra["main_sha"], "b7733454a6bf963263e530b233206d780749c877")
        self.assertEqual(self.infra["pull_request"]["behind_by"], 406)
        self.assertEqual(self.infra["decision"], "keep_open_unmerged")
        self.assertFalse(self.infra["branch_protection"]["current_owner_readback_available"])

    def test_run103_audit_keeps_evidence_classes_and_publication_boundary(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-103.md").read_text(encoding="utf-8")
        for label in ("FACT","REPRODUCED RESULT","INFERENCE","HYPOTHESIS","UNTESTED IDEA"):
            self.assertIn(label, audit)
        self.assertIn("Pages is therefore **not claimed updated**", audit)
        self.assertIn("60 Preliminary / 0 Published", audit)

    def test_ci_requires_run103_artifacts_and_focused_test(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        for path in ("docs/run-audits/2026-11-30-run-103.md","tests/test_run103_status_sync.py","data/infra-001/run103-pr429-audit.json"):
            self.assertIn(path, workflow)
        self.assertIn("test_run103_status_sync.py", workflow)


if __name__ == "__main__":
    unittest.main()
