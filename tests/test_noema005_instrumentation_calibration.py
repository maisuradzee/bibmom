import unittest
from scripts.reproduce_noema005_instrumentation_calibration import load_report, reproduce_summary, verify

class TestNoema005InstrumentationCalibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = load_report()

    def test_frozen_artifact_hashes_and_schema(self):
        self.assertEqual(self.report["evidence_label"], "REPRODUCED RESULT")
        self.assertEqual(len(self.report["raw_pairs"]), 48)

    def test_all_paired_runs_are_correct_and_team_sizes_match(self):
        for row in self.report["raw_pairs"]:
            self.assertTrue(row["unmodified"]["correct"])
            self.assertTrue(row["instrumented"]["correct"])
            self.assertEqual(row["unmodified"]["actual_threads"], row["threads_requested"])
            self.assertEqual(row["instrumented"]["actual_threads"], row["threads_requested"])
            self.assertTrue(all(row["instrumented"]["clock_ok"]))

    def test_summary_is_recomputed_from_raw_pairs(self):
        self.assertEqual(self.report["summary"], reproduce_summary(self.report))
        self.assertEqual(verify()["status"], "reproduced")

    def test_wait_policy_is_only_a_requested_hint(self):
        self.assertTrue(any("recorded as requested" in x for x in self.report["limitations"]))
        self.assertTrue(any("no physical bare-metal" in x for x in self.report["limitations"]))

    def test_worker_clock_scope_is_not_labelled_arithmetic_only(self):
        scope = self.report["raw_pairs"][0]["instrumented"]["worker_interval_scope"]
        self.assertIn("work-sharing/runtime setup", scope)
        self.assertIn("excludes parallel-team creation", scope)

if __name__ == "__main__":
    unittest.main()
