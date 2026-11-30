from __future__ import annotations

import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Noema005AwsWorkingSetSummaryTests(unittest.TestCase):
    def test_aws_summary_is_pinned_and_schema_valid(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-aws-2026-11-30.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-aws-2026-11-30.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
        self.assertEqual(data["host"]["l3_cache_bytes"], 503316480)
        self.assertEqual(data["design"]["total_measured_runs"], 300)
        self.assertEqual(data["tested_head_sha"], "dd040191784dbaea7973a9e2886e1b25364123b6")

    def test_host_contexts_are_not_pooled_and_accuracy_is_preserved(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-aws-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertIn("Do not pool", " ".join(data["interpretation"]))
        for w in data["working_sets"]:
            self.assertEqual(w["correctness"]["serial_naive"], "0/5")
            self.assertEqual(w["correctness"]["serial_long_double"], "5/5")
            self.assertEqual(w["correctness"]["serial_neumaier"], "5/5")
            self.assertEqual(w["correctness"]["openmp_naive_partials"], "0/20")
            self.assertEqual(w["correctness"]["openmp_long_double"], "20/20")
            self.assertEqual(w["correctness"]["openmp_neumaier_state"], "20/20")


if __name__ == "__main__":
    unittest.main()
