from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from noema_core.noema005_native_range_bound import (
    derive_range_bound,
    git_blob_sha1,
    verify_source_binding,
)

DATA = ROOT / "data/noema-005/native-accumulator-range-proof-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/native-accumulator-range-proof-2026-11-30.schema.json"
SOURCE = ROOT / "scripts/noema005_native_accumulator_benchmark.c"


class Noema005NativeRangeBoundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.source_bytes = SOURCE.read_bytes()

    def test_closed_schema_and_frozen_arithmetic(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.snapshot))
        self.assertEqual(errors, [])
        self.assertEqual(derive_range_bound(self.snapshot), self.snapshot["derived"])

    def test_source_binding_matches_exact_git_blob_and_native_contract(self):
        result = verify_source_binding(self.snapshot, SOURCE)
        self.assertEqual(result["git_blob_sha1"], self.snapshot["source_code"]["blob_sha"])
        self.assertEqual(result["exact_limbs"], 40)
        self.assertEqual(result["max_repeat_count"], 1_000_000_000_000)
        self.assertEqual(result["values_per_repeat"], 3)
        self.assertTrue(result["repeat_cap_guard_verified"])
        self.assertTrue(result["count_expression_verified"])
        self.assertTrue(result["triplet_index_expression_verified"])

    def test_source_byte_drift_fails_closed(self):
        changed = self.source_bytes.replace(b"#define EXACT_LIMBS 40", b"#define EXACT_LIMBS 41", 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "changed.c"
            path.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, "Git blob SHA mismatch"):
                verify_source_binding(self.snapshot, path)

    def test_repeat_cap_drift_fails_even_if_blob_is_repinned(self):
        changed = self.source_bytes.replace(
            b"#define MAX_REPEAT_COUNT 1000000000000LL",
            b"#define MAX_REPEAT_COUNT 2000000000000LL",
            1,
        )
        altered = copy.deepcopy(self.snapshot)
        altered["source_code"]["blob_sha"] = git_blob_sha1(changed)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "changed.c"
            path.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, "does not match frozen proof constant"):
                verify_source_binding(altered, path)

    def test_count_expression_drift_fails_even_if_blob_is_repinned(self):
        changed = self.source_bytes.replace(
            b"long long count = VALUES_PER_REPEAT * repeats;",
            b"long long count = 2 * repeats;",
            1,
        )
        altered = copy.deepcopy(self.snapshot)
        altered["source_code"]["blob_sha"] = git_blob_sha1(changed)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "changed.c"
            path.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, "count_expression"):
                verify_source_binding(altered, path)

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
