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
        self.assertIn("nitrate", self.records["NOEMA-2026-009"]["title"].lower())

    def test_portfolio_ids_do_not_collide_with_unrelated_catalogue_records(self):
        self.assertEqual(self.streams["NOEMA-2026-094"]["problem"], "AquaSignal")
        self.assertIn("global WASH", self.streams["NOEMA-2026-095"]["problem"].lower())


if __name__ == "__main__":
    unittest.main()
