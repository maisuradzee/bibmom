from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data/research.json"
PORTFOLIO = ROOT / "data/research-portfolio.json"


class PortfolioStreamCatalogueIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.portfolio = json.loads(PORTFOLIO.read_text(encoding="utf-8"))
        cls.records = {r["id"]: r for r in cls.catalogue["research"]}
        cls.streams = {s["id"]: s for s in cls.portfolio["streams"]}

    def test_five_active_streams_have_unique_dedicated_ids(self):
        self.assertEqual(len(self.streams), 5)
        self.assertIn("NOEMA-2026-094", self.streams)
        self.assertIn("NOEMA-2026-095", self.streams)
        self.assertNotIn("NOEMA-2026-006", self.streams)
        self.assertNotIn("NOEMA-2026-009", self.streams)

    def test_aquasignal_and_wash_have_matching_catalogue_records(self):
        self.assertEqual(self.records["NOEMA-2026-094"]["file"], "research/preprints/NOEMA-2026-094-aquasignal-groundwater-monitoring.md")
        self.assertEqual(self.records["NOEMA-2026-095"]["file"], "research/preprints/NOEMA-2026-095-global-hcf-wash-monitoring.md")
        self.assertEqual(self.records["NOEMA-2026-094"]["status"], "preliminary")
        self.assertEqual(self.records["NOEMA-2026-095"]["status"], "preliminary")

    def test_old_catalogue_ids_remain_their_original_studies(self):
        self.assertIn("WRP", self.records["NOEMA-2026-006"]["title"])
        self.assertIn("ნიტრატ", self.records["NOEMA-2026-009"]["title"])

    def test_aquasignal_regulatory_evidence_is_preliminary_and_bounded(self):
        record = self.records["NOEMA-2026-094"]
        self.assertEqual(record["status"], "preliminary")
        self.assertFalse(record["methodology"]["nea_rar_retrieved"])
        self.assertFalse(record["methodology"]["monitoring_plan_submission_verified"])
        self.assertEqual(record["methodology"]["decree447_article3_deadline"], "2026-12-01")
        urls = {source["url"] for source in record["sources"]}
        self.assertIn("https://www.matsne.gov.ge/ka/document/view/7000572", urls)
        self.assertIn("https://www.matsne.gov.ge/document/view/6991245?publication=0", urls)

    def test_global_wash_keeps_service_and_source_coverage_separate(self):
        record = self.records["NOEMA-2026-095"]
        self.assertEqual(record["status"], "preliminary")
        self.assertFalse(record["methodology"]["country_xlsx_retrieved"])
        self.assertEqual(record["methodology"]["environmental_cleaning_source_coverage"]["represented_global_population_pct"], 40)
        coverage = record["methodology"]["environmental_cleaning_source_coverage"]
        self.assertEqual(coverage["sdg_regions_with_regional_estimates"], 2)
        self.assertEqual(coverage["sdg_regions_with_any_country_data"], 7)
        self.assertEqual(sum(row["countries"] for row in coverage["regional_coverage_by_sdg_region"]), 54)
        self.assertEqual(record["methodology"]["global_2025_basic_service_pct"]["sanitation"], 40)
        self.assertEqual(record["methodology"]["global_2025_basic_service_pct"]["environmental_cleaning"], 59)

    def test_portfolio_ids_do_not_collide_with_unrelated_catalogue_records(self):
        self.assertIn("წყლის ხარისხის", self.streams["NOEMA-2026-094"]["problem"])
        self.assertIn("drinking-water access", self.streams["NOEMA-2026-095"]["problem"].lower())


if __name__ == "__main__":
    unittest.main()
