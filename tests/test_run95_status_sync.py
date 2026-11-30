from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run95HistoricalStatusSyncTests(unittest.TestCase):
    def test_readme_and_project_status_keep_run103_latest_and_run99_history(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("## Run110 — 2026-11-30"))
        self.assertTrue(status.startswith("## Run110 — 2026-11-30"))
        self.assertIn("## Run108 — 2026-11-30", status)
        self.assertIn("## Run105 — 2026-11-30", status)
        self.assertIn("# NOEMA Run99", readme)
        self.assertIn("Run103", readme)
        self.assertIn("Run103", status)
        self.assertIn("Run102 archive", readme)
        self.assertIn("Run102 archive", status)
        self.assertIn("# NOEMA Run99", status)
        self.assertIn("b2c0a1a725badd7abfc9729c060879b4a8e99ef2", readme)
        self.assertIn("17f593757df547de397f10c68bf9741dbe41393e", status)
        self.assertIn("Run100 audit", readme)
        self.assertIn("Run100 audit", status)
        run100_audit = (ROOT / "docs/run-audits/2026-11-29-run-100.md").read_text(encoding="utf-8")
        self.assertIn("PR #467", run100_audit)
        self.assertIn("76d7fdfbb6a10ecf4ae871375814e71296155d55", run100_audit)
        self.assertIn("PR #469", run100_audit)
        self.assertIn("9bfe9c8c5d974e685f16fc60f6397c808e1c8cea", run100_audit)
        self.assertIn("e41257fb75869fe30273071e03c81d538b9e8cb1", readme)
        self.assertIn("e41257fb75869fe30273071e03c81d538b9e8cb1", status)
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
        self.assertIn("14 ahead / 371 behind", by_id["NOEMA-INFRA-001"]["status_detail"])
        self.assertEqual(by_id["NOEMA-2026-007"]["status"], "active")

    def test_run98_audit_and_bakuriani_privacy_boundary(self):
        audit = (ROOT / "docs/run-audits/2026-11-29-run-98.md").read_text(encoding="utf-8")
        self.assertIn("NOEMA-2026-065", audit)
        self.assertIn("17f593757df547de397f10c68bf9741dbe41393e", audit)
        self.assertIn("e41257fb75869fe30273071e03c81d538b9e8cb1", audit)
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


    def test_run100_aquasignal_cross_source_boundary(self):
        snapshot = json.loads((ROOT / "data/noema-006/wisgeorgia-c11-nitrate-basis-conflict-2026-11-29.json").read_text(encoding="utf-8"))
        cross = snapshot["cross_source_check"]
        self.assertEqual(cross["unit_statement"]["groundwater"], "mg NO3/L")
        self.assertEqual(cross["unit_statement"]["rivers_and_lakes"], "mg NO3-N/L")
        self.assertEqual(cross["groundwater_scope"]["points_with_data"], 34)
        self.assertEqual(snapshot["resolution"]["status"], "unresolved_conflict")
        self.assertTrue(all(value is False for value in snapshot["privacy"].values()))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        record = next(item for item in catalogue["research"] if item["id"] == "NOEMA-2026-029")
        self.assertEqual(record["version"], "1.1")
        self.assertEqual(record["status"], "preliminary")


if __name__ == "__main__":
    unittest.main()
