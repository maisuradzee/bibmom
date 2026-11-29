from __future__ import annotations
import json,sys,unittest
from pathlib import Path
import jsonschema
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"noema-005"
sys.path.insert(0,str(ROOT/"scripts"))
import reproduce_noema005_run97 as repro
class Run97KahanStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=repro.load_raw(ROOT)
        cls.summary=json.loads((DATA/"run97-kahan-state-summary-2026-11-29.json").read_text())
        cls.manifest=json.loads((DATA/"run97-kahan-state-manifest-2026-11-29.json").read_text())
    def test_frozen_result_reproduces(self):
        result=repro.reproduce(ROOT)
        self.assertEqual(result,self.summary)
        self.assertEqual((result["configurations"],result["measurements"]),(42,420))
    def test_fraction_oracle_accepts_only_complete_four_value_fixtures(self):
        self.assertEqual(repro.exact_reference(4), 2)
        self.assertEqual(repro.exact_reference(8), 4)
        for invalid in (0, -4, 1, 2, 5, True, 4.0):
            with self.subTest(n=invalid):
                with self.assertRaises(ValueError):
                    repro.exact_reference(invalid)

    def test_summary_rejects_a_malformed_fixture_length(self):
        malformed = dict(self.raw)
        malformed["n"] = 5
        with self.assertRaisesRegex(ValueError, "positive integer divisible by four"):
            repro.summarize(malformed)

    def test_neumaier_state_matches_fraction_reference(self):
        row=self.summary["aggregate_by_method"]["neumaier_state"]
        self.assertEqual((row["exact_matches"],row["total"]),(60,60))
    def test_kahan_state_merge_method_is_not_interchangeable(self):
        a=self.summary["key_comparisons"]["kahan_state_kahan_merge_interleaved"]
        b=self.summary["key_comparisons"]["kahan_state_neumaier_merge_grouped"]
        self.assertEqual((a["exact_matches"],a["total"]),(0,30))
        self.assertEqual((b["exact_matches"],b["total"]),(30,30))
    def test_naive_and_pairwise_fail_on_both_cancellation_layouts(self):
        for method in ("naive","pairwise"):
            row=self.summary["aggregate_by_method"][method]
            self.assertEqual((row["exact_matches"],row["total"]),(0,60))
    def test_kahan_and_long_double_are_not_promoted_to_exact_accumulators(self):
        self.assertEqual(self.summary["aggregate_by_method"]["kahan_scalar"]["exact_matches"],10)
        self.assertEqual(self.summary["aggregate_by_method"]["long_double"]["exact_matches"],40)
        self.assertTrue(any("specific Kahan" in x for x in self.summary["limitations"]))
    def test_thread_counts_and_sample_lengths(self):
        self.assertEqual(len(self.raw["layouts"]),2)
        for layout in self.raw["layouts"]:
            self.assertEqual(len(layout["cases"]),21)
            for case in layout["cases"]:
                self.assertEqual(case["actual_threads"],case["requested_threads"])
                for key in ("wall_ns","process_cpu_ns","results"):self.assertEqual(len(case[key]),10)
    def test_schemas(self):
        for obj,path in [(self.raw,"run97-kahan-state-raw.schema.json"),(self.summary,"run97-kahan-state-summary.schema.json"),(self.manifest,"run97-kahan-state-manifest.schema.json")]:
            jsonschema.validate(obj,json.loads((DATA/path).read_text()))
    def test_public_environment_omits_host_identity(self):
        env=self.raw["environment"]
        self.assertIs(env["host_identifier_persisted"],False)
        self.assertIs(env["bare_metal_verified"],False)
        self.assertNotIn("hostname",env)
        self.assertNotIn("machine_id",env)
if __name__=="__main__":unittest.main()
