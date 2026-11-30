from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run135StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        cls.audit = (ROOT / "docs/run-audits/2026-11-30-run-135.md").read_text(encoding="utf-8")
        cls.catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        cls.portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        cls.coverage = json.loads((ROOT / "data/noema-009/jmp-hcf-2026-coverage-2026-11-30.json").read_text(encoding="utf-8"))

    def test_run135_links_and_merge_are_synchronized(self):
        for content in (self.readme, self.status, self.audit):
            self.assertIn("Run135", content)
            self.assertIn("7cb7ef330222c7f03fc9eb6deacda2bde3f2f147", content)
            self.assertIn("46491196521", content)
        self.assertIn("pull/589", self.readme)
        self.assertIn("pull/589", self.status)
        self.assertIn("NOEMA-2026-134", self.audit)

    def test_catalogue_remains_preliminary_after_run137_identity_additions(self):
        records = self.catalogue["research"]
        self.assertEqual(len(records), 83)
        self.assertEqual(sum(item["status"] == "preliminary" for item in records), 83)
        self.assertEqual(sum(item["status"] == "published" for item in records), 0)
        self.assertFalse(any(item.get("id") == "NOEMA-2026-135" for item in records))

    def test_five_stream_portfolio_records_run135_coverage_correction(self):
        streams = self.portfolio["streams"]
        self.assertEqual(len(streams), 5)
        self.assertTrue(all(item["status"] == "active" for item in streams))
        wash = next(item for item in streams if item["id"] == "NOEMA-2026-095")
        self.assertIn("Run137", wash["next_step"])
        self.assertIn("54 countries and two regions", wash["next_step"])

    def test_coverage_record_keeps_environmental_cleaning_unknown(self):
        coverage = self.coverage["coverage"]
        self.assertIsNone(coverage["global_population_covered_pct"]["environmental_cleaning"])
        self.assertEqual(coverage["countries_with_estimates"]["environmental_cleaning"], 54)
        self.assertEqual(coverage["sdg_regions_with_estimates"]["environmental_cleaning"], 2)


if __name__ == "__main__":
    unittest.main()
