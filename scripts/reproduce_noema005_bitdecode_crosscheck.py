#!/usr/bin/env python3
"""Independent bit-field cross-check for the exact binary64 integer lattice."""
from __future__ import annotations
import argparse
from fractions import Fraction
import hashlib
import itertools
import json
import math
import platform
import random
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data" / "noema-005" / "bitdecode-crosscheck-run134-2026-11-30.json"
SCALE_EXPONENT = 1074
SCALE_DENOMINATOR = 1 << SCALE_EXPONENT
FRACTION_MASK = (1 << 52) - 1
EXPONENT_MASK = 0x7FF
SIGN_MASK = 1 << 63


def require_binary64() -> None:
    info = sys.float_info
    if (info.radix, info.mant_dig, info.min_exp, info.max_exp) != (2, 53, -1021, 1024):
        raise RuntimeError("this experiment requires an IEEE-style binary64 Python float")
    minimum_subnormal = float.fromhex("0x0.0000000000001p-1022")
    if minimum_subnormal != math.ldexp(1.0, -1074):
        raise RuntimeError("runtime does not expose the binary64 minimum subnormal")


def float_bits(value: float) -> int:
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def bitdecode_units(value: float) -> int:
    """Decode a finite binary64 directly into units of 2**-1074."""
    if type(value) is not float:
        raise TypeError("only built-in float inputs are accepted")
    bits = float_bits(value)
    sign = -1 if bits & SIGN_MASK else 1
    exponent = (bits >> 52) & EXPONENT_MASK
    fraction = bits & FRACTION_MASK
    if exponent == EXPONENT_MASK:
        raise ValueError("non-finite input")
    if exponent == 0:
        significand, shift = fraction, 0
    else:
        significand, shift = (1 << 52) | fraction, exponent - 1
    return sign * (significand << shift)


def bitdecode_sum(values) -> float:
    require_binary64()
    accumulator = 0
    for value in values:
        accumulator += bitdecode_units(value)
    return float(Fraction(accumulator, SCALE_DENOMINATOR))


def fraction_reference(values) -> float:
    exact = sum((Fraction.from_float(value) for value in values), Fraction(0, 1))
    return float(exact)


def make_float(sign: int, exponent: int, mantissa: int) -> float:
    bits = ((sign & 1) << 63) | ((exponent & EXPONENT_MASK) << 52) | (mantissa & FRACTION_MASK)
    return struct.unpack(">d", struct.pack(">Q", bits))[0]


