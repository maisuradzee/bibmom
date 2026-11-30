from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run113StatusSyncTests(unittest.TestCase):
    def test_run113_audit_and_latest_status_are_present(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        audit = (ROOT / "docs/run-audits/2026-11-30-run-113.md").read_text(encoding="utf-8")
        self.assertIn("## Run113 — 2026-11-30", readme)
        self.assertIn("## Run113", status)
        self.assertIn("## Run113 — 2026-11-30", status)
        self.assertIn("PR #519", audit)
        self.assertIn("PR #521", audit)
        self.assertIn("PR #522", audit)
        self.assertIn("8d32051487d6619871fbd18280dcca888541b53b", audit)
        self.assertIn("813 behind", audit)

    def test_five_streams_remain_preliminary_and_current(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)
        numeric = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-005")
        warning = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-047")
        eia = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-065")
        self.assertEqual((numeric["status"], numeric["version"]), ("preliminary", "1.5"))
        self.assertIn("0/20", numeric["summary"])
        self.assertIn("260 MiB", numeric["summary"])
        self.assertIn("three exact-source/protocol hosted sweeps", numeric["summary"])
        self.assertEqual((warning["status"], warning["version"]), ("preliminary", "1.2"))
        self.assertNotIn("movement_constraint_accessibility", warning["summary"])
        self.assertEqual((eia["status"], eia["version"]), ("preliminary", "1.2"))
        self.assertTrue(any(x["url"].startswith("https://ei.gov.ge/") for x in eia["sources"]))

    def test_infra_owner_blocker_is_explicit(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        infra = next(x for x in portfolio["streams"] if x["id"] == "NOEMA-INFRA-001")
        historical = (ROOT / "docs/run-audits/2026-11-30-run-113.md").read_text(encoding="utf-8")
        self.assertIn("813 behind", historical)
        self.assertIn("Run130 exact Main comparison", infra["status_detail"])
        self.assertIn("14 ahead / 1,487 behind", infra["status_detail"])
        self.assertIn("owner", infra["next_step"].lower())


if __name__ == "__main__":
    unittest.main()
