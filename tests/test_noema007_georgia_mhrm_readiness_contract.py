from __future__ import annotations

import copy
import json
import math
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-007/georgia-mhrm-status-reconciliation-2026-11-29.json"
SCHEMA = ROOT / "data/noema-007/georgia-mhrm-status-reconciliation-2026-11-29.schema.json"


class GeorgiaMhrmReadinessContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_nested_schema_and_source_provenance(self):
        Draft202012Validator.check_schema(self.schema)
        validator = Draft202012Validator(self.schema, format_checker=FormatChecker())
        self.assertEqual(list(validator.iter_errors(self.record)), [])
        source_ids = {item["id"] for item in self.record["sources"]}
        for observation in self.record["basin_plan_status_observations"]:
            self.assertIn(observation["source_id"], source_ids)
        for observation in self.record["system_readiness_observations"].values():
            self.assertIn(observation["source_id"], source_ids)

    def test_station_placement_arithmetic_is_not_operational_readiness(self):
        stations = self.record["system_readiness_observations"]["monitoring_stations"]
        self.assertEqual(stations["meteorological"] + stations["hydrometeorological"] + stations["agrometeorological"], stations["in_place"])
        derived = stations["derived_placement"]
        self.assertEqual(stations["planned"] - stations["in_place"], derived["not_reported_in_place"])
        self.assertTrue(math.isclose(derived["in_place_share"], 150 / 154, rel_tol=0, abs_tol=1e-15))
        self.assertEqual(derived["evidence_label"], "INFERENCE")
        self.assertIn("not verified commissioning", derived["interpretation"])
        self.assertEqual(stations["operational_status"], "not_fully_verified")
        self.assertEqual(stations["operational_metrics"], {
            "commissioned_count": None,
            "uptime_fraction": None,
            "telemetry_freshness_hours": None,
            "forecast_skill_score": None,
        })

    def test_other_readiness_counts_reconcile_without_status_promotion(self):
        systems = self.record["system_readiness_observations"]
        municipal = systems["municipal_emergency_plans"]
        self.assertEqual(municipal["officially_adopted"] + municipal["not_yet_adopted_per_page"], municipal["developed"])
        community = systems["community_based_climate_risk_management"]
        self.assertLessEqual(community["non_structural_measures_ongoing"], community["planning_completed"])
        self.assertLessEqual(community["planning_completed"], community["most_vulnerable_communities_identified"])
        flood = systems["flood_protection_works"]
        self.assertEqual(flood["works_finalized"] + 1 + flood["other_unreported_statuses"], flood["locations"])
        self.assertEqual(systems["multi_hazard_risk_information_system"]["public_data_sharing_protocol"], "still_to_be_agreed_per_undp_page")
        self.assertEqual(self.record["status_crosswalk"]["basin_plans_approved"], None)
        self.assertFalse(self.record["status_crosswalk"]["end_to_end_warning_effectiveness_measured"])

    def test_nested_unknown_fields_are_rejected(self):
        invalid = copy.deepcopy(self.record)
        invalid["system_readiness_observations"]["monitoring_stations"]["operational_status_verified"] = True
        errors = list(Draft202012Validator(self.schema).iter_errors(invalid))
        self.assertTrue(any("operational_status_verified" in str(error.message) for error in errors))

    def test_privacy_boundary_remains_closed(self):
        self.assertEqual(self.record["privacy"], {
            "personal_data_included": False,
            "household_data_included": False,
            "exact_vulnerable_community_coordinates_included": False,
            "nonpublic_risk_scores_included": False,
            "private_operational_data_included": False,
        })


if __name__ == "__main__":
    unittest.main()
