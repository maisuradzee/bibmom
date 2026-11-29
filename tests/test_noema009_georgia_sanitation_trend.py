from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from noema_core.jmp_sanitation_trend import analyze_series, analyze_snapshot

ROOT = Path(__file__).resolve().parents[1]


class GeorgiaJmpSanitationTrendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((ROOT / "data/noema-009/georgia-jmp-sanitation-trend-2015-2024-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((ROOT / "data/noema-009/georgia-jmp-sanitation-trend-2015-2024-2026-11-30.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema).validate(self.snapshot)

    def test_sanitation_change_and_rural_urban_reversal(self):
        result = analyze_series(self.snapshot["series"][0])
        self.assertEqual(result["change_pp"], {"rural": 10, "urban": 65, "total": 42})
        self.assertEqual(result["urban_minus_rural_pp"], {"2015": -34, "2024": 21})
        self.assertTrue(result["urban_rural_order_reversed"])
        self.assertEqual(result["urban_rural_gap_shift_pp"], 55)

    def test_sanitation_total_change_matches_report_figure(self):
        result = analyze_series(self.snapshot["series"][0])
        self.assertEqual(result["change_pp"]["total"], self.snapshot["series"][0]["reported_total_change_pp"])

    def test_drinking_water_comparator_does_not_show_order_reversal(self):
        result = analyze_series(self.snapshot["series"][1])
        self.assertEqual(result["change_pp"], {"rural": 1, "urban": 6, "total": 6})
        self.assertEqual(result["urban_minus_rural_pp"], {"2015": 43, "2024": 48})
        self.assertFalse(result["urban_rural_order_reversed"])

    def test_source_total_is_preserved_not_recomputed_as_average(self):
        sanitation = self.snapshot["series"][0]
        self.assertEqual(sanitation["years"][0]["total"], 21)
        self.assertEqual(sanitation["years"][1]["total"], 63)
        self.assertEqual(analyze_series(sanitation)["change_pp"]["total"], 42)

    def test_every_result_refuses_causal_attribution(self):
        for result in analyze_snapshot(self.snapshot).values():
            self.assertEqual(result["causal_attribution"], "not_established")

    def test_rejects_noninteger_or_boolean_percentages(self):
        for bad in (True, 42.0, -1, 101):
            series = json.loads(json.dumps(self.snapshot["series"][0]))
            series["years"][0]["rural"] = bad
            with self.assertRaisesRegex(ValueError, "integer percentage"):
                analyze_series(series)

    def test_rejects_nonincreasing_years(self):
        series = json.loads(json.dumps(self.snapshot["series"][0]))
        series["years"][1]["year"] = 2015
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            analyze_series(series)

    def test_rejects_mismatched_reported_total_change(self):
        series = json.loads(json.dumps(self.snapshot["series"][0]))
        series["reported_total_change_pp"] = 41
        with self.assertRaisesRegex(ValueError, "reported total change"):
            analyze_series(series)

    def test_rejects_duplicate_indicators(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        snapshot["series"].append(snapshot["series"][0])
        with self.assertRaisesRegex(ValueError, "duplicate indicator_code"):
            analyze_snapshot(snapshot)


if __name__ == "__main__":
    unittest.main()
