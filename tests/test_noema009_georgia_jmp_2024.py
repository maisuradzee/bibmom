from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from noema_core.jmp_service_ladder import rural_urban_gap, summarize_drinking_water_geography

ROOT = Path(__file__).resolve().parents[1]


class GeorgiaJmp2024ServiceLadderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((ROOT / "data/noema-009/georgia-jmp-2024-service-ladder-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((ROOT / "data/noema-009/georgia-jmp-2024-service-ladder.schema.json").read_text(encoding="utf-8"))

    def test_source_page_locators_match_the_printed_pdf_tables(self):
        self.assertEqual(self.snapshot["drinking_water"]["at_least_basic"]["source_locator"], "Annex 3 p.120")
        self.assertEqual(self.snapshot["drinking_water"]["safely_managed"]["source_locator"], "Annex 3 p.121")
        self.assertEqual(self.snapshot["drinking_water"]["components"]["source_locator"], "Annex 3 p.121")
        refs = self.snapshot["source"]["references"]
        self.assertTrue(any("Annex 4, PDF p.138: at-least-basic sanitation" in x for x in refs))
        self.assertTrue(any("Annex 4, PDF p.139: safely managed sanitation" in x for x in refs))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema).validate(self.snapshot)

    def test_drinking_water_minimum_component_is_free_from_contamination(self):
        water = self.snapshot["drinking_water"]
        for geography in ("rural", "urban", "total"):
            row = {"safely_managed":water["safely_managed"][geography],"components":water["components"][geography],"at_least_basic":water["at_least_basic"][geography]}
            summary = summarize_drinking_water_geography(row)
            self.assertEqual(summary["binding_components"], ["free_from_contamination"])

    def test_rural_basic_not_safely_managed_gap_is_53_points(self):
        row = {"safely_managed":41,"components":{"accessible_on_premises":86,"available_when_needed":70,"free_from_contamination":41},"at_least_basic":94}
        self.assertEqual(summarize_drinking_water_geography(row)["basic_not_safely_managed_gap_pp"], {"operator":"=","value":53})

    def test_urban_censored_at_least_basic_value_keeps_strict_lower_bound(self):
        row = {"safely_managed":89,"components":{"accessible_on_premises":99,"available_when_needed":96,"free_from_contamination":89},"at_least_basic":{"operator":">","value":99}}
        self.assertEqual(summarize_drinking_water_geography(row)["basic_not_safely_managed_gap_pp"], {"operator":">","value":10})

    def test_total_basic_not_safely_managed_gap_is_26_points(self):
        row = {"safely_managed":71,"components":{"accessible_on_premises":94,"available_when_needed":86,"free_from_contamination":71},"at_least_basic":97}
        self.assertEqual(summarize_drinking_water_geography(row)["basic_not_safely_managed_gap_pp"], {"operator":"=","value":26})

    def test_safe_drinking_water_rural_urban_gap_is_48_points(self):
        self.assertEqual(rural_urban_gap(41,89),48)

    def test_safe_sanitation_rural_urban_gap_is_21_points(self):
        sanitation = self.snapshot["sanitation"]["safely_managed"]
        self.assertEqual(rural_urban_gap(sanitation["rural"],sanitation["urban"]),21)

    def test_at_least_basic_sanitation_gaps_are_source_rounded_differences(self):
        self.assertEqual(self.snapshot["sanitation"]["derived"]["basic_not_safely_managed_gap_pp"], {"rural":30,"urban":27,"total":28})

    def test_rejects_inconsistent_safe_water_minimum(self):
        row = {"safely_managed":45,"components":{"accessible_on_premises":86,"available_when_needed":70,"free_from_contamination":41},"at_least_basic":94}
        with self.assertRaisesRegex(ValueError,"minimum published component"):
            summarize_drinking_water_geography(row)

    def test_rejects_at_least_basic_below_safely_managed(self):
        row = {"safely_managed":71,"components":{"accessible_on_premises":94,"available_when_needed":86,"free_from_contamination":71},"at_least_basic":70}
        with self.assertRaisesRegex(ValueError,"cannot be below"):
            summarize_drinking_water_geography(row)

    def test_global_water_and_sanitation_gaps_remain_separate(self):
        global_context = self.snapshot["global_context"]
        self.assertEqual(global_context["people_without_safely_managed_drinking_water_billion"],2.1)
        self.assertEqual(global_context["people_without_safely_managed_sanitation_billion"],3.4)


if __name__ == "__main__":
    unittest.main()
