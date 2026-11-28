from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.analyze_noema005_run71_scaling import derive_scaling, OUTPUT, ROOT


class Run71ScalingAnalysisTests(unittest.TestCase):
    def test_derived_ratios_match_frozen_snapshot(self) -> None:
        derived = derive_scaling()
        frozen = json.loads(OUTPUT.read_text(encoding="utf-8"))
        self.assertEqual(derived, frozen)
        ratios = [row["ratio_8_over_4"] for row in derived["comparisons"]]
        self.assertEqual(ratios, [0.991092, 1.017853, 1.000776, 0.985363])
        self.assertEqual(
            {row["direction"] for row in derived["comparisons"]},
            {"8_worker_lower_median", "8_worker_higher_median"},
        )
        self.assertFalse(derived["conclusion"]["consistent_8_worker_advantage"])

    def test_derived_snapshot_matches_closed_schema(self) -> None:
        snapshot = json.loads(OUTPUT.read_text(encoding="utf-8"))
        schema_path = ROOT / "data/noema-005/run71-resident-array-scaling-derived.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)


if __name__ == "__main__":
    unittest.main()
