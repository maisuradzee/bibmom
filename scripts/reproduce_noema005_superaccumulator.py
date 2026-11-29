#!/usr/bin/env python3
from __future__ import annotations

import argparse
from fractions import Fraction
import itertools
import json
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SNAPSHOT = ROOT / "data" / "noema-005" / "fixed-point-superaccumulator-prototype-2026-11-30.json"

from noema_core.exact_binary64_sum import exact_binary64_sum


def fraction_reference(values: list[float]) -> float:
    exact = sum((Fraction.from_float(value) for value in values), Fraction(0, 1))
    return float(exact)


def reproduce() -> dict[str, object]:
    fixture = [1e16, 1.0, -1e16, 1.0]
    permutation_results = {exact_binary64_sum(order) for order in itertools.permutations(fixture)}
    if permutation_results != {2.0}:
        raise ValueError("cancellation fixture is not permutation invariant")

    rng = random.Random(20261130)
    comparisons = 0
    for _ in range(500):
        values = [
            math.ldexp(rng.uniform(-1.0, 1.0), rng.randint(-1000, 900))
            for _ in range(rng.randint(1, 12))
        ]
        if rng.random() < 0.2:
            values.append(rng.choice([5e-324, -5e-324, 0.0, -0.0]))
        actual = exact_binary64_sum(values)
        expected = fraction_reference(values)
        if actual != expected:
            raise ValueError("integer accumulator differs from exact Fraction reference")
        comparisons += 1

    subnormal = exact_binary64_sum([5e-324, 5e-324, -5e-324])
    if subnormal != 5e-324:
        raise ValueError("minimum-subnormal fixture mismatch")

    overflow_rejected = False
    try:
        exact_binary64_sum([sys.float_info.max, sys.float_info.max])
    except OverflowError:
        overflow_rejected = True
    if not overflow_rejected:
        raise ValueError("overflow fixture did not raise OverflowError")

    nonfinite_rejected = all(
        _raises_value_error(value) for value in (float("nan"), float("inf"), float("-inf"))
    )
    nonfloat_rejected = all(_raises_type_error(value) for value in (1, True))
    if not nonfinite_rejected or not nonfloat_rejected:
        raise ValueError("invalid input contract was not enforced")

    zero = exact_binary64_sum([-0.0, -0.0])
    if math.copysign(1.0, zero) != 1.0:
        raise ValueError("exact zero must be canonical positive zero")

    return {
        "schema_version": 1,
        "research_id": "NOEMA-2026-072",
        "prototype": "python-fixed-point-integer-accumulator",
        "accumulator_scale_exponent": 1074,
        "cancellation_fixture": {
            "permutations": 24,
            "distinct_results": [2.0],
            "order_independent": True
        },
        "deterministic_fraction_comparisons": {
            "seed": 20261130,
            "cases": comparisons,
            "exact_matches": comparisons
        },
        "subnormal_result_hex": subnormal.hex(),
        "overflow_rejected": overflow_rejected,
        "nonfinite_rejected": nonfinite_rejected,
        "nonfloat_rejected": nonfloat_rejected,
        "empty_input_result_hex": exact_binary64_sum([]).hex(),
        "negative_zero_policy": "canonical_positive_zero",
        "performance_benchmarked": False,
        "bare_metal_benchmarked": False
    }


def _raises_value_error(value: float) -> bool:
    try:
        exact_binary64_sum([value])
    except ValueError:
        return True
    return False


def _raises_type_error(value: object) -> bool:
    try:
        exact_binary64_sum([value])  # type: ignore[list-item]
    except TypeError:
        return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    actual = reproduce()
    if args.check:
        expected = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        if actual != expected:
            raise SystemExit("fixed-point accumulator result differs from frozen snapshot")
    print(json.dumps(actual, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
