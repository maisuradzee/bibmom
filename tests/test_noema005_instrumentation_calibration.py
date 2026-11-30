import unittest
from scripts.reproduce_noema005_instrumentation_calibration import load_report,reproduce_summary,verify
class TestNoema005InstrumentationCalibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.report=load_report()
    def test_frozen_artifact_and_schema(self):
        self.assertEqual(self.report["evidence_label"],"REPRODUCED RESULT")
        self.assertEqual(len(self.report["pairs"]),48)
    def test_all_pairs_correct_and_team_sizes_match(self):
        for row in self.report["pairs"]:
            self.assertTrue(row["unmodified"]["correct"])
            self.assertTrue(row["instrumented"]["correct"])
            self.assertEqual(len(row["instrumented"]["worker_intervals_ns"]),row["threads"])
            self.assertEqual(len(row["instrumented"]["clock_ok"]),row["threads"])
            self.assertTrue(all(row["instrumented"]["clock_ok"]))
    def test_summary_recomputed_from_raw_pairs(self):
        self.assertEqual(self.report["summary"],reproduce_summary(self.report))
        self.assertEqual(verify()["status"],"reproduced")
    def test_wait_policy_is_only_a_requested_hint(self):
        self.assertTrue(any("recorded as requested" in x for x in self.report["limitations"]))
        self.assertTrue(any("no physical bare-metal" in x for x in self.report["limitations"]))
    def test_worker_clock_scope_not_arithmetic_only(self):
        self.assertIn("work-sharing/runtime setup",self.report["pairs"][0]["instrumented"]["worker_interval_scope"])
if __name__=="__main__": unittest.main()
