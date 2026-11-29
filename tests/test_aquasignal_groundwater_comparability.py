from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from noema_core.aquasignal_groundwater_comparability import (
    assess_groundwater_metric_comparability,
)

ROOT = Path(__file__).resolve().parents[1]


class AquaSignalGroundwaterDenominatorCrosswalkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(
            (ROOT / "data/noema-006/groundwater-monitoring-2024-2025-crosswalk-2026-11-30.json").read_text(encoding="utf-8")
        )
        cls.schema = json.loads(
            (ROOT / "data/noema-006/groundwater-monitoring-2024-2025-crosswalk.schema.json").read_text(encoding="utf-8")
        )

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema).validate(self.snapshot)

    def test_2024_and_2025_point_counts_are_not_silently_compared(self):
        comparison = next(x for x in self.snapshot["comparisons"] if x["comparison_id"] == "2024_assessed_points_vs_2025_lab_points")
        self.assertEqual(comparison["status"], "not_comparable")
        self.assertIn("point identity crosswalk", comparison["reasons"][0])

    def test_station_plus_automatic_station_arithmetic_does_not_prove_point_identity(self):
        comparison = next(x for x in self.snapshot["comparisons"] if x["comparison_id"] == "2025_network_stations_vs_lab_points")
        self.assertEqual(comparison["status"], "not_assessable")
        self.assertEqual(next(x for x in self.snapshot["arithmetic_checks"] if x["check_id"] == "2025_station_extension_sum")["result"], 74)

    def test_sample_totals_do_not_emit_year_over_year_growth(self):
        comparison = next(x for x in self.snapshot["comparisons"] if x["comparison_id"] == "2024_vs_2025_lab_sample_totals")
        self.assertEqual(comparison["status"], "not_assessable")
        self.assertIn("Do not calculate", comparison["allowed_statement"])

    def test_nitrate_fieldwork_points_are_not_positive_detections(self):
        nitrate_metrics = [x for x in self.snapshot["metrics"] if "nitrate" in x["metric_id"]]
        self.assertEqual({x["value"] for x in nitrate_metrics}, {42, 50})
        self.assertTrue(all(x["positive_detection_count"] is None for x in nitrate_metrics))

    def test_government_submission_is_not_mislabeled_as_protocol_party_reporting(self):
        source_ids = {source["source_id"] for source in self.snapshot["sources"]}
        self.assertIn("UNECE_PROTOCOL_STATUS_2025", source_ids)
        self.assertIn("not a party to the Protocol", " ".join(self.snapshot["limitations"]))

    def test_component_sum_is_arithmetic_only_not_unique_site_count(self):
        check = next(x for x in self.snapshot["arithmetic_checks"] if x["check_id"] == "2024_well_spring_component_sum")
        self.assertEqual(check["result"], 74)
        self.assertEqual(check["status"], "arithmetic_only")
        self.assertIn("does not state", check["limitation"])

    def test_metadata_gate_returns_not_assessable_for_missing_sampling_frame(self):
        left = {
            "metric_definition_id": "groundwater_lab_sample_count",
            "water_matrix": "groundwater",
            "unit": "samples",
            "denominator_definition": "all laboratory samples in year",
            "sampling_frame_id": None,
            "method_version": None,
            "category_exclusivity": "not_stated",
        }
        right = {**left, "sampling_frame_id": "unknown"}
        result = assess_groundwater_metric_comparability(left, right)
        self.assertEqual(result["status"], "not_assessable")
        self.assertIn("sampling_frame_id", result["missing_metadata"])

    def test_metadata_gate_blocks_different_metric_definitions(self):
        left = {
            "metric_definition_id": "assessed_water_points",
            "water_matrix": "groundwater",
            "unit": "points",
            "denominator_definition": "assessed points",
            "sampling_frame_id": "frame-a",
            "method_version": "v1",
            "category_exclusivity": "not_applicable",
        }
        right = {**left, "metric_definition_id": "laboratory_sampled_points"}
        result = assess_groundwater_metric_comparability(left, right)
        self.assertEqual(result["status"], "not_comparable")
        self.assertIn("metric_definition_id", result["mismatches"])

    def test_matching_complete_metadata_is_comparable_without_computing_a_rate(self):
        left = {
            "metric_definition_id": "groundwater_lab_sample_count",
            "water_matrix": "groundwater",
            "unit": "samples",
            "denominator_definition": "all eligible laboratory samples",
            "sampling_frame_id": "frame-2025-v1",
            "method_version": "method-1",
            "category_exclusivity": "mutually_exclusive",
        }
        result = assess_groundwater_metric_comparability(left, dict(left))
        self.assertEqual(result, {"status": "comparable", "mismatches": [], "missing_metadata": []})

    def test_non_object_metadata_is_rejected(self):
        with self.assertRaises(TypeError):
            assess_groundwater_metric_comparability([], {})


if __name__ == "__main__":
    unittest.main()
