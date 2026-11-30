from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run131StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        cls.audit = (ROOT / "docs/run-audits/2026-11-30-run-131.md").read_text(encoding="utf-8")
        cls.catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        cls.portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        cls.source = json.loads((ROOT / "data/noema-007/wmo-roadmaps-2026-source-snapshot.json").read_text(encoding="utf-8"))
        cls.derived = json.loads((ROOT / "data/noema-007/wmo-roadmaps-2026-derived-results.json").read_text(encoding="utf-8"))

    def test_run130_merge_and_pages_deploy_are_pinned(self):
        for content in (self.readme, self.status, self.audit):
            self.assertIn("663c5ed2a5ebc02a40bdfe70f9a6073d6f286d22", content)
            self.assertIn("46466591298", content)
            self.assertIn("Pages", content)
        self.assertIn("46466591513", self.audit)
        self.assertIn("1,990 tests", self.audit)

    def test_wmo_roadmap_sample_boundary_and_arithmetic_are_preserved(self):
        countries = self.source["analyzed_countries"]
        self.assertEqual(len(countries), 35)
        self.assertEqual(len(set(countries)), 35)
        self.assertNotIn("Georgia", countries)
        result = self.derived["results"]
        self.assertFalse(result["georgia_in_analyzed_sample"])
        self.assertEqual(result["roadmaps_not_in_clear_budget_subset"], 15)
        self.assertEqual(result["budgeted_roadmaps_share_percent"], 57.1429)
        self.assertEqual(result["mean_identified_investment_per_budgeted_roadmap_usd"], 69000000)
        boundaries = " ".join(self.derived["interpretation_boundary"])
        self.assertIn("not evidence of zero budget", boundaries)
        self.assertIn("does not establish that Georgia has no national EW4All roadmap", boundaries)

    def test_existing_study_is_versioned_preliminary_not_published(self):
        records = self.catalogue["research"]
        self.assertEqual(len(records), 81)
        self.assertEqual(sum(x["status"] == "preliminary" for x in records), 81)
        self.assertEqual(sum(x["status"] == "published" for x in records), 0)
        record = next(x for x in records if x["id"] == "NOEMA-2026-042")
        self.assertEqual((record["version"], record["status"]), ("1.1", "preliminary"))
        self.assertTrue(any(x["url"] == self.source["source"]["url"] for x in record["sources"]))
        self.assertIn("not a representative cost benchmark", " ".join(record["limitations"]))

    def test_portfolio_and_governance_readback_are_explicit(self):
        self.assertEqual(len(self.portfolio["streams"]), 5)
        self.assertTrue(all(x["status"] == "active" for x in self.portfolio["streams"]))
        warning = next(x for x in self.portfolio["streams"] if x["id"] == "NOEMA-2026-007")
        self.assertIn("Run131", warning["status_detail"])
        self.assertTrue(any(x["url"] == self.source["source"]["url"] for x in warning["sources"]))
        for token in ("protected=false", "rulesets collection returned", "HTTP 403", "mergeability null/unknown", "14 ahead / 1,523 behind"):
            self.assertIn(token, self.audit)
        self.assertIn("No settings were changed", self.audit)


if __name__ == "__main__":
    unittest.main()
