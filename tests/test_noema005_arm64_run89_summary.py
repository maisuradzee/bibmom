from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.json"
SCHEMA = ROOT / "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.schema.json"


class Noema005Arm64Run89SummaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_frozen_aggregate(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.summary))
        self.assertEqual(errors, [])
        self.assertEqual(self.summary["aggregate"]["threaded_configurations"], 256)
        self.assertEqual(self.summary["aggregate"]["measured_runs"], 768)

    def test_accuracy_totals_preserve_method_differences(self):
        accuracy = self.summary["aggregate"]["accuracy"]
        self.assertEqual(accuracy["naive_scalar"], {"correct": 0, "total": 192})
        self.assertEqual(accuracy["neumaier_scalar"], {"correct": 168, "total": 192})
        self.assertEqual(accuracy["neumaier_state"], {"correct": 192, "total": 192})
        self.assertEqual(accuracy["fsum_partials"], {"correct": 168, "total": 192})

    def test_parallel_cpu_activity_is_not_mistaken_for_speedup(self):
        aggregate = self.summary["aggregate"]
        state = aggregate["neumaier_state_cpu_wall_samples_above_1_05"]
        self.assertEqual(state["gil_enabled"], {"count": 0, "total": 96})
        self.assertEqual(state["free_threaded"], {"count": 70, "total": 96})
        self.assertTrue(aggregate["all_runner_runtime_cell_medians_below_1"])
        self.assertTrue(all(value < 1.0 for value in aggregate["median_speedup_by_method"].values()))

    def test_all_four_cells_have_verified_native_threads_and_artifact_provenance(self):
        self.assertEqual(len(self.summary["runners"]), 4)
        self.assertEqual(
            {(r["runner"], r["runtime_mode"]) for r in self.summary["runners"]},
            {
                ("ubuntu-24.04-arm", "gil-enabled"),
                ("ubuntu-24.04-arm", "free-threaded"),
                ("macos-15-arm64", "gil-enabled"),
                ("macos-15-arm64", "free-threaded"),
            },
        )
        for runner in self.summary["runners"]:
            self.assertTrue(runner["environment"]["native_thread_identity_validated"])
            self.assertEqual(runner["environment"]["machine"], "arm64")
            self.assertTrue(runner["artifact"]["zip_digest"].startswith("sha256:"))
            self.assertEqual(len(runner["artifact"]["raw_report_sha256"]), 64)
            self.assertGreater(runner["artifact"]["raw_report_bytes"], 0)
            self.assertTrue(all(value < 1.0 for value in runner["median_speedup_by_method"].values()))

    def test_input_hashes_are_identical_and_memory_metric_is_not_rss(self):
        self.assertEqual(set(self.summary["input_sha256"]), {"triplet_order", "grouped_cancellation"})
        self.assertIn("not RSS", self.summary["protocol"]["memory_metric"])
        self.assertIn("not a general wall-time speedup", self.summary["aggregate"]["interpretation"])

    def test_publication_boundary_and_preliminary_status(self):
        self.assertFalse(self.summary["privacy"]["raw_native_thread_ids_committed"])
        self.assertFalse(self.summary["privacy"]["personal_data_included"])
        self.assertTrue(self.summary["privacy"]["sanitized_reports_only"])
        self.assertIn("not a user-controlled bare-metal host", " ".join(self.summary["limitations"]))


if __name__ == "__main__":
    unittest.main()
