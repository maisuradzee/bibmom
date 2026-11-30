from __future__ import annotations

import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Noema005CrossRunnerComparisonTests(unittest.TestCase):
    def test_three_runs_share_code_but_not_host_context(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-cross-runner-comparison-2026-11-30.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-cross-runner-comparison-2026-11-30.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
        self.assertEqual(len(data["runs"]), 3)
        self.assertEqual({x["l3_cache_bytes"] for x in data["runs"]}, {33554432, 503316480})
        self.assertEqual(len({x["tested_head_sha"] for x in data["runs"]}), 3)

    def test_comparison_forbids_pooling_and_dram_claims(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-cross-runner-comparison-2026-11-30.json").read_text(encoding="utf-8"))
        text = " ".join(data["cross_run_findings"] + data["limitations"]).lower()
        self.assertIn("do not pool", text)
        self.assertIn("not independent physical-host", text)
        self.assertIn("dram bandwidth", text)


if __name__ == "__main__":
    unittest.main()
