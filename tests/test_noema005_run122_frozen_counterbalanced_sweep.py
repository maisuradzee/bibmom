from __future__ import annotations

import unittest

from scripts.reproduce_noema005_run122_counterbalanced_sweep import load_frozen_report, reproduce


class Noema005Run122FrozenCounterbalancedSweepTests(unittest.TestCase):
    def test_archive_hashes_and_embedded_reports_reproduce(self):
        summary = reproduce()
        self.assertEqual(summary["tested_head_sha"], "4208df8f593e243dc6935a2e0d01c9e3a82c53a4")
        self.assertEqual(summary["working_sets"], 4)
        self.assertEqual(summary["total_measured_runs"], 300)
        self.assertTrue(summary["host_context_consistent"])
        self.assertEqual(summary["counterbalanced_schedule_sha256"], "37cb28352c091c63c128ecc0ce41a77ada740dec0a178dfc6e1abd5d0469e5ac")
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
            for method, expected_correct in (
                ("openmp_naive_partials", 0),
                ("openmp_long_double", 20),
                ("openmp_neumaier_state", 20),
            ):
                total_correct = sum(cases[(method, workers)]["correct_runs"] for workers in (1, 2, 4, 8))
                total_runs = sum(cases[(method, workers)]["runs"] for workers in (1, 2, 4, 8))
                self.assertEqual(total_correct, expected_correct)
                self.assertEqual(total_runs, 20)

    def test_worker_clock_capacity_and_public_privacy_boundary(self):
        report, _ = load_frozen_report()
        forbidden = {
            "shared_cpu_list", "cpu_views", "cache_id", "cgroup_cpuset_cpus",
            "cgroup_cpu_max", "mountinfo", "cgroup_path", "process_id",
            "thread_id", "pid", "tid",
        }

        def walk(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    self.assertNotIn(key, forbidden)
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(report)
        for working_set in report["working_sets"]:
            provenance = working_set["report"]["provenance"]
            capacity = provenance["cpu_capacity"]
            self.assertEqual(capacity["visible_cgroup_cpu_capacity_upper_bound"], 4)
            self.assertTrue(capacity["outer_ancestors_may_be_hidden"])
            for case in working_set["report"]["cases"]:
                self.assertEqual(case["worker_cpu_clock"], "CLOCK_THREAD_CPUTIME_ID")
                self.assertTrue(case["worker_cpu_clock_available"])
                self.assertIn("excludes team creation", case["worker_cpu_scope"])
                self.assertIsNotNone(case["worker_cpu_sum_samples_ns"])
                self.assertIsNotNone(case["process_cpu_samples_ns"])

    def test_frozen_speedup_values_match_exact_report_medians(self):
        report, manifest = load_frozen_report()
        expected = {
            "24MiB": (4.258228858866, 2.249841635076, 2.352585213870, 1.845395200073),
            "96MiB": (4.290014954357, 2.323591979814, 3.572728800637, 2.003623918005),
            "384MiB": (4.276319718997, 2.391341793939, 4.002850768062, 2.340320562176),
            "768MiB": (4.287925804692, 2.401432784232, 4.192146250224, 2.333414118856),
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
                self.assertAlmostEqual(value, target, places=8)
        self.assertEqual(manifest["runner_context"]["reported_l3_cache_bytes"], 33554432)


if __name__ == "__main__":
    unittest.main()
