from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run109StatusSyncTests(unittest.TestCase):
    def test_run109_readme_status_and_audit_are_present(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        audit = (ROOT / "docs/run-audits/2026-11-30-run-109.md").read_text(encoding="utf-8")
        self.assertIn("### Run109 — AquaSignal authority separation", readme[:2200])
        self.assertIn("### Run108 — Decree 424", readme)
        self.assertTrue(status.startswith("## Run109 — 2026-11-30"))
        self.assertIn("Run109", audit)
        self.assertIn("Article 32(3)", audit)
        self.assertIn("Article 31(3)", audit)
        self.assertIn("NOEMA-2026-076", audit)

    def test_five_streams_and_no_published_studies(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)
        # Keep the historical Run109 records present without freezing the live catalogue count.
        self.assertEqual(sum(x["status"] == "preliminary" for x in catalogue["research"]), len(catalogue["research"]))
        ids = {x["id"] for x in catalogue["research"]}
        self.assertIn("NOEMA-2026-075", ids)
        self.assertIn("NOEMA-2026-076", ids)
        self.assertIn("NOEMA-2026-077", ids)
        noema005 = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-075")
        aquasignal = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-076")
        self.assertIn("run109_openmp_differential", noema005["methodology"])
        self.assertIn("statutory_authority_crosswalk", aquasignal["methodology"])

    def test_existing_decree424_record_remains_the_single_catalogue_entry(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        matches = [x for x in catalogue["research"] if x["id"] == "NOEMA-2026-008"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["status"], "preliminary")
        self.assertEqual(matches[0]["version"], "1.1")
        self.assertIn("run108_field_classification", matches[0]["methodology"])
        self.assertTrue(any(source["url"] == "https://www.nea.gov.ge/Ge/News/2430" for source in matches[0]["sources"]))
        network = json.loads((ROOT / "data/noema-006/nea-groundwater-network-context-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(network["sources"][0]["source_reported_facts"]["automatic_stations"], 7)
        self.assertEqual(network["sources"][1]["source_reported_facts"]["groundwater_monitoring_points"], 72)
        self.assertFalse(network["interpretation"]["seven_automatic_stations_2021_equals_72_points_2025"])


if __name__ == "__main__":
    unittest.main()
