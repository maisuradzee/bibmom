from __future__ import annotations

import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Noema005AzureRepeatSummaryTests(unittest.TestCase):
    def test_azure_repeat_summary_is_pinned_and_schema_valid(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-azure-repeat-2026-11-30.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-azure-repeat-2026-11-30.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
        self.assertEqual(data["design"]["total_measured_runs"], 300)
        self.assertEqual(data["host"]["l3_cache_bytes"], 33554432)

    def test_accuracy_and_report_hashes_are_exact(self):
        data = json.loads((ROOT / "data/noema-005/memory-working-set-sweep-summary-azure-repeat-2026-11-30.json").read_text(encoding="utf-8"))
        expected = ["8207a1c741d63061e1243966dfc80de60d115e9dc345f1b8ca4030ec6ff6eef2", "760de19ee89d12a7d6d17a1b3c2d0d895cc4ee917a67db159f7b681623d6ed3c", "fadd9b460a899a45bd767bff7aa99f09cbc27c820ef34ef96ca086a9c4c41780", "43120ca78e449b32e0af0e3377a43864d4b0a248c7ee3795709a6833925b5e5a"]
        self.assertEqual([w["report_sha256"] for w in data["working_sets"]], expected)
        for w in data["working_sets"]:
            self.assertEqual(w["correctness"]["serial_naive"], "0/5")
            self.assertEqual(w["correctness"]["serial_long_double"], "5/5")
            self.assertEqual(w["correctness"]["serial_neumaier"], "5/5")
            self.assertEqual(w["correctness"]["openmp_naive_partials"], "0/20")
            self.assertEqual(w["correctness"]["openmp_long_double"], "20/20")
            self.assertEqual(w["correctness"]["openmp_neumaier_state"], "20/20")


if __name__ == "__main__":
    unittest.main()
