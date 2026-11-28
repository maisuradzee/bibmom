from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.reporting_status import classify_reported_cell

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT_PATH = ROOT / "data/noema-006/georgia-2025-drinking-water-reporting-completeness-2026-11-29.json"
SCHEMA_PATH = ROOT / "data/noema-006/georgia-2025-drinking-water-reporting-completeness.schema.json"


class GeorgiaDrinkingWaterReportingCompletenessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self) -> None:
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.snapshot)

    def test_blank_chemical_fields_are_not_zero(self) -> None:
        fields = self.snapshot["chemical_quality"]["compliance_percentage_fields"]
        self.assertEqual({item["parameter"] for item in fields}, {"arsenic", "fluoride", "lead", "nitrate"})
        for item in fields:
            self.assertEqual(item["status"], "not_reported")
            self.assertIsNone(item["value"])
            self.assertEqual(classify_reported_cell(item["value"]), "not_reported")

    def test_reported_zero_is_distinct_from_blank(self) -> None:
        self.assertEqual(classify_reported_cell(0), "reported_zero")
        self.assertEqual(classify_reported_cell(0.0), "reported_zero")
        self.assertEqual(classify_reported_cell(None), "not_reported")
        self.assertEqual(classify_reported_cell("   "), "not_reported")

    def test_ecoli_values_keep_missing_denominators(self) -> None:
        values = self.snapshot["ecoli"]["values"]
        self.assertEqual([(row["year"], row["percentage"]) for row in values], [
            (2005, 25.0), (2019, 34.0), (2024, 40.3)
        ])
        self.assertTrue(all(row["denominator_status"] == "not_reported" for row in values))
        self.assertTrue(all(row["urban_rural_breakdown_status"] == "not_reported" for row in values))

    def test_population_shares_are_not_added(self) -> None:
        context = self.snapshot["population_coverage"]
        self.assertEqual(
            context["centralized_connection_share_percent"] + context["other_local_supply_share_percent"],
            101
        )
        self.assertFalse(context["additive_interpretation_allowed"])

    def test_narrative_locations_do_not_fill_the_blank_primary_origin_field(self) -> None:
        frame = self.snapshot["sampling_frame"]
        self.assertEqual(len(frame["narrative_sampling_locations"]), 3)
        self.assertEqual(frame["primary_origin_question_status"], "not_reported")

    def test_invalid_numeric_cells_fail_closed(self) -> None:
        with self.assertRaises(ValueError):
            classify_reported_cell(True)
        with self.assertRaises(ValueError):
            classify_reported_cell(float("nan"))
        with self.assertRaises(TypeError):
            classify_reported_cell({"value": 0})


if __name__ == "__main__":
    unittest.main()
