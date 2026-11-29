from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from noema_core.noema005_native_range_bound import derive_range_bound

DATA = ROOT / "data/noema-005/native-accumulator-range-proof-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/native-accumulator-range-proof-2026-11-30.schema.json"


class Noema005NativeRangeBoundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_frozen_arithmetic(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.snapshot))
        self.assertEqual(errors, [])
        self.assertEqual(derive_range_bound(self.snapshot), self.snapshot["derived"])

    def test_generic_finite_binary64_bound_has_large_signed_headroom(self):
        result = derive_range_bound(self.snapshot)
        self.assertTrue(result["max_elements_less_than_2_pow_42"])
        self.assertTrue(result["max_finite_scaled_integer_less_than_2_pow_2098"])
        self.assertTrue(result["absolute_sum_less_than_2_pow_2140"])
        self.assertTrue(result["absolute_sum_less_than_signed_positive_limit"])
        self.assertEqual(result["general_margin_bits"], 419)

    def test_current_cancellation_fixture_has_even_larger_headroom(self):
        result = derive_range_bound(self.snapshot)
        self.assertTrue(result["current_fixture_absolute_sum_less_than_2_pow_95"])
        self.assertEqual(result["current_fixture_margin_bits"], 2464)

    def test_scope_does_not_remove_overflow_guards_or_claim_benchmarks(self):
        result = derive_range_bound(self.snapshot)
        self.assertTrue(result["overflow_checks_still_required_for_unbounded_reuse"])
        self.assertFalse(result["physical_benchmark_performed"])
        self.assertFalse(result["independent_host_replication_performed"])


if __name__ == "__main__":
    unittest.main()
