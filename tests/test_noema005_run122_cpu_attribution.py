from __future__ import annotations

import copy
import json
import unittest

from jsonschema import Draft202012Validator, FormatChecker
from scripts.analyze_noema005_run122_cpu_attribution import ANALYSIS_SCHEMA, analyze
from scripts.reproduce_noema005_run122_counterbalanced_sweep import load_frozen_report


class Noema005Run122CpuAttributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.manifest = load_frozen_report()

    def test_recomputes_every_speedup_and_sample_level_clock_ratio(self):
        result = analyze(self.report, self.manifest)
        schema = json.loads(ANALYSIS_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(result)
        self.assertEqual(result["validated_working_sets"], 4)
        self.assertEqual(result["validated_cases"], 60)
        self.assertEqual(result["validated_measurement_samples"], 300)
        self.assertEqual(result["recomputed_speedup_values"], 48)
        self.assertEqual(result["worker_clock_sample_checks"], 300)
        timing = result["source_timing_window_audit"]
        self.assertEqual(timing["source_sha256"], "3b9554ba3c2a43544ee7a758291f350500b4a921e6885f8fd6c147eae1f681a3")
        self.assertEqual(timing["process_cpu_window_relation"], "extends_outside_wall_window")
        self.assertLess(timing["process_cpu_start_line"], timing["wall_start_line"])
        self.assertLess(timing["wall_end_line"], timing["process_cpu_end_line"])
        self.assertEqual(result["process_cpu_capacity_diagnostic"]["samples_over_threshold"], 7)
        self.assertTrue(result["process_cpu_capacity_diagnostic"]["all_over_threshold_in_24MiB"])
        self.assertAlmostEqual(result["process_cpu_capacity_diagnostic"]["maximum_ratio"], 7.545751, places=6)
        self.assertEqual(result["eight_worker_comparison"]["comparisons"], 8)
        self.assertEqual(result["eight_worker_comparison"]["eight_worker_faster_count"], 0)
        self.assertTrue(result["eight_worker_comparison"]["all_eight_worker_medians_below_four_worker_medians"])

    def test_rejects_speedup_that_does_not_recompute_from_matching_serial_samples(self):
        report = copy.deepcopy(self.report)
        report["working_sets"][0]["report"]["cases"][9]["speedup_vs_matching_serial"] += 0.1
        with self.assertRaisesRegex(ValueError, "speedup does not match matching serial median"):
            analyze(report, self.manifest)

    def test_rejects_worker_cpu_sum_above_visible_capacity_bound(self):
        report = copy.deepcopy(self.report)
        case = report["working_sets"][0]["report"]["cases"][9]
        case["worker_cpu_sum_samples_ns"][0] = case["wall_samples_ns"][0] * 4.5
        case["worker_cpu_max_samples_ns"][0] = case["worker_cpu_sum_samples_ns"][0]
        with self.assertRaisesRegex(ValueError, "worker CPU sum exceeds visible capacity bound"):
            analyze(report, self.manifest)

    def test_rejects_source_hash_mismatch(self):
        report = copy.deepcopy(self.report)
        report["working_sets"][0]["report"]["provenance"]["source_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "source path or SHA-256 changed across working sets|C source SHA-256"):
            analyze(report, self.manifest)

    def test_process_clock_outliers_are_flagged_not_mislabelled_as_worker_loop_time(self):
        result = analyze(self.report, self.manifest)
        diagnostic = result["process_cpu_capacity_diagnostic"]
        self.assertEqual(diagnostic["samples_over_threshold"], 7)
        self.assertGreater(diagnostic["maximum_ratio"], 4.05)
        self.assertLessEqual(result["worker_cpu_sum_to_wall_by_requested_team"]["4"]["max_worker_cpu_sum_to_wall"], 4.05)


if __name__ == "__main__":
    unittest.main()
