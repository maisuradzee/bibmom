from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.reproduce_noema005_run106_native import reproduce

SUMMARY = ROOT / "data/noema-005/run106-native-summary-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/run106-native-summary-2026-11-30.schema.json"


class Noema005Run106NativeReplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.reproduced = reproduce()

    def test_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(
            Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.summary)
        )
        self.assertEqual(errors, [])

    def test_raw_reports_reproduce_frozen_summary(self):
        self.assertTrue(self.reproduced["reproduced"])
        self.assertEqual(self.reproduced["primary_run"]["run_id"], 46327602977)
        self.assertEqual(self.reproduced["repeat_run"]["run_id"], 46328581751)
        self.assertEqual(self.reproduced["source_git_blob_sha1"], self.summary["source_code"]["git_blob_sha1"])
        self.assertTrue(self.reproduced["reproduced"])

    def test_exact_and_neumaier_are_correct_on_all_frozen_runs(self):
        accuracy = self.reproduced["primary_run"]["accuracy_by_method"]
        for method in ("serial_exact_superaccumulator", "openmp_exact_superaccumulator",
                       "serial_neumaier", "openmp_neumaier_state"):
            self.assertEqual(accuracy[method]["aggregate"]["correct"], accuracy[method]["aggregate"]["total"])
        self.assertEqual(accuracy["serial_exact_superaccumulator"]["aggregate"], {"correct": 20, "total": 20})
        self.assertEqual(accuracy["openmp_exact_superaccumulator"]["aggregate"], {"correct": 80, "total": 80})
        self.assertEqual(self.reproduced["repeat_run"]["accuracy_by_method"], accuracy)
        self.assertEqual(self.reproduced["timing_repeatability"]["linux_x86_64"]["max_worker_speedup_ratio_across_runs"], 2.653)
        self.assertEqual(self.reproduced["timing_repeatability"]["linux_arm64"]["max_worker_speedup_ratio_across_runs"], 1.147)

    def test_long_double_result_is_architecture_specific(self):
        accuracy = self.reproduced["primary_run"]["accuracy_by_method"]
        self.assertEqual(accuracy["serial_long_double"]["linux_x86_64"], {"correct": 5, "total": 10})
        self.assertEqual(accuracy["serial_long_double"]["linux_arm64"], {"correct": 10, "total": 10})
        self.assertEqual(accuracy["openmp_long_double"]["linux_x86_64"], {"correct": 20, "total": 40})
        self.assertEqual(accuracy["openmp_long_double"]["linux_arm64"], {"correct": 40, "total": 40})
        runners = self.reproduced["primary_run"]["runners"]
        self.assertEqual(runners["linux_x86_64"]["long_double_mant_dig"], 64)
        self.assertEqual(runners["linux_arm64"]["long_double_mant_dig"], 113)
        self.assertEqual(self.reproduced["repeat_run"]["runners"]["linux_x86_64"]["long_double_mant_dig"], 64)
        self.assertEqual(self.reproduced["repeat_run"]["runners"]["linux_arm64"]["long_double_mant_dig"], 113)

    def test_naive_and_pairwise_do_not_match_this_cancellation_fixture(self):
        accuracy = self.reproduced["primary_run"]["accuracy_by_method"]
        for method in ("serial_naive", "serial_pairwise", "openmp_naive_partials", "openmp_pairwise_tree"):
            self.assertEqual(accuracy[method]["aggregate"]["correct"], 0)

    def test_eight_threads_exceed_reported_cpu_count_and_rss_is_process_wide(self):
        self.assertEqual(self.summary["configuration"]["reported_cpu_count_per_architecture"], 4)
        self.assertEqual(self.summary["configuration"]["workers"], [1, 2, 4, 8])
        self.assertTrue(any("whole-process" in item for item in self.summary["limitations"]))
        self.assertTrue(any("Five timing repetitions" in item for item in self.summary["limitations"]))

    def test_public_report_sanitization_is_enforced(self):
        self.assertTrue(self.summary["sanitization"]["applied"])
        self.assertIn("compile_command", self.summary["sanitization"]["fields_removed"])
        self.assertIn("all raw timing and correctness samples", self.summary["sanitization"]["fields_retained"])

    def test_no_bare_metal_or_independent_replication_is_claimed(self):
        self.assertTrue(any("no bare-metal" in item.lower() for item in self.summary["limitations"]))
        self.assertEqual(self.summary["status"], "preliminary")


if __name__ == "__main__":
    unittest.main()
