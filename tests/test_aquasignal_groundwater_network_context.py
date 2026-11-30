from __future__ import annotations

import json
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-006"


class AquaSignalGroundwaterNetworkContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((DATA / "nea-groundwater-network-context-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((DATA / "nea-groundwater-network-context-2026-11-30.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        jsonschema.validate(self.snapshot, self.schema)

    def test_2021_automatic_station_claim_is_scoped_to_alazani(self):
        source = self.snapshot["sources"][0]["source_reported_facts"]
        self.assertEqual(source["automatic_stations"], 7)
        self.assertEqual(source["basin"], "Alazani artesian basin")
        self.assertEqual(len(source["municipalities"]), 4)
        self.assertEqual(source["data_submission"], "automatic_submission_to_NEA")

    def test_2025_groundwater_points_are_not_mislabeled_as_automatic_stations(self):
        source = self.snapshot["sources"][1]["source_reported_facts"]
        self.assertEqual(source["groundwater_monitoring_points"], 72)
        self.assertEqual(source["groundwater_unit"], "water_points")
        self.assertNotIn("automatic_stations", source)

    def test_surface_and_black_sea_denominators_remain_separate(self):
        source = self.snapshot["sources"][1]["source_reported_facts"]
        self.assertEqual(source["surface_water_monitoring_locations"], 238)
        self.assertEqual(source["black_sea_monitoring_locations"], 12)
        self.assertFalse(self.snapshot["interpretation"]["cross_matrix_aggregation_permitted"])

    def test_network_existence_does_not_establish_public_data_access(self):
        state = self.snapshot["interpretation"]
        self.assertTrue(state["network_existence_supported_by_official_reports"])
        self.assertFalse(state["public_station_payload_access_established"])
        self.assertFalse(state["public_telemetry_feed_established"])
        self.assertFalse(state["unique_station_count_established"])
        self.assertFalse(state["time_series_continuity_established"])

    def test_no_growth_trend_is_inferred_from_unmatched_units(self):
        self.assertFalse(self.snapshot["interpretation"]["seven_automatic_stations_2021_equals_72_points_2025"])
        self.assertIn("must not be joined into a growth trend", self.snapshot["interpretation"]["note"])


if __name__ == "__main__":
    unittest.main()
