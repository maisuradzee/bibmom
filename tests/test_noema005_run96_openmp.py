from __future__ import annotations
import gzip, json, sys, unittest
import jsonschema
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import reproduce_noema005_run96 as repro
DATA = ROOT / "data" / "noema-005"

class Run96OpenMPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = json.loads(gzip.decompress((DATA / "run96-openmp-raw-2026-11-29.json.gz").read_bytes()))
        cls.summary = json.loads((DATA / "run96-openmp-summary-2026-11-29.json").read_text())

    def test_frozen_result_reproduces(self):
        result = repro.reproduce(ROOT)
        self.assertEqual(result, self.summary)
        self.assertEqual(result["total_configurations"], 30)
        self.assertEqual(result["total_measurements"], 600)

    def test_full_neumaier_state_is_exact_on_both_layouts(self):
        for layout in ("interleaved", "grouped"):
            row = self.summary["by_layout_method"][f"{layout}:neumaier"]
            self.assertEqual((row["exact_runs"], row["total_runs"]), (60, 60))

    def test_naive_and_pairwise_fail_on_the_cancellation_fixture(self):
        for layout in ("interleaved", "grouped"):
            for method in ("naive", "pairwise"):
                row = self.summary["by_layout_method"][f"{layout}:{method}"]
                self.assertEqual(row["exact_runs"], 0)
                self.assertEqual(row["total_runs"], 60)

    def test_actual_thread_counts_and_sample_lengths(self):
        for layout in self.raw["layouts"]:
            self.assertEqual(layout["exact_reference"], self.raw["n"] / 2)
            self.assertEqual(len(layout["cases"]), 15)
            for case in layout["cases"]:
                self.assertEqual(case["actual_threads"], case["requested_threads"])
                for field in ("wall_ns", "process_cpu_ns", "results"):
                    self.assertEqual(len(case[field]), 20)

    def test_long_double_is_not_promoted_to_portable_exactness(self):
        self.assertTrue(any("ABI-dependent" in item for item in self.summary["limitations"]))
        self.assertEqual(self.summary["by_layout_method"]["grouped:long_double"]["exact_runs"], 20)
        self.assertEqual(self.summary["by_layout_method"]["interleaved:long_double"]["exact_runs"], 60)

    def test_json_schemas(self):
        raw_schema = json.loads((DATA / "run96-openmp-raw.schema.json").read_text())
        summary_schema = json.loads((DATA / "run96-openmp-summary.schema.json").read_text())
        manifest_schema = json.loads((DATA / "run96-openmp-manifest.schema.json").read_text())
        manifest = json.loads((DATA / "run96-openmp-manifest-2026-11-29.json").read_text())
        jsonschema.validate(self.raw, raw_schema)
        jsonschema.validate(self.summary, summary_schema)
        jsonschema.validate(manifest, manifest_schema)

    def test_fraction_oracle(self):
        self.assertEqual(repro.exact_reference(33_554_432), 16_777_216)

if __name__ == "__main__":
    unittest.main()
