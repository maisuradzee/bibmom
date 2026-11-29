from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-007/georgia-mhrm-status-reconciliation-2026-11-29.json"
SCHEMA = ROOT / "data/noema-007/georgia-mhrm-status-reconciliation-2026-11-29.schema.json"


class GeorgiaMhrmStatusReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_source_provenance(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])
        source_ids = {item["id"] for item in self.record["sources"]}
        self.assertEqual(len(source_ids), len(self.record["sources"]))
        self.assertTrue(all(item["source_id"] in source_ids for item in self.record["basin_plan_status_observations"]))

    def test_plan_development_consultation_and_approval_are_separate(self):
        observations = {item["source_id"]: item for item in self.record["basin_plan_status_observations"]}
        self.assertEqual(observations["NEA-2025-10-06"]["count"], 4)
        self.assertEqual(observations["GEO-OUTLOOK-MHRM-2026-10"]["status"], "reported_developed_by_project_partner")
        self.assertEqual(observations["GEO-OUTLOOK-MHRM-2026-10"]["count"], 7)
        self.assertEqual(observations["NEA-2026-11-25"]["status"], "consultation_and_discussion_recorded")
        self.assertEqual(observations["NEA-2026-11-25"]["count"], 7)
        self.assertEqual(observations["UNDP-MHEWS-PROJECT-UNDATED"]["status"], "reported_initiated")
        status = self.record["status_crosswalk"]
        self.assertIsNone(status["basin_plans_approved"])
        self.assertIsNone(status["basin_plans_publicly_published"])
        self.assertIsNone(status["basin_plans_operational"])
        self.assertFalse(status["end_to_end_warning_effectiveness_measured"])

    def test_undated_undp_page_is_not_silently_treated_as_latest(self):
        undp = next(x for x in self.record["sources"] if x["id"] == "UNDP-MHEWS-PROJECT-UNDATED")
        self.assertIn("undated", undp["publication_date"])
        self.assertIn("may be older", undp["note"])
        partner = next(x for x in self.record["sources"] if x["id"] == "GEO-OUTLOOK-MHRM-2026-10")
        self.assertIn("not a formal government approval", partner["note"])

    def test_station_and_readiness_denominators_are_preserved(self):
        systems = self.record["system_readiness_observations"]
        stations = systems["monitoring_stations"]
        self.assertEqual(stations["planned"], 154)
        self.assertEqual(stations["in_place"], 150)
        self.assertEqual(stations["meteorological"] + stations["hydrometeorological"] + stations["agrometeorological"], 150)
        self.assertEqual(stations["operational_status"], "not_fully_verified")
        self.assertEqual(systems["multi_hazard_risk_information_system"]["basins_with_information_uploaded"], 11)
        self.assertEqual(systems["multi_hazard_risk_information_system"]["public_data_sharing_protocol"], "still_to_be_agreed_per_undp_page")
        self.assertEqual(systems["forecasting"]["selected_basins"], 11)
        self.assertEqual(systems["municipal_emergency_plans"]["officially_adopted"], 6)
        self.assertEqual(systems["community_based_climate_risk_management"]["planning_completed"], 45)
        self.assertEqual(systems["community_based_climate_risk_management"]["non_structural_measures_ongoing"], 15)

    def test_basin_name_variants_are_preserved_not_silently_merged(self):
        observations = {item["source_id"]: item for item in self.record["basin_plan_status_observations"]}
        self.assertIn("Adjaristskali", observations["GEO-OUTLOOK-MHRM-2026-10"]["basins"])
        self.assertIn("Chorokhi-Acharistskali", observations["NEA-2026-11-25"]["basins"])

    def test_no_sensitive_community_or_private_operational_data(self):
        self.assertEqual(self.record["privacy"], {
            "personal_data_included": False,
            "household_data_included": False,
            "exact_vulnerable_community_coordinates_included": False,
            "nonpublic_risk_scores_included": False,
            "private_operational_data_included": False,
        })


if __name__ == "__main__":
    unittest.main()
