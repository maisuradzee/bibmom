from __future__ import annotations

import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Noema005WorkingSetSummaryTests(unittest.TestCase):
    def test_summary_schema_and_exact_run_metadata(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-2026-11-30.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-2026-11-30.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
        self.assertEqual(data["design"]["total_measured_runs"], 300)
        self.assertEqual(data["tested_head_sha"], "d1db3b753ff62a5d30aebd8de37a13a787f1a5a2")
        self.assertEqual(data["artifact_zip_sha256"], "f0d49cce21ca60b92559b2fb795ba77c049db989638732306e248e6a93dac401")
        self.assertEqual(data["result_json_sha256"], "cdebbeb06532cbda27b51d1d810bb71196ed8c9a88a19c48f5e94626b585a1e7")
        self.assertEqual(data["runner_sha256"], "58034078b99afc89802ed789c9e76b5de9ba5bf1224172a66be202b3ba85ef05")
        self.assertEqual(len(data["working_sets"]), 4)

    def test_all_sizes_reproduce_accuracy_and_report_hashes(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-2026-11-30.json").read_text(encoding="utf-8"))
        for w in data["working_sets"]:
            self.assertEqual(w["correctness"]["serial_naive"], "0/5")
            self.assertEqual(w["correctness"]["serial_long_double"], "5/5")
            self.assertEqual(w["correctness"]["serial_neumaier"], "5/5")
            self.assertEqual(w["correctness"]["openmp_naive_partials"], "0/20")
            self.assertEqual(w["correctness"]["openmp_long_double"], "20/20")
            self.assertEqual(w["correctness"]["openmp_neumaier_state"], "20/20")
            self.assertEqual(len(w["report_sha256"]), 64)

    def test_no_dram_bandwidth_or_physical_host_claim(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-2026-11-30.json").read_text(encoding="utf-8"))
        text = " ".join(data["interpretation"] + data["limitations"]).lower()
        self.assertIn("not dram bandwidth", text)
        self.assertIn("physical-host", text)
        comparison = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-cross-runner-comparison-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(len(comparison["runs"]), 3)
        self.assertIn("Do not pool", " ".join(comparison["cross_run_findings"]))


if __name__ == "__main__":
    unittest.main()
