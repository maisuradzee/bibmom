from __future__ import annotations

import copy
import json
import unittest
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.historical_indicator_freshness import (
    HistoricalIndicatorError,
    assess_indicator_freshness,
    validate_indicator_snapshot,
)

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT_PATH = ROOT / "data/noema-006/wisgeorgia-c10-snapshot-2026-11-28.json"
SCHEMA_PATH = ROOT / "data/noema-006/wisgeorgia-c10-snapshot.schema.json"
SNAPSHOT = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


class AquaSignalWiseGeorgiaC10FreshnessTests(unittest.TestCase):
    def test_snapshot_schema_is_valid_and_closed(self):
        Draft202012Validator.check_schema(SCHEMA)
        errors = list(Draft202012Validator(SCHEMA, format_checker=FormatChecker()).iter_errors(SNAPSHOT))
        self.assertEqual(errors, [])

    def test_historical_period_is_not_current_operational_baseline(self):
        result = assess_indicator_freshness(SNAPSHOT)
        self.assertEqual(result["data_period_status"], "historical_only")
        self.assertFalse(result["current_operational_baseline_permitted"])

    def test_declared_annual_interval_is_exceeded_by_page_metadata(self):
        result = assess_indicator_freshness(SNAPSHOT)
        self.assertEqual(result["metadata_age_months"], 77)
        self.assertEqual(result["page_metadata_status"], "explicit_last_update_older_than_declared_annual_interval_with_unlabelled_related_date")
        self.assertTrue(result["page_metadata_ambiguity"])
        self.assertEqual(result["unlabelled_related_date_age_months"], 67)

    def test_indicator_scope_is_bod5_and_ammonium_only(self):
        self.assertEqual(SNAPSHOT["coverage"]["parameters"], ["BOD5", "ammonium"])
        self.assertEqual(SNAPSHOT["coverage"]["period_start_year"], 2004)
        self.assertEqual(SNAPSHOT["coverage"]["period_end_year"], 2018)

    def test_unlabelled_related_date_is_not_reinterpreted_as_last_update(self):
        result = assess_indicator_freshness(SNAPSHOT)
        self.assertEqual(SNAPSHOT["source"]["last_updated_month"], "2020-06")
        self.assertEqual(SNAPSHOT["source"]["related_indicator_listing_date"], "2021-04-13")
        self.assertEqual(result["metadata_age_months"], 77)
        self.assertEqual(result["unlabelled_related_date_age_months"], 67)

    def test_private_or_raw_data_is_rejected(self):
        record = copy.deepcopy(SNAPSHOT)
        record["privacy"]["precise_site_coordinates_included"] = True
        with self.assertRaises(HistoricalIndicatorError):
            validate_indicator_snapshot(record)

    def test_unknown_root_field_is_rejected(self):
        record = copy.deepcopy(SNAPSHOT)
        record["raw_samples"] = []
        with self.assertRaises(HistoricalIndicatorError):
            validate_indicator_snapshot(record)

    def test_future_data_period_is_rejected(self):
        record = copy.deepcopy(SNAPSHOT)
        record["coverage"]["period_end_year"] = 2027
        with self.assertRaises(HistoricalIndicatorError):
            validate_indicator_snapshot(record)

    def test_invalid_update_month_is_rejected(self):
        record = copy.deepcopy(SNAPSHOT)
        record["source"]["last_updated_month"] = "2020-13"
        with self.assertRaises(HistoricalIndicatorError):
            validate_indicator_snapshot(record)

    def test_metadata_age_recalculates_for_a_new_as_of_date(self):
        record = copy.deepcopy(SNAPSHOT)
        record["as_of"] = "2026-12-28"
        record["source"]["accessed_at"] = "2026-12-28"
        result = assess_indicator_freshness(record)
        self.assertEqual(result["metadata_age_months"], 78)


if __name__ == "__main__":
    unittest.main()
