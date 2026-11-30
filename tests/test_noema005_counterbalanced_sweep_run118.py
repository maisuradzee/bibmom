from __future__ import annotations
import copy, json, unittest
from scripts.reproduce_noema005_counterbalanced_sweep_run118 import MANIFEST, PAYLOAD, decode_payload, reproduce, validate_frozen_report

class Noema005Run118FrozenSweepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.encoded=PAYLOAD.read_text(encoding="ascii")
        cls.raw=decode_payload(cls.encoded,cls.manifest)
    def test_frozen_run_reproduces_all_four_sizes_and_300_runs(self):
        result=reproduce()
        self.assertEqual(result["experiment_id"],"NOEMA-2026-005-MEMORY-004")
        self.assertEqual(result["working_sets"],4)
        self.assertEqual(result["total_measured_runs"],300)
        self.assertEqual(result["host"]["cpu_count"],4)
        self.assertEqual(result["requested_worker_counts_over_cpu_count"],[8])
    def test_all_sizes_preserve_correctness_counts(self):
        result=reproduce()
        for item in result["working_sets_detail"]:
            correctness=item["correctness"]
            self.assertEqual(correctness["serial_naive"]["correct_runs"],0)
            self.assertEqual(correctness["serial_long_double"]["correct_runs"],5)
            self.assertEqual(correctness["serial_neumaier"]["correct_runs"],5)
            self.assertEqual(correctness["openmp_naive_partials"]["correct_runs"],0)
            self.assertEqual(correctness["openmp_long_double"]["correct_runs"],20)
            self.assertEqual(correctness["openmp_neumaier_state"]["correct_runs"],20)
    def test_wrong_gzip_digest_is_rejected(self):
        mutated=copy.deepcopy(self.manifest); mutated["gzip_sha256"]="0"*64
        with self.assertRaisesRegex(ValueError,"gzip payload"): decode_payload(self.encoded,mutated)
    def test_wrong_tested_head_is_rejected(self):
        mutated=copy.deepcopy(self.manifest); mutated["tested_head_sha"]="0"*40
        with self.assertRaisesRegex(ValueError,"tested_head_sha"): validate_frozen_report(self.raw,mutated)
    def test_nominal_cache_ratio_is_not_interpreted_as_dram_bandwidth(self):
        result=reproduce()
        self.assertIn("do not measure cache residency",result["interpretation"])
        self.assertIn("not DRAM bandwidth",result["evidence_boundary"][3])

if __name__=="__main__":
    unittest.main()
