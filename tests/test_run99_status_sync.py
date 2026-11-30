from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run99StatusSyncTests(unittest.TestCase):
    def test_readme_and_project_status_preserve_run99_history_under_run104(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("## Latest research run — 2026-11-30"))
        self.assertTrue(status.startswith("## Run110 — 2026-11-30"))
        self.assertIn("## Run108 — 2026-11-30", status)
        self.assertIn("## Run105 — 2026-11-30", status)
        for text in (readme, status):
            self.assertIn("Run103", text)
            self.assertIn("NOEMA-2026-068", text)
            self.assertIn("NOEMA-2026-069", text)
        audit = (ROOT / "docs/run-audits/2026-11-29-run-99.md").read_text(encoding="utf-8")
        for sha in (
            "e741023d7f3ff4c5c0b8be9ed5cd65f1b075f0f5",
            "d9a7603968c59cb4c98274527bc5ea9ab93de47d",
            "0ecb834b9f9e47c57729e1d3b8e187a7c90ce6e7",
            "64ad2bdcfeb9dc07ca92a2822a8023f6bdb3b949",
            "2578c01a7faf308b163583ad41fb297616cfb491",
        ):
            self.assertIn(sha, audit)

    def test_five_stream_portfolio_and_catalogue_are_preserved(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        infra = next(x for x in portfolio["streams"] if x["id"] == "NOEMA-INFRA-001")
        self.assertIn("14 ahead / 371 behind", infra["status_detail"])
        self.assertIn("protected=false", infra["status_detail"])
        self.assertIn("mergeable=false", infra["status_detail"])
        self.assertEqual({x["id"] for x in portfolio["streams"]}, {
            "NOEMA-2026-006", "NOEMA-2026-005", "NOEMA-2026-007",
            "NOEMA-INFRA-001", "NOEMA-2026-009"
        })
        by_id = {x["id"]: x for x in catalogue["research"]}
        self.assertEqual(by_id["NOEMA-2026-065"]["status"], "preliminary")
        self.assertGreaterEqual(len(by_id), 60)
        self.assertEqual(len(by_id), len(catalogue["research"]))
        self.assertIn("NOEMA-2026-067", by_id)
        self.assertEqual(by_id["NOEMA-2026-067"]["version"], "1.1")
        self.assertIn("NOEMA-2026-068", by_id)
        self.assertIn("NOEMA-2026-069", by_id)
        self.assertIn("NOEMA-2026-070", by_id)
        self.assertEqual(by_id["NOEMA-2026-067"]["status"], "preliminary")
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)

    def test_run99_audit_keeps_evidence_classes_and_limits(self):
        audit = (ROOT / "docs/run-audits/2026-11-29-run-99.md").read_text(encoding="utf-8")
        for label in ("FACT", "REPRODUCED RESULT", "INFERENCE", "HYPOTHESIS", "UNTESTED IDEA"):
            self.assertIn(label, audit)
        for boundary in ("not established", "not a Bakuriani measurement", "not as-built acceptance"):
            self.assertIn(boundary, audit)
        self.assertIn("29 December 2026", audit)
        self.assertIn("20 January 2027", audit)
        self.assertIn("No pollution", audit)

    def test_public_eia_snapshot_does_not_promote_or_overstate(self):
        record = json.loads((ROOT / "data/noema-009/bakuriani-didi-mitarbi-eia-2026-11-29.json").read_text(encoding="utf-8"))
        scope = record["project_scope_reconciliation"]
        self.assertEqual(scope["construction_progress"]["scope_equivalence_to_2026_eia"], "not_established")
        self.assertEqual(scope["technical_assignment"]["publication_date_status"], "not_visible_in_inspected_text")
        self.assertEqual(scope["seasonal_load_context"]["transfer_to_bakuriani"], "not_established")
        self.assertTrue(all(value is False for value in record["privacy"].values()))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        entry = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-065")
        self.assertEqual(entry["status"], "preliminary")


if __name__ == "__main__":
    unittest.main()
