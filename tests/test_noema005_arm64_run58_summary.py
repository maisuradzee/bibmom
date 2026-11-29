from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run58.json"
SCHEMA = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run58.schema.json"
RUN51 = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.json"
RUN52 = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run52.json"


class Noema005Arm64Run58SummaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.run51 = json.loads(RUN51.read_text(encoding="utf-8"))
        cls.run52 = json.loads(RUN52.read_text(encoding="utf-8"))

    def test_closed_schema_and_frozen_aggregate(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.summary))
        self.assertEqual(errors, [])
        self.assertEqual(self.summary["aggregate"]["threaded_configurations"], 256)
        self.assertEqual(self.summary["aggregate"]["measured_runs"], 768)

    def test_accuracy_reproduces_all_three_batches(self):
        expected = self.run51["aggregate"]["accuracy"]
        self.assertEqual(self.run52["aggregate"]["accuracy"], expected)
        self.assertEqual(self.summary["aggregate"]["accuracy"], expected)
        self.assertEqual(expected["neumaier_state"], {"correct": 192, "total": 192})
        self.assertEqual(expected["neumaier_scalar"], {"correct": 168, "total": 192})
        self.assertEqual(expected["fsum_partials"], {"correct": 168, "total": 192})
        self.assertEqual(expected["naive_scalar"], {"correct": 0, "total": 192})

    def test_cpu_parallelism_repeats_without_wall_time_speedup(self):
        state = self.summary["aggregate"]["neumaier_state_cpu_wall_samples_above_1_05"]
        self.assertEqual(state["gil_enabled"], {"count": 0, "total": 96})
        self.assertEqual(state["free_threaded"], {"count": 71, "total": 96})
        self.assertTrue(self.summary["aggregate"]["all_runner_runtime_cell_medians_below_1"])
        self.assertTrue(all(value < 1.0 for value in self.summary["aggregate"]["median_speedup_by_method"].values()))

    def test_run52_timing_outliers_did_not_repeat_in_run58(self):
        current = {(r["runner"], r["runtime_mode"]): r for r in self.summary["runners"]}
        previous = {(r["runner"], r["runtime_mode"]): r for r in self.run52["runners"]}
        for key in (("macos-15-arm64", "gil-enabled"), ("macos-15-arm64", "free-threaded")):
            self.assertGreater(previous[key]["median_speedup_by_method"]["neumaier_state"], 1.0)
            self.assertLess(current[key]["median_speedup_by_method"]["neumaier_state"], 1.0)

    def test_artifact_digests_and_privacy(self):
        self.assertEqual(len(self.summary["runners"]), 4)
        for runner in self.summary["runners"]:
            self.assertTrue(runner["artifact"]["zip_digest"].startswith("sha256:"))
            self.assertEqual(len(runner["artifact"]["raw_report_sha256"]), 64)
            self.assertTrue(runner["environment"]["native_thread_identity_validated"])
        self.assertFalse(self.summary["privacy"]["raw_native_thread_ids_committed"])
        self.assertFalse(self.summary["privacy"]["private_data_included"])


if __name__ == "__main__":
    unittest.main()
