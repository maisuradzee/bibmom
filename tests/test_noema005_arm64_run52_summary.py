from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run52.json"
SCHEMA = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run52.schema.json"
FIRST = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.json"


class Noema005Arm64Run52SummaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.first = json.loads(FIRST.read_text(encoding="utf-8"))

    def test_closed_schema_and_frozen_aggregate(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.summary))
        self.assertEqual(errors, [])
        self.assertEqual(self.summary["aggregate"]["threaded_configurations"], 256)
        self.assertEqual(self.summary["aggregate"]["measured_runs"], 768)

    def test_accuracy_reproduces_first_arm64_batch(self):
        self.assertEqual(self.summary["aggregate"]["accuracy"], self.first["aggregate"]["accuracy"])
        accuracy = self.summary["aggregate"]["accuracy"]
        self.assertEqual(accuracy["neumaier_state"], {"correct": 192, "total": 192})
        self.assertEqual(accuracy["neumaier_scalar"], {"correct": 168, "total": 192})
        self.assertEqual(accuracy["fsum_partials"], {"correct": 168, "total": 192})
        self.assertEqual(accuracy["naive_scalar"], {"correct": 0, "total": 192})

    def test_hosted_timing_variability_prevents_speedup_claim(self):
        aggregate = self.summary["aggregate"]
        self.assertFalse(aggregate["all_runner_runtime_cell_medians_below_1"])
        self.assertTrue(all(value < 1.0 for value in aggregate["median_speedup_by_method"].values()))
        current = {(r["runner"], r["runtime_mode"]): r for r in self.summary["runners"]}
        previous = {(r["runner"], r["runtime_mode"]): r for r in self.first["runners"]}
        for key in (("macos-15-arm64", "gil-enabled"), ("macos-15-arm64", "free-threaded")):
            self.assertGreater(current[key]["median_speedup_by_method"]["neumaier_state"], 1.0)
            self.assertLess(previous[key]["median_speedup_by_method"]["neumaier_state"], 1.0)

    def test_cpu_parallelism_is_distinct_from_wall_time(self):
        state = self.summary["aggregate"]["neumaier_state_cpu_wall_samples_above_1_05"]
        self.assertEqual(state["gil_enabled"], {"count": 0, "total": 96})
        self.assertEqual(state["free_threaded"], {"count": 70, "total": 96})
        self.assertIn("prevents a robust wall-time speedup claim", self.summary["aggregate"]["interpretation"])

    def test_four_artifacts_have_digest_provenance_and_no_raw_thread_ids(self):
        self.assertEqual(len(self.summary["runners"]), 4)
        for runner in self.summary["runners"]:
            artifact = runner["artifact"]
            self.assertTrue(artifact["zip_digest"].startswith("sha256:"))
            self.assertEqual(len(artifact["raw_report_sha256"]), 64)
            self.assertGreater(artifact["raw_report_bytes"], 0)
            self.assertTrue(runner["environment"]["native_thread_identity_validated"])
        self.assertFalse(self.summary["privacy"]["raw_native_thread_ids_committed"])
        self.assertFalse(self.summary["privacy"]["private_data_included"])


if __name__ == "__main__":
    unittest.main()
