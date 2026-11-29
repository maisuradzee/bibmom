from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/nea-2025-water-monitoring-aggregate-snapshot.json"
SCHEMA = ROOT / "data/noema-006/nea-2025-water-monitoring-aggregate-snapshot.schema.json"


class NEA2025ControlWellTerminologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(
            Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.data)
        )
        self.assertEqual(errors, [])

    def test_source_native_term_is_control_well(self):
        points = self.data["groundwater"]["nitrate_field_study_points"]
        self.assertEqual(points["source_term_control_well"], "საკონტროლო ჭა")
        self.assertEqual(points["control_well_translation"], "control well")
        self.assertEqual(points["control_wells"], 1)
        self.assertNotIn("source_term_household_well", points)
        self.assertNotIn("household_well_translation", points)
        self.assertNotIn("household_wells", points)

    def test_regional_point_types_reconcile_to_fifty(self):
        points = self.data["groundwater"]["nitrate_field_study_points"]
        rows = points["regional_counts"]
        self.assertEqual(sum(row["springs"] for row in rows), 30)
        self.assertEqual(sum(row["boreholes"] for row in rows), 19)
        self.assertEqual(sum(row["control_wells"] for row in rows), 1)
        self.assertEqual(sum(row["total"] for row in rows), 50)
        self.assertEqual(points["total"], 50)
        self.assertEqual(points["springs"] + points["boreholes"] + points["control_wells"], 50)

    def test_laboratory_analysis_groups_and_regional_rows_reconcile(self):
        groundwater = self.data["groundwater"]
        groups = groundwater["reported_sample_counts_by_analysis_group"]
        self.assertEqual(sum(groups.values()), 681)
        rows = groundwater["regional_lab_sample_counts"]
        for group in groups:
            self.assertEqual(sum(row[group] for row in rows), groups[group])
        self.assertEqual(sum(row["total"] for row in rows), 681)

    def test_surface_water_parameter_coverage_remains_a_separate_matrix(self):
        surface = self.data["surface_water"]
        self.assertEqual(surface["sampling_points"], 238)
        self.assertEqual(surface["sample_count"], 2571)
        self.assertEqual(surface["parameter_coverage_points"], 73)
        self.assertEqual(surface["parameter_coverage_scope"], "surface_water_only")

    def test_no_obsolete_household_well_field_names_remain(self):
        encoded = json.dumps(self.data, ensure_ascii=False)
        self.assertNotIn('"household_wells"', encoded)
        self.assertNotIn('"source_term_household_well"', encoded)
        self.assertNotIn('"household_well_translation"', encoded)
        self.assertIn("საკონტროლო ჭა", encoded)
        self.assertIn("control well", encoded)

    def test_nitrate_field_study_is_not_a_positive_detection_claim(self):
        points = self.data["groundwater"]["nitrate_field_study_points"]
        self.assertFalse(points["concentration_results_published"])
        self.assertFalse(points["laboratory_confirmation_published"])
        self.assertFalse(points["final_vulnerable_zone_designation_in_this_report"])

    def test_schema_rejects_the_obsolete_household_well_term(self):
        invalid = json.loads(json.dumps(self.data))
        points = invalid["groundwater"]["nitrate_field_study_points"]
        points["source_term_control_well"] = "საყოფაცხოვრებო ჭა"
        errors = list(
            Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(invalid)
        )
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
