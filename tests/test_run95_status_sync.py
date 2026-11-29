from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run98StatusSyncTests(unittest.TestCase):
    def test_readme_and_project_status_identify_run98(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("# NOEMA Run98"))
        self.assertTrue(status.startswith("# NOEMA Run98"))
        self.assertIn("b2c0a1a725badd7abfc9729c060879b4a8e99ef2", readme)
        self.assertIn("17f593757df547de397f10c68bf9741dbe41393e", status)
        self.assertIn("e41257fb75869fe30273071e03c81d538b9e8cb1", readme)
        self.assertIn("e41257fb75869fe30273071e03c81d538b9e8cb1", status)
        self.assertIn("8ccc8b66203861f1af8497e9191a76499abd9056", readme)
        self.assertIn("8ccc8b66203861f1af8497e9191a76499abd9056", status)
        self.assertIn("PR #461 exact head", status)
        self.assertIn("PR #460 exact head", status)

    def test_catalogue_contains_run96_preliminary_record(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in catalogue["research"]}
        self.assertIn("NOEMA-2026-062", by_id)
        self.assertEqual(by_id["NOEMA-2026-062"]["status"], "preliminary")
        self.assertEqual(len({item["id"] for item in catalogue["research"]}), len(catalogue["research"]))
        self.assertIn("NOEMA-2026-064", by_id)
        self.assertEqual(by_id["NOEMA-2026-064"]["status"], "preliminary")
        self.assertIn("NOEMA-2026-065", by_id)
        self.assertEqual(by_id["NOEMA-2026-065"]["status"], "preliminary")
        self.assertIn("NOEMA-2026-063", by_id)

    def test_five_stream_portfolio_is_preserved(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        by_id = {item["id"]: item for item in portfolio["streams"]}
        self.assertEqual(set(by_id), {
            "NOEMA-2026-006", "NOEMA-2026-005", "NOEMA-2026-007",
            "NOEMA-INFRA-001", "NOEMA-2026-009"
        })
        self.assertTrue(any("Run96" in x for x in by_id["NOEMA-2026-005"]["methodology"]))
        self.assertIn("14 ahead / 234 behind", by_id["NOEMA-INFRA-001"]["status_detail"])
        self.assertEqual(by_id["NOEMA-2026-007"]["status"], "active")

    def test_run98_audit_and_bakuriani_privacy_boundary(self):
        audit = (ROOT / "docs/run-audits/2026-11-29-run-98.md").read_text(encoding="utf-8")
        self.assertIn("NOEMA-2026-065", audit)
        self.assertIn("17f593757df547de397f10c68bf9741dbe41393e", audit)
        self.assertIn("e41257fb75869fe30273071e03c81d538b9e8cb1", audit)
        self.assertIn("8ccc8b66203861f1af8497e9191a76499abd9056", audit)
        self.assertIn("PR #461 exact head", audit)
        self.assertIn("PR #460 exact head", audit)
        self.assertIn("Pages is not claimed updated", audit)
        self.assertIn("not extracted", audit.lower())
        record = json.loads((ROOT / "data/noema-009/bakuriani-didi-mitarbi-eia-2026-11-29.json").read_text(encoding="utf-8"))
        self.assertTrue(all(value is False for value in record["privacy"].values()))
        self.assertEqual(record["public_process"]["hearing_date"], "2026-12-29")

    def test_run96_audit_and_privacy_boundary(self):
        audit = (ROOT / "docs/run-audits/2026-11-29-run-96.md").read_text(encoding="utf-8")
        self.assertIn("NOEMA-2026-062", audit)
        self.assertIn("PR #455", audit)
        self.assertIn("PR #456", audit)
        self.assertIn("176 behind", audit)
        self.assertIn("not verified bare metal", audit.lower())
        record = json.loads((ROOT / "data/noema-007/georgia-mhews-progress-reconciliation-2026-11-29.json").read_text(encoding="utf-8"))
        self.assertTrue(all(value is False for value in record["privacy"].values()))


if __name__ == "__main__":
    unittest.main()
