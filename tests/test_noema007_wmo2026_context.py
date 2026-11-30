from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data/research.json"
PORTFOLIO = ROOT / "data/research-portfolio.json"
NOTE = ROOT / "research/preprints/NOEMA-2026-007-wrp2025-warning-action-reproduction.md"


class NOEMA007WMO2026ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.portfolio = json.loads(PORTFOLIO.read_text(encoding="utf-8"))
        cls.note = NOTE.read_text(encoding="utf-8")
        cls.record = next(r for r in cls.catalogue["research"] if r["id"] == "NOEMA-2026-007")
        cls.stream = next(s for s in cls.portfolio["streams"] if s["id"] == "NOEMA-2026-007")

    def test_wmo_source_metadata_is_pinned(self):
        sources = {s["url"]: s for s in self.record["sources"]}
        report = sources["https://public.wmo.int/resources/publication-series/global-status-of-multi-hazard-early-warning-systems/gsmhews-2026"]
        release = sources["https://public.wmo.int/news/media-centre/early-warning-protection-expands-worldwide"]
        self.assertEqual(report["publication_date"], "2026-11-11")
        self.assertEqual(release["publication_date"], "2026-11-11")
        self.assertEqual(report["accessed_at"], "2026-11-30")

    def test_country_level_and_respondent_level_evidence_are_separated(self):
        self.assertIn("136 countries (70%)", self.record["summary"])
        self.assertIn("not causal", self.record["summary"])
        self.assertIn("different units, reference periods, denominators", self.note)
        self.assertIn("No country-level join", self.note)

    def test_four_pillar_gap_and_association_are_not_overstated(self):
        self.assertIn("fewer than half", self.note.lower())
        self.assertIn("6.1 times lower", self.note)
        self.assertIn("3.2 times fewer", self.note)
        self.assertIn("associations, not causal effects", self.note)

    def test_portfolio_keeps_appendix_c_as_next_evidence_gate(self):
        self.assertIn("136 countries", self.stream["next_step"])
        self.assertIn("Appendix C", self.stream["next_step"])
        self.assertIn("respondent-level", self.stream["next_step"])


if __name__ == "__main__":
    unittest.main()
