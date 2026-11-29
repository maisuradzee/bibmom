from __future__ import annotations

import json
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/nea-2024-annual-report-crosscheck-2026-11-29.json"
SCHEMA = ROOT / "data/noema-006/nea-2024-annual-report-crosscheck.schema.json"


class Nea2024AnnualReportCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_validates(self):
        jsonschema.Draft202012Validator.check_schema(self.schema)
        jsonschema.validate(self.record, self.schema)

    def test_groundwater_counts_match_the_official_report(self):
        groundwater = self.record["groundwater_2024"]
        self.assertEqual(groundwater["monitoring_points"], 72)
        self.assertEqual(groundwater["reported_lab_samples"], 394)
        self.assertEqual(
            groundwater["analysis_or_sample_counts"],
            {
                "chemical": 142,
                "microbiological": 137,
                "heavy_metals": 100,
                "petroleum_products": 15,
            },
        )
        self.assertEqual(sum(groundwater["analysis_or_sample_counts"].values()), 394)
        self.assertTrue(groundwater["category_sum_matches_reported_total"])

    def test_regional_table_reconciles_to_reported_category_totals_without_unique_sample_claim(self):
        rows = self.record["groundwater_2024"]["regional_analysis_counts"]
        self.assertEqual(len(rows), 8)
        self.assertEqual(sum(row["reported_total"] for row in rows), 394)
        self.assertEqual(sum(row["chemical"] for row in rows), 142)
        self.assertEqual(sum(row["microbiological"] for row in rows), 137)
        self.assertEqual(sum(row["heavy_metals"] for row in rows), 100)
        self.assertEqual(sum(row["petroleum_products"] or 0 for row in rows), 15)
        for row in rows:
            if row["petroleum_products_reported_as_dash"]:
                self.assertIsNone(row["petroleum_products"])
            else:
                self.assertIsInstance(row["petroleum_products"], int)
            self.assertEqual(
                row["chemical"] + row["microbiological"] + row["heavy_metals"] + (row["petroleum_products"] or 0),
                row["reported_total"],
            )
        self.assertIn("regions absent from the table are not assumed", " ".join(self.record["guardrails"]))

    def test_arithmetic_does_not_authorize_category_percentages_or_unique_sample_claims(self):
        groundwater = self.record["groundwater_2024"]
        self.assertEqual(groundwater["categories_mutually_exclusive"], "not_stated")
        self.assertEqual(groundwater["unique_sample_semantics"], "not_verifiable_from_report_text")

    def test_nitrate_fieldwork_is_not_a_positive_detection_count(self):
        groundwater = self.record["groundwater_2024"]
        self.assertEqual(groundwater["nitrate_field_study_points"], 42)
        self.assertIsNone(groundwater["confirmed_nitrate_positive_points"])

    def test_two_new_stations_are_not_a_network_total(self):
        groundwater = self.record["groundwater_2024"]
        self.assertEqual(groundwater["automatic_stations_added_during_2024"], 2)
        self.assertIsNone(groundwater["total_automatic_station_count"])

    def test_surface_and_coastal_water_denominators_remain_separate(self):
        matrices = {item["matrix"]: item for item in self.record["separate_water_matrices"]}
        self.assertEqual(matrices["surface_water"]["monitoring_points"], 237)
        self.assertEqual(matrices["surface_water"]["reported_samples"], 2168)
        self.assertEqual(matrices["black_sea_coastal_water"]["stations"], 12)
        self.assertEqual(matrices["black_sea_coastal_water"]["frequency"], "monthly")
        self.assertIsNone(matrices["black_sea_coastal_water"]["reported_samples"])

    def test_surface_water_reporting_frames_are_not_treated_as_a_trend(self):
        self.assertTrue(any("331 points on 137 water bodies" in item for item in self.record["guardrails"]))

    def test_cross_publication_match_is_not_independent_audit(self):
        check = self.record["cross_publication_check"]
        self.assertEqual(check["agreement"], "reported_values_match")
        self.assertFalse(check["independent_measurement_audit"])
        self.assertFalse(check["resolves_72_vs_66_plus_8"])

    def test_public_boundary_contains_no_raw_or_personal_records(self):
        self.assertIn("Public aggregate counts and source metadata only", self.record["privacy_boundary"])


if __name__ == "__main__":
    unittest.main()
