from __future__ import annotations
import unittest
from scripts.reproduce_noema005_run121_counterbalanced_sweep import load_frozen_report, reproduce

class Noema005Run121FrozenCounterbalancedSweepTests(unittest.TestCase):
    def test_archive_hashes_and_embedded_reports_reproduce(self):
        summary = reproduce()
        self.assertEqual(summary["tested_head_sha"], "d7c879fa249c8b24a0eb2dabb25309163baa5972")
        self.assertEqual(summary["working_sets"], 4)
        self.assertEqual(summary["total_measured_runs"], 300)
        self.assertTrue(summary["host_context_consistent"])
        self.assertEqual(summary["evidence_status"], "REPRODUCED_RESULT")

    def test_accuracy_negative_and_positive_controls(self):
        report, _ = load_frozen_report()
        for working_set in report["working_sets"]:
            cases = {(case["method"], case["requested_workers"]): case for case in working_set["report"]["cases"]}
            self.assertEqual(cases[("serial_naive", 1)]["correct_runs"], 0)
            self.assertEqual(cases[("serial_long_double", 1)]["correct_runs"], 5)
            self.assertEqual(cases[("serial_neumaier", 1)]["correct_runs"], 5)
            self.assertEqual(cases[("openmp_naive_partials", 4)]["correct_runs"], 0)
            self.assertEqual(cases[("openmp_long_double", 4)]["correct_runs"], 5)
            self.assertEqual(cases[("openmp_neumaier_state", 4)]["correct_runs"], 5)
            for method, expected_correct in (("openmp_naive_partials", 0), ("openmp_long_double", 20), ("openmp_neumaier_state", 20)):
                total_correct = sum(cases[(method, workers)]["correct_runs"] for workers in (1, 2, 4, 8))
                total_runs = sum(cases[(method, workers)]["runs"] for workers in (1, 2, 4, 8))
                self.assertEqual(total_correct, expected_correct)
                self.assertEqual(total_runs, 20)

    def test_worker_clock_and_visible_capacity_are_reported_without_raw_ids(self):
        report, _ = load_frozen_report()
        forbidden = {"shared_cpu_list", "cpu_views", "cache_id", "cgroup_cpuset_cpus", "cgroup_cpu_max", "mountinfo", "cgroup_path", "process_id", "thread_id", "pid", "tid"}
        def walk(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    self.assertNotIn(key, forbidden)
                    walk(child)
            elif isinstance(value, list):
                for child in value: walk(child)
        walk(report)
        for working_set in report["working_sets"]:
            provenance = working_set["report"]["provenance"]
            capacity = provenance["cpu_capacity"]
            self.assertEqual(capacity["visible_cgroup_cpu_capacity_upper_bound"], 4)
            self.assertTrue(capacity["outer_ancestors_may_be_hidden"])
            for case in working_set["report"]["cases"]:
                self.assertTrue(case["worker_cpu_clock_available"])

    def test_frozen_speedup_values_match_exact_report_medians(self):
        report, _ = load_frozen_report()
        expected = {
            "24MiB": (2.787110, 1.824928, 1.135900, 1.372570),
            "96MiB": (2.971389, 2.292789, 2.524303, 2.177904),
            "384MiB": (2.972458, 2.222832, 2.931132, 2.277738),
            "768MiB": (3.038733, 2.301107, 2.859097, 2.296413),
        }
        for working_set in report["working_sets"]:
            cases = {(case["method"], case["requested_workers"]): case for case in working_set["report"]["cases"]}
            actual = (
                cases[("openmp_long_double", 4)]["speedup_vs_matching_serial"],
                cases[("openmp_neumaier_state", 4)]["speedup_vs_matching_serial"],
                cases[("openmp_long_double", 8)]["speedup_vs_matching_serial"],
                cases[("openmp_neumaier_state", 8)]["speedup_vs_matching_serial"],
            )
            for value, target in zip(actual, expected[working_set["label"]]):
                self.assertAlmostEqual(value, target, places=5)

if __name__ == "__main__":
    unittest.main()
