from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/georgia-sdg6-wash-snapshot-2026-11-29.json"
SCHEMA = ROOT / "data/noema-009/georgia-sdg6-wash-snapshot.schema.json"


class GeorgiaSdg6WashSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.indicators = {item["indicator_code"]: item for item in cls.record["indicators"]}

    def test_record_matches_closed_schema_and_sources_are_referenced(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])
        source_ids = {source["id"] for source in self.record["sources"]}
        self.assertTrue(all(item["source_id"] in source_ids for item in self.record["indicators"]))
        self.assertEqual(len(source_ids), len(self.record["sources"]))

    def test_official_values_keep_their_reference_years_and_units(self):
        self.assertEqual((self.indicators["6.1.1"]["value"], self.indicators["6.1.1"]["reference_period"], self.indicators["6.1.1"]["unit"]), (71, "2024", "percent_of_population"))
        self.assertEqual((self.indicators["6.2.1a"]["value"], self.indicators["6.2.1a"]["reference_period"], self.indicators["6.2.1a"]["unit"]), (63, "2024", "percent_of_population"))
        self.assertEqual((self.indicators["6.3.1"]["value"], self.indicators["6.3.1"]["reference_period"], self.indicators["6.3.1"]["unit"]), (50, "2024", "percent_of_generated_domestic_wastewater_flow"))
        self.assertEqual((self.indicators["6.3.2"]["value"], self.indicators["6.3.2"]["reference_period"], self.indicators["6.3.2"]["unit"]), (92, "2023", "percent_of_assessed_monitored_water_bodies"))
        self.assertEqual((self.indicators["6.5.2"]["value"], self.indicators["6.5.2"]["reference_period"], self.indicators["6.5.2"]["unit"]), (0, "2023", "percent_of_transboundary_basin_area"))

    def test_denominators_and_scope_limits_are_explicit(self):
        self.assertIn("does not expose", self.indicators["6.1.1"]["denominator_definition"])
        self.assertIn("does not expose", self.indicators["6.3.1"]["denominator_definition"])
        self.assertIn("does not expose", self.indicators["6.3.2"]["denominator_definition"])
        self.assertIn("not shown", self.indicators["6.5.2"]["denominator_definition"])
        self.assertIn("no industrial wastewater", self.indicators["6.3.1"]["note"])

    def test_unlike_indicators_cannot_be_aggregated_or_used_causally(self):
        self.assertFalse(self.record["cross_indicator_aggregation_permitted"])
        self.assertFalse(self.record["causal_inference_permitted"])
        decisions = {(item["left_indicator_id"], item["right_indicator_id"]): item for item in self.record["comparability_decisions"]}
        self.assertEqual(len(decisions), 5)
        self.assertTrue(all(item["status"] == "NOT_COMPARABLE" for item in decisions.values()))

    def test_domestic_wastewater_flow_mix_keeps_source_rounding_and_is_not_a_treatment_rate(self):
        mix = self.record["domestic_wastewater_flow_mix"]
        components = {item["source_type"]: item["value"] for item in mix["components"]}
        self.assertEqual(components, {"sewers": 68, "septic_tanks": 4.1, "other_sanitation_facilities": 28})
        self.assertAlmostEqual(sum(components.values()), 100.1)
        self.assertEqual(mix["displayed_sum"], 100.1)
        self.assertIn("do not renormalise", mix["sum_tolerance_note"])
        self.assertFalse(mix["treatment_performance_by_source_extracted"])
        self.assertIn("not household population shares or treatment rates", mix["note"])

    def test_zero_transboundary_value_is_not_interpreted_as_no_agreements(self):
        item = self.indicators["6.5.2"]
        self.assertEqual(item["value"], 0)
        self.assertIn("does not prove", item["note"])
        self.assertIn("all four operational criteria", item["note"])

    def test_ambient_water_value_is_not_drinking_water_potability(self):
        item = self.indicators["6.3.2"]
        self.assertIn("not a household drinking-water potability rate", item["note"])
        self.assertIn("80% measurement-compliance rule", item["note"])

    def test_live_page_snapshot_is_not_claimed_as_hashed_source_bytes(self):
        self.assertFalse(self.record["source_page"]["raw_bytes_saved"])
        self.assertIsNone(self.record["source_page"]["raw_sha256"])
        self.assertFalse(self.record["raw_source_bytes_saved"])
        self.assertIsNone(self.record["raw_source_sha256"])

    def test_no_private_or_microdata_are_present(self):
        self.assertEqual(self.record["privacy"], {
            "raw_microdata_included": False,
            "personal_data_included": False,
            "household_identifiers_included": False,
            "exact_site_coordinates_included": False,
            "private_operational_data_included": False,
        })


if __name__ == "__main__":
    unittest.main()
