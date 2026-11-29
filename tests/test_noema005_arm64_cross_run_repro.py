from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from reproduce_noema005_arm64_cross_run import (  # noqa: E402
    INPUTS,
    _load,
    build_summary,
    git_blob_sha,
    validate_source_summary,
)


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

    def test_source_summary_git_blob_hashes_match_exact_files(self):
        for source in self.frozen["source_runs"]:
            self.assertEqual(source["summary_git_blob_sha"], git_blob_sha(source["summary_path"]))

    def test_each_source_has_four_unique_expected_runner_runtime_cells(self):
        expected = {
            ("ubuntu-24.04-arm", "gil-enabled"),
            ("ubuntu-24.04-arm", "free-threaded"),
            ("macos-15-arm64", "gil-enabled"),
            ("macos-15-arm64", "free-threaded"),
        }
        for label, path in INPUTS:
            item = _load(path)
            cells = {(runner["runner"], runner["runtime_mode"]) for runner in item["runners"]}
            self.assertEqual(cells, expected)
            self.assertEqual(validate_source_summary(label, item), item["aggregate"]["all_runner_runtime_cell_medians_below_1"])

    def test_rejects_duplicate_or_missing_runner_runtime_cell(self):
        label, path = INPUTS[0]
        item = _load(path)
        item["runners"][1]["runtime_mode"] = "gil-enabled"
        with self.assertRaisesRegex(ValueError, "cell set"):
            validate_source_summary(label, item)

    def test_rejects_aggregate_accuracy_drift(self):
        label, path = INPUTS[0]
        item = _load(path)
        item["aggregate"]["accuracy"]["neumaier_state"]["correct"] -= 1
        with self.assertRaisesRegex(ValueError, "accuracy does not reconcile"):
            validate_source_summary(label, item)

    def test_rejects_cpu_wall_count_drift(self):
        label, path = INPUTS[0]
        item = _load(path)
        item["aggregate"]["neumaier_state_cpu_wall_samples_above_1_05"]["free_threaded"]["count"] += 1
        with self.assertRaisesRegex(ValueError, "CPU/wall count does not reconcile"):
            validate_source_summary(label, item)

    def test_rejects_runner_cell_median_flag_drift(self):
        label, path = INPUTS[0]
        item = _load(path)
        item["aggregate"]["all_runner_runtime_cell_medians_below_1"] = True
        with self.assertRaisesRegex(ValueError, "median summary flag"):
            validate_source_summary(label, item)

    def test_neumaier_state_exactness_repeats_across_three_batches(self):
        self.assertEqual(self.frozen["accuracy_totals"]["neumaier_state"], {"correct": 576, "total": 576})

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
