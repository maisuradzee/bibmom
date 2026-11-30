from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/c-python-all-exponent-differential-run129-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/c-python-all-exponent-differential-run129-2026-11-30.schema.json"
REPRODUCER = ROOT / "scripts/reproduce_noema005_run129_differential_coverage.py"


class Noema005Run129DifferentialCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_frozen_result(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])

    def test_frozen_source_blobs_and_partition_arithmetic_reproduce(self):
        completed = subprocess.run(
            [sys.executable, str(REPRODUCER), "--check"],
            cwd=ROOT, check=True, capture_output=True, text=True, timeout=30,
        )
        self.assertIn("NOEMA-005 Run129 differential coverage reproduction OK", completed.stdout)

    def test_cross_architecture_result_is_correctness_only(self):
        self.assertEqual(self.record["result"]["exact_accumulator_state_mismatches"], 0)
        self.assertEqual(self.record["result"]["final_binary64_bit_mismatches"], 0)
        self.assertEqual(self.record["execution"]["native_replication"]["platforms"][0]["conclusion"], "success")
        self.assertEqual(self.record["execution"]["native_replication"]["platforms"][1]["conclusion"], "success")
        self.assertFalse(self.record["claims"]["performance_speedup_claimed"])
        self.assertFalse(self.record["claims"]["physical_bare_metal_replication_claimed"])
        self.assertFalse(self.record["claims"]["all_binary64_mantissas_exhaustively_tested"])


if __name__ == "__main__":
    unittest.main()
