from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "data/noema-005/run135-native-accumulator-summary-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/run135-native-accumulator-summary-2026-11-30.schema.json"
sys.path.insert(0, str(ROOT / "scripts"))

from reproduce_noema005_run135_native import reproduce  # noqa: E402


class NOEMA005Run135NativeAccumulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_closed_manifest_schema_and_frozen_result(self):
        self.validator.validate(self.summary)
        self.assertEqual(reproduce()["workflow_run_id"], 46495574403)

    def test_exact_and_neumaier_openmp_methods_match_reference(self):
        for arch in ("linux_x86_64", "linux_arm64"):
            for method in ("openmp_exact_superaccumulator", "openmp_neumaier_state"):
                self.assertEqual(self.summary["four_thread_performance"][arch][method]["correct"], 10)
                self.assertEqual(self.summary["four_thread_performance"][arch][method]["total"], 10)

    def test_fast_but_inexact_methods_are_not_marked_correct(self):
        for arch in ("linux_x86_64", "linux_arm64"):
            for method in ("openmp_pairwise_tree", "openmp_naive_partials"):
                self.assertEqual(self.summary["four_thread_performance"][arch][method]["correct"], 0)

    def test_long_double_accuracy_tracks_reported_precision_without_generalizing(self):
        self.assertEqual(self.summary["four_thread_performance"]["linux_x86_64"]["openmp_long_double"]["correct"], 5)
        self.assertEqual(self.summary["four_thread_performance"]["linux_arm64"]["openmp_long_double"]["correct"], 10)
        self.assertEqual(self.summary["runners"]["linux_x86_64"]["long_double_mant_dig"], 64)
        self.assertEqual(self.summary["runners"]["linux_arm64"]["long_double_mant_dig"], 113)

    def test_exact_speedup_baseline_is_serial_exact_not_neumaier(self):
        self.assertEqual(
            self.summary["four_thread_performance"]["linux_x86_64"]["openmp_exact_superaccumulator"]["median_speedup_vs_matching_serial"],
            2.291,
        )
        self.assertEqual(
            self.summary["four_thread_performance"]["linux_arm64"]["openmp_exact_superaccumulator"]["median_speedup_vs_matching_serial"],
            3.057,
        )
        self.assertGreater(
            self.summary["four_thread_performance"]["linux_x86_64"]["openmp_exact_superaccumulator"]["median_wall_ms"],
            self.summary["four_thread_performance"]["linux_x86_64"]["serial_neumaier"]["median_wall_ms"],
        )
        self.assertGreater(
            self.summary["four_thread_performance"]["linux_arm64"]["openmp_exact_superaccumulator"]["median_wall_ms"],
            self.summary["four_thread_performance"]["linux_arm64"]["serial_neumaier"]["median_wall_ms"],
        )

    def test_eight_workers_are_marked_oversubscribed_and_hosted_only(self):
        self.assertEqual(self.summary["configuration"]["workers"], [1, 2, 4, 8])
        self.assertEqual(self.summary["configuration"]["reported_cpu_count_per_architecture"], 4)
        self.assertTrue(any("hosted CI" in item for item in self.summary["limitations"]))
        self.assertTrue(any("oversubscribed" in item for item in self.summary["limitations"]))

    def test_result_remains_preliminary(self):
        self.assertEqual(self.summary["research_status"], "preliminary")
        self.assertTrue(any("independent" in item for item in self.summary["limitations"]))


if __name__ == "__main__":
    unittest.main()