def reproduce() -> dict[str, object]:
    require_binary64()
    digest = hashlib.sha256()
    patterns = (0, 1, 1 << 51, FRACTION_MASK)
    singleton_cases = singleton_mismatches = negative_zero_cases = 0

    for exponent in range(2047):
        for mantissa in patterns:
            for sign in (0, 1):
                value = make_float(sign, exponent, mantissa)
                bits = float_bits(value)
                digest.update(struct.pack(">Q", bits))
                actual = bitdecode_sum([value])
                expected_bits = float_bits(0.0) if value == 0.0 else bits
                if value == 0.0 and sign == 1:
                    negative_zero_cases += 1
                if float_bits(actual) != expected_bits:
                    singleton_mismatches += 1
                singleton_cases += 1

    rng = random.Random(20261130)
    merge_rng = random.Random(13420261130)
    arrays = 500
    values_seen = finite_arrays = overflow_arrays = random_mismatches = 0
    merge_trials = merge_mismatches = 0

    for _ in range(arrays):
        values = []
        for _ in range(rng.randint(1, 16)):
            while True:
                bits = rng.getrandbits(64)
                if ((bits >> 52) & EXPONENT_MASK) != EXPONENT_MASK:
                    break
            values.append(struct.unpack(">d", struct.pack(">Q", bits))[0])
            digest.update(struct.pack(">Q", bits))
        values_seen += len(values)

        try:
            expected = fraction_reference(values)
            expected_overflow = False
        except OverflowError:
            expected, expected_overflow = None, True
            overflow_arrays += 1
        try:
            actual = bitdecode_sum(values)
            actual_overflow = False
        except OverflowError:
            actual, actual_overflow = None, True

        if expected_overflow != actual_overflow:
            random_mismatches += 1
        elif not expected_overflow:
            finite_arrays += 1
            if float_bits(actual) != float_bits(expected):
                random_mismatches += 1

        direct_state = sum(bitdecode_units(value) for value in values)
        # Simulate local integer states and arbitrary merge trees; no CPU threads are started.
        for workers in (1, 2, 4, 8):
            partials = [
                sum(bitdecode_units(value) for value in values[index::workers])
                for index in range(workers)
            ]
            merge_rng.shuffle(partials)
            while len(partials) > 1:
                partials = [
                    partials[index] + partials[index + 1]
                    if index + 1 < len(partials) else partials[index]
                    for index in range(0, len(partials), 2)
                ]
            if partials[0] != direct_state:
                merge_mismatches += 1
            merge_trials += 1

    fixture = (1e16, 1.0, -1e16, 1.0)
    permutation_results = {bitdecode_sum(order) for order in itertools.permutations(fixture)}
    ties = (
        ((1.0, 2.0**-53), 1.0),
        ((1.0, 3.0 * (2.0**-53)), 1.0 + 2.0**-51),
        ((-1.0, -(2.0**-53)), -1.0),
        ((-1.0, -3.0 * (2.0**-53)), -(1.0 + 2.0**-51)),
    )
    tie_mismatches = sum(float_bits(bitdecode_sum(v)) != float_bits(expected) for v, expected in ties)

    largest_subnormal = float.fromhex("0x0.fffffffffffffp-1022")
    minimum_subnormal = float.fromhex("0x0.0000000000001p-1022")
    minimum_normal = float.fromhex("0x1.0000000000000p-1022")
    boundary = bitdecode_sum((largest_subnormal, minimum_subnormal))

    overflow_rejected = False
    try:
        bitdecode_sum((sys.float_info.max, sys.float_info.max))
    except OverflowError:
        overflow_rejected = True
    nonfinite_rejected = all(_raises_value_error(x) for x in (float("nan"), float("inf"), float("-inf")))
    nonfloat_rejected = all(_raises_type_error(x) for x in (1, True))
    zero = bitdecode_sum((-0.0, -0.0))

    return {
        "schema_version": 1,
        "research_id": "NOEMA-2026-073",
        "run_id": "NOEMA-005-RUN134",
        "algorithm": "binary64-bitfield-to-2^-1074-integer-lattice",
        "accumulator_scale_exponent": SCALE_EXPONENT,
        "environment": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "platform": platform.system(),
            "machine": platform.machine(),
            "physical_host_verified": False,
            "parallel_cpu_threads_executed": False
        },
        "singleton_exponent_field_test": {
            "finite_exponent_fields": 2047,
            "mantissa_patterns_per_sign": 4,
            "signs": 2,
            "cases": singleton_cases,
            "bitwise_mismatches": singleton_mismatches,
            "canonicalized_negative_zero_cases": negative_zero_cases
        },
        "random_fraction_crosscheck": {
            "seed": 20261130,
            "arrays": arrays,
            "values": values_seen,
            "finite_result_arrays": finite_arrays,
            "overflow_arrays": overflow_arrays,
            "bitwise_mismatches": random_mismatches,
            "reference": "sum(Fraction.from_float(x)) then one Python float conversion"
        },
        "partition_merge": {
            "worker_partitions": [1, 2, 4, 8],
            "trials": merge_trials,
            "integer_state_mismatches": merge_mismatches,
            "merge_order": "seeded shuffled pairwise tree"
        },
        "cancellation_fixture": {
            "permutations": 24,
            "distinct_results": sorted(permutation_results),
            "order_independent": permutation_results == {2.0}
        },
        "rounding_ties_to_even": {
            "fixtures": len(ties),
            "bitwise_mismatches": tie_mismatches
        },
        "subnormal_to_normal_boundary": {
            "passed": float_bits(boundary) == float_bits(minimum_normal),
            "result_hex": boundary.hex()
        },
        "contract": {
            "overflow_rejected": overflow_rejected,
            "nonfinite_rejected": nonfinite_rejected,
            "nonfloat_rejected": nonfloat_rejected,
            "empty_input_result_hex": bitdecode_sum(()).hex(),
            "negative_zero_policy": "canonical_positive_zero",
            "negative_zero_canonical": zero == 0.0 and math.copysign(1.0, zero) == 1.0
        },
        "input_sha256": digest.hexdigest(),
        "performance_benchmarked": False,
        "bare_metal_benchmarked": False,
        "external_independent_review": False
    }


def _raises_value_error(value: float) -> bool:
    try:
        bitdecode_sum((value,))
    except ValueError:
        return True
    return False


def _raises_type_error(value: object) -> bool:
    try:
        bitdecode_sum((value,))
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
        stable_actual = {k: v for k, v in actual.items() if k != "environment"}
        stable_expected = {k: v for k, v in expected.items() if k != "environment"}
        if stable_actual != stable_expected:
            raise SystemExit("bit-decode cross-check differs from frozen snapshot")
    print(json.dumps(actual, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
