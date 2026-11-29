from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-007/georgia-river-basin-mhrm-planning-2026-11-29.json"
SCHEMA = ROOT / "data/noema-007/georgia-river-basin-mhrm-planning.schema.json"


class GeorgiaRiverBasinPlanningEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_source_ids(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])
        source_ids = {item["id"] for item in self.record["sources"]}
        self.assertEqual(len(source_ids), len(self.record["sources"]))
        self.assertTrue(all(item["source_id"] in source_ids for item in [
            self.record["previously_reported_plans"],
            self.record["2026_consultation_group"],
            self.record["earlier_risk_validation"],
        ]))

    def test_four_prior_plans_and_seven_consulted_basins_are_distinct(self):
        prior = self.record["previously_reported_plans"]
        current = self.record["2026_consultation_group"]
        self.assertEqual(prior["count"], 4)
        self.assertEqual(current["count"], 7)
        self.assertEqual(len(set(prior["basins"]) & {x["name"] for x in current["basins"]}), 0)
        self.assertEqual(prior["status"], "reported_prepared")
        self.assertEqual(current["status"], "consultation_and_discussion_recorded")

    def test_seven_named_basins_and_regions_match_official_notice(self):
        basins = {item["name"]: item["region"] for item in self.record["2026_consultation_group"]["basins"]}
        self.assertEqual(basins, {
            "Alazani": "Eastern Georgia",
            "Iori": "Eastern Georgia",
            "Mtkvari": "Eastern Georgia",
            "Khrami-Ktsia": "Eastern Georgia",
            "Chorokhi-Acharistskali": "Western Georgia",
            "Enguri": "Western Georgia",
            "Rioni": "Western Georgia",
        })

    def test_programme_target_and_hazards_are_not_operational_completion(self):
        programme = self.record["programme"]
        self.assertEqual(programme["total_target_basins"], 11)
        self.assertEqual(len(programme["hazard_scope"]), 7)
        status = self.record["implementation_status"]
        self.assertIsNone(status["basin_plans_approved"])
        self.assertIsNone(status["basin_plans_published"])
        self.assertIsNone(status["basin_plans_operational"])
        self.assertFalse(status["end_to_end_warning_performance_measured"])

    def test_consultation_is_not_misreported_as_plan_approval(self):
        current = self.record["2026_consultation_group"]
        self.assertIn("consultation", current["status"])
        self.assertIn("not plan approval", current["note"])

    def test_no_sensitive_community_information_is_stored(self):
        self.assertEqual(self.record["privacy"], {
            "personal_data_included": False,
            "household_data_included": False,
            "exact_vulnerable_community_coordinates_included": False,
            "nonpublic_risk_scores_included": False,
            "private_operational_data_included": False,
        })


if __name__ == "__main__":
    unittest.main()
