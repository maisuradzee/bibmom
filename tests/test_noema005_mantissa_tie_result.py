from __future__ import annotations
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-result-run130-2026-11-30.json"
SCHEMA = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-result-run130-2026-11-30.schema.json"
SCRIPT = ROOT / "scripts" / "reproduce_noema005_run130_mantissa_tie.py"

class Noema005MantissaTieResultTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_closed_schema_and_frozen_result(self):
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(list(self.validator.iter_errors(self.record)), [])

    def test_frozen_result_reproduces_corpus_and_source_blobs(self):
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), "--check"],
            cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
        )
        self.assertIn("NOEMA-2026-092 frozen result reproduction OK", completed.stdout)

    def test_claim_boundary_rejects_bare_metal_or_performance_promotion(self):
        changed = copy.deepcopy(self.record)
        changed["claims"]["physical_bare_metal_replication"] = True
        self.assertTrue(list(self.validator.iter_errors(changed)))
        changed = copy.deepcopy(self.record)
        changed["claims"]["performance_speedup_claimed"] = True
        self.assertTrue(list(self.validator.iter_errors(changed)))

if __name__ == "__main__":
    unittest.main()
