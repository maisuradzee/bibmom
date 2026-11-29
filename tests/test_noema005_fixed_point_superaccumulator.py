from __future__ import annotations

import json
import math
import sys
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from noema_core.exact_binary64_sum import exact_binary64_sum
import reproduce_noema005_superaccumulator as repro

DATA = ROOT / "data" / "noema-005"


class Noema005FixedPointAccumulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((DATA / "fixed-point-superaccumulator-prototype-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((DATA / "fixed-point-superaccumulator-prototype-2026-11-30.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        jsonschema.validate(self.snapshot, self.schema)

    def test_frozen_prototype_reproduces(self):
        self.assertEqual(repro.reproduce(), self.snapshot)

    def test_cancellation_fixture_is_permutation_invariant(self):
        import itertools
        values = [1e16, 1.0, -1e16, 1.0]
        self.assertEqual({exact_binary64_sum(p) for p in itertools.permutations(values)}, {2.0})

    def test_minimum_subnormal_is_preserved(self):
        self.assertEqual(exact_binary64_sum([5e-324, 5e-324, -5e-324]), 5e-324)

    def test_nonfinite_and_nonfloat_inputs_are_rejected(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                exact_binary64_sum([value])
        for value in (1, True):
            with self.subTest(value=value), self.assertRaises(TypeError):
                exact_binary64_sum([value])

    def test_exact_overflow_is_explicit(self):
        with self.assertRaises(OverflowError):
            exact_binary64_sum([sys.float_info.max, sys.float_info.max])

    def test_empty_input_and_zero_sign_policy(self):
        self.assertEqual(exact_binary64_sum([]), 0.0)
        result = exact_binary64_sum([-0.0, -0.0])
        self.assertEqual(result, 0.0)
        self.assertEqual(math.copysign(1.0, result), 1.0)


if __name__ == "__main__":
    unittest.main()
