from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from reproduce_noema005_arm64_cross_run import build_summary  # noqa: E402


class Noema005Arm64CrossRunReproTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frozen = json.loads((ROOT / "data/noema-005/arm64-cross-run-reproducibility-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((ROOT / "data/noema-005/arm64-cross-run-reproducibility.schema.json").read_text(encoding="utf-8"))

    def test_frozen_cross_run_summary_reproduces_exactly(self):
        self.assertEqual(build_summary(), self.frozen)

    def test_summary_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema).validate(self.frozen)

    def test_neumaier_state_exactness_repeats_across_three_batches(self):
        result = self.frozen["accuracy_totals"]["neumaier_state"]
        self.assertEqual(result, {"correct": 576, "total": 576})

    def test_other_methods_keep_their_observed_exactness_totals(self):
        self.assertEqual(self.frozen["accuracy_totals"]["naive_scalar"], {"correct": 0, "total": 576})
        self.assertEqual(self.frozen["accuracy_totals"]["neumaier_scalar"], {"correct": 504, "total": 576})
        self.assertEqual(self.frozen["accuracy_totals"]["fsum_partials"], {"correct": 504, "total": 576})

    def test_no_robust_wall_time_speedup_is_claimed(self):
        consistency = self.frozen["runner_cell_median_consistency"]
        self.assertFalse(consistency["all_batches_cell_medians_below_1"])
        self.assertTrue(consistency["all_overall_method_medians_below_1"])
        self.assertTrue(all(x["all_run_level_medians_below_1"] for x in self.frozen["median_speedup_by_method"].values()))

    def test_cpu_wall_ratio_is_not_misreported_as_wall_time_speedup(self):
        ratio = self.frozen["neumaier_state_cpu_wall_ratio_above_1_05"]
        self.assertEqual(ratio["gil_enabled"], {"count": 0, "total": 288})
        self.assertEqual(ratio["free_threaded"], {"count": 211, "total": 288})
        self.assertIn("does not establish useful wall-time speedup", self.frozen["interpretation"])


if __name__ == "__main__":
    unittest.main()
