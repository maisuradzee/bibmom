from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from reproduce_noema007_wmo_roadmaps import reproduce


class Noema007WmoRoadmapTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads((ROOT / "data/noema-007/wmo-roadmaps-2026-source-snapshot.json").read_text(encoding="utf-8"))
        self.frozen = json.loads((ROOT / "data/noema-007/wmo-roadmaps-2026-derived-results.json").read_text(encoding="utf-8"))
        self.source_schema = json.loads((ROOT / "data/noema-007/wmo-roadmaps-2026-source-snapshot.schema.json").read_text(encoding="utf-8"))
        self.derived_schema = json.loads((ROOT / "data/noema-007/wmo-roadmaps-2026-derived-results.schema.json").read_text(encoding="utf-8"))

    def test_published_aggregate_arithmetic_matches_frozen_result(self):
        self.assertEqual(reproduce(self.snapshot), self.frozen)
        self.assertEqual(self.frozen["results"]["budgeted_roadmaps_share_percent"], 57.1429)
        self.assertEqual(self.frozen["results"]["mean_identified_investment_per_budgeted_roadmap_usd"], 69000000)
        self.assertEqual(self.frozen["results"]["roadmaps_not_in_clear_budget_subset"], 15)

    def test_country_list_is_complete_unique_and_does_not_overclaim_georgia(self):
        countries = self.snapshot["analyzed_countries"]
        self.assertEqual(len(countries), 35)
        self.assertEqual(len(set(countries)), 35)
        self.assertNotIn("Georgia", countries)
        result = reproduce(self.snapshot)["results"]
        self.assertFalse(result["georgia_in_analyzed_sample"])
        self.assertIn("does not establish that Georgia has no national EW4All roadmap", " ".join(self.frozen["interpretation_boundary"]))

    def test_country_list_matches_official_wmo_footnote_2_reconciliation(self):
        verification = self.snapshot["source"]["country_list_verification"]
        self.assertEqual(verification["status"], "exact_match")
        self.assertEqual(verification["source_country_count"], 35)
        self.assertEqual(verification["snapshot_country_count"], 35)
        self.assertEqual(verification["matched_count"], 35)
        self.assertEqual(verification["missing"], [])
        self.assertEqual(verification["extra"], [])

    def test_incomplete_official_country_reconciliation_fails_closed(self):
        changed = json.loads(json.dumps(self.snapshot))
        changed["source"]["country_list_verification"]["missing"] = ["Georgia"]
        with self.assertRaisesRegex(ValueError, "source snapshot schema validation failed"):
            reproduce(changed)

    def test_clear_budget_subset_is_not_treated_as_zero_budget_for_other_roadmaps(self):
        self.assertEqual(self.frozen["results"]["roadmaps_not_in_clear_budget_subset"], 15)
        self.assertIn("not evidence of zero budget", " ".join(self.frozen["interpretation_boundary"]))
        self.assertIn("not a representative cost benchmark", " ".join(self.frozen["interpretation_boundary"]))

    def test_source_and_derived_schemas_validate(self):
        Draft202012Validator.check_schema(self.source_schema)
        Draft202012Validator(self.source_schema, format_checker=FormatChecker()).validate(self.snapshot)
        Draft202012Validator.check_schema(self.derived_schema)
        Draft202012Validator(self.derived_schema, format_checker=FormatChecker()).validate(self.frozen)

    def test_impossible_budget_count_is_rejected_by_closed_source_schema(self):
        changed = json.loads(json.dumps(self.snapshot))
        changed["reported_aggregates"]["roadmaps_with_clear_budget_allocations"] = 36
        with self.assertRaisesRegex(ValueError, "source snapshot schema validation failed"):
            reproduce(changed)

    def test_georgia_substitution_is_rejected_by_frozen_country_list(self):
        changed = json.loads(json.dumps(self.snapshot))
        changed["analyzed_countries"][-1] = "Georgia"
        with self.assertRaisesRegex(ValueError, "source snapshot schema validation failed"):
            reproduce(changed)

    def test_cli_check_compares_against_frozen_result(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/reproduce_noema007_wmo_roadmaps.py"), "--check"],
            cwd=ROOT, capture_output=True, text=True, timeout=15, check=True,
        )
        self.assertIn("country-sample boundary match", result.stdout)


if __name__ == "__main__":
    unittest.main()
