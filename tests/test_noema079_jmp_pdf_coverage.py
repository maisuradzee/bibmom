from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data/research.json"
PORTFOLIO = ROOT / "data/research-portfolio.json"
NOTE = ROOT / "research/preprints/NOEMA-2026-079-georgia-healthcare-facility-wash-2025.md"


class NOEMA079JMPPdfCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.portfolio = json.loads(PORTFOLIO.read_text(encoding="utf-8"))
        cls.note = NOTE.read_text(encoding="utf-8")
        cls.record = next(r for r in cls.catalogue["research"] if r["id"] == "NOEMA-2026-079")
        cls.stream = next(s for s in cls.portfolio["streams"] if s["id"] == "NOEMA-2026-095")

    def test_pdf_source_and_annex_pages_are_cited(self):
        source = next(s for s in self.record["sources"] if "jmp-2026-wash-hcf-launch-version.pdf" in s["url"])
        self.assertIn("Table 1 p.4", source["citation"])
        self.assertIn("Annex 3", source["citation"])

    def test_54_40_is_population_coverage_not_service_coverage(self):
        self.assertIn("54/40%", self.note)
        self.assertIn("54 countries representing 40% of the world's population", self.note)
        self.assertIn("seven of eight SDG regions", self.note)
        self.assertIn("two SDG regions with regional estimates", self.note)
        self.assertIn("source-data population coverage, not a service-coverage estimate", self.note)
        self.assertIn("separate 40% global basic-sanitation service estimate", self.note)

    def test_georgia_service_estimates_remain_separate(self):
        for value in ("85%", "23%", "80%", "42%", "44%"):
            self.assertIn(value, self.note)
        self.assertIn("Annex 3", self.note)
        self.assertIn("country workbook", self.note)

    def test_portfolio_preserves_machine_readable_workbook_gate(self):
        self.assertIn("54 countries", self.stream["next_step"])
        self.assertIn("40% of the global population", self.stream["next_step"])
        self.assertIn("seven of eight SDG regions", self.stream["next_step"])
        self.assertIn("two SDG regions with regional estimates", self.stream["next_step"])
        self.assertIn("XLSX remains unretrieved", self.stream["next_step"])
        self.assertIn("GLAAS", self.stream["next_step"])
        self.assertIn("Run137", self.stream["next_step"])
        self.assertIn("without creating a composite score", self.stream["next_step"])


if __name__ == "__main__":
    unittest.main()
