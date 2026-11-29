from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_noema007_mhews_progress import DEFAULT_INPUT, reproduce

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "data/noema-007/georgia-mhews-progress-reconciliation.schema.json"


class GeorgiaMhewsProgressReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DEFAULT_INPUT.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_closed_schema_and_source_provenance(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])
        source_ids = [source["id"] for source in self.record["sources"]]
        self.assertEqual(len(source_ids), len(set(source_ids)))
        self.assertTrue(all(
            observation["source_id"] in source_ids
            for observation in self.record["station_observations"] + self.record["community_observations"]
        ))

    def test_station_category_sums_and_source_specific_ratios_reproduce(self):
        result = reproduce(self.record)
        self.assertEqual(result, self.record["reproduced_arithmetic"])
        self.assertEqual(result["station_observations"], [
            {"source_id": "UNDP-STORY-2025-11-04", "category_sum": 143, "placement_share_percent": 92.857143},
            {"source_id": "UNDP-CLIMATE-DISASTERS-UNDATED", "category_sum": 150, "placement_share_percent": 97.402597},
        ])
        self.assertEqual(result["count_difference"], 7)

    def test_station_difference_is_not_claimed_as_verified_growth(self):
        reconciliation = self.record["reconciliation"]
        self.assertEqual(reconciliation["station_count_difference_interpretation"], "UNRESOLVED_SOURCE_SNAPSHOT_AND_TAXONOMY")
        self.assertFalse(reconciliation["station_taxonomies_comparable"])
        self.assertFalse(reconciliation["station_installation_increase_verified"])
        self.assertFalse(reconciliation["current_station_inventory_verified"])
        self.assertIsNone(reconciliation["commissioned_station_count"])
        self.assertIsNone(reconciliation["station_uptime_fraction"])
        self.assertIsNone(reconciliation["telemetry_freshness_hours"])
        self.assertIsNone(reconciliation["forecast_skill_score"])

    def test_may_2026_community_target_is_not_completion_evidence(self):
        observations = {x["source_id"]: x for x in self.record["community_observations"]}
        may_release = observations["UNDP-PRESS-2026-05-11"]
        self.assertEqual(may_release["western_target_by_2026_05_31"], 50)
        self.assertEqual(may_release["claim_type"], "prospective_target_not_completion_evidence")
        self.assertFalse(self.record["reconciliation"]["western_50_community_target_completion_verified"])
        self.assertIsNone(self.record["reconciliation"]["current_community_plan_completion_count"])
        self.assertFalse(self.record["reconciliation"]["community_protective_outcomes_measured"])

    def test_projected_beneficiaries_are_not_realized_reach(self):
        reach = self.record["programme"]["projected_direct_beneficiaries"]
        self.assertEqual(reach["people_up_to"], 1700000)
        self.assertEqual(reach["population_share"], 0.4)
        self.assertEqual(reach["evidence_status"], "PROJECTED_NOT_REALIZED")

    def test_no_private_or_sensitive_location_data(self):
        self.assertEqual(self.record["privacy"], {
            "personal_data_included": False,
            "household_data_included": False,
            "exact_vulnerable_community_coordinates_included": False,
            "nonpublic_station_coordinates_included": False,
            "private_operational_data_included": False,
        })


if __name__ == "__main__":
    unittest.main()
