from __future__ import annotations

import copy
import json
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_aquasignal_wisgeorgia_quality_catalogue import (
    SCHEMA, SNAPSHOT, reproduce, validate_snapshot,
)


class WiseGeorgiaQualityCatalogueTests(unittest.TestCase):
    def test_wisgeorgia_quality_catalogue_snapshot_reproduces(self):
        result = reproduce()
        self.assertEqual(result["access_status"], "html_table_visible")
        self.assertEqual(result["reuse_permission_status"], "not_verified")
        self.assertEqual(result["river_table_period"], [2004, 2018])
        self.assertEqual(result["groundwater_table_period"], [2016, 2017])
        self.assertEqual(result["unresolved_reconciliation_count"], 2)
        self.assertFalse(result["raw_rows_published"])
        self.assertFalse(result["current_2026_baseline"])

    def test_snapshot_schema_is_valid(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)

    def test_all_rights_reserved_blocks_unverified_reuse(self):
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        changed = copy.deepcopy(snapshot)
        changed["source"]["reuse_notice"] = "OPEN DATA"
        with self.assertRaises(Exception):
            validate_snapshot(changed, schema)

    def test_site_denominator_difference_keeps_methodology_but_requires_station_crosswalk(self):
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        self.assertEqual(snapshot["indicator_crosswalk"]["C10"]["scope_reconciliation_status"], "plausibly_explained_not_verified")
        self.assertIn("same monitoring points", snapshot["indicator_methodology"]["C10"]["aggregate_series_filter"])
        self.assertEqual(snapshot["indicator_methodology"]["C11"]["groundwater_points_used_in_indicator_analysis"], 34)

    def test_groundwater_nitrate_basis_conflict_cannot_be_silently_resolved(self):
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        changed = copy.deepcopy(snapshot)
        changed["indicator_crosswalk"]["C11"]["groundwater_nitrate_basis_status"] = "resolved"
        with self.assertRaises(Exception):
            validate_snapshot(changed, schema)

    def test_raw_observations_or_coordinates_cannot_be_added(self):
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        changed = copy.deepcopy(snapshot)
        changed["privacy"]["raw_station_rows_included"] = True
        with self.assertRaises(Exception):
            validate_snapshot(changed, schema)


if __name__ == "__main__":
    unittest.main()
