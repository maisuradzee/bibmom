from __future__ import annotations

from fractions import Fraction
import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "tests" / "noema005_c_python_differential_harness.c"
PROTOCOL = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-protocol-run130-2026-11-30.json"
SCHEMA = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-protocol-run130-2026-11-30.schema.json"
sys.path.insert(0, str(ROOT))
from noema_core.exact_binary64_sum import exact_binary64_sum


MANTISSA_PATTERNS = (0, 1, 1 << 51, (1 << 52) - 1)
SIGN_BITS = (0, 1, 0, 1)


def bits_of(value: float) -> int:
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def signed_accumulator(hex_text: str) -> int:
    value = int(hex_text, 16)
    width = 40 * 64
    return value - (1 << width) if value & (1 << (width - 1)) else value


def reference(values: list[float]) -> tuple[int, int]:
    exact = sum((Fraction.from_float(value) for value in values), Fraction())
    scaled = exact * (1 << 1074)
    if scaled.denominator != 1:
        raise AssertionError("finite binary64 sum was not integral on the 2^-1074 lattice")
    try:
        rounded = float(exact)
    except OverflowError:
        rounded = math.inf if exact.numerator >= 0 else -math.inf
    return scaled.numerator, bits_of(rounded)


class Noema005MantissaTieAdversarialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        compiler = shutil.which("gcc")
        if compiler is None:
            raise unittest.SkipTest("GCC is required for the native C/OpenMP differential harness")
        cls.protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.tempdir = tempfile.TemporaryDirectory(prefix="noema005-mantissa-tie-")
        cls.binary = Path(cls.tempdir.name) / "mantissa-tie-differential"
        subprocess.run(
            [compiler, "-std=c11", "-O2", "-fopenmp", "-Wall", "-Wextra", "-Werror",
             str(HARNESS), "-lm", "-o", str(cls.binary)],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "tempdir"):
            cls.tempdir.cleanup()

    @staticmethod
    def cases() -> list[list[float]]:
        stratified_values = []
        for exponent in range(0x7FF):
            for sign, fraction in zip(SIGN_BITS, MANTISSA_PATTERNS):
                raw = (sign << 63) | (exponent << 52) | fraction
                value = struct.unpack(">d", struct.pack(">Q", raw))[0]
                if not math.isfinite(value):
                    raise AssertionError("finite exponent corpus unexpectedly produced a non-finite value")
                stratified_values.append(value)
        stratified = [
            stratified_values[start:start + 256]
            for start in range(0, len(stratified_values), 256)
        ]

        minimum_subnormal = float.fromhex("0x0.0000000000001p-1022")
        minimum_normal = sys.float_info.min
        maximum = sys.float_info.max
        half_ulp_at_one = 2.0 ** -53
        odd_lower = math.nextafter(1.0, 2.0)
        overflow_half_ulp = math.ldexp(1.0, 970)
        tie_cases = [
            [1.0, half_ulp_at_one],
            [odd_lower, half_ulp_at_one],
            [-1.0, -half_ulp_at_one],
            [-odd_lower, -half_ulp_at_one],
            [1.0, half_ulp_at_one, minimum_subnormal],
            [1.0, half_ulp_at_one, -minimum_subnormal],
            [odd_lower, half_ulp_at_one, minimum_subnormal],
            [odd_lower, half_ulp_at_one, -minimum_subnormal],
            [maximum, math.nextafter(overflow_half_ulp, 0.0)],
            [maximum, overflow_half_ulp],
            [-maximum, -math.nextafter(overflow_half_ulp, 0.0)],
            [-maximum, -overflow_half_ulp],
            [minimum_normal, -minimum_subnormal],
            [minimum_normal, -2.0 * minimum_subnormal],
            [minimum_normal, minimum_subnormal],
            [2.0 ** 53, 1.0, -(2.0 ** 53)],
            [-(2.0 ** 53), -1.0, 2.0 ** 53],
            [1e16, 1.0, -1e16, 1.0],
            [-0.0, 0.0],
            [maximum, maximum, -maximum],
            [-maximum, -maximum, maximum],
            [minimum_subnormal, -minimum_subnormal, -minimum_subnormal],
            [minimum_subnormal, minimum_subnormal, minimum_subnormal],
        ]
        return stratified + tie_cases

    def test_protocol_is_closed_and_matches_the_declared_corpus(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.protocol))
        self.assertEqual(errors, [])
        self.assertEqual(self.protocol["corpus"]["stratified_values"], 2047 * 4)
        self.assertEqual(self.protocol["corpus"]["stratified_group_sizes"], [256] * 31 + [252])
        self.assertEqual(self.protocol["corpus"]["total_input_arrays"], 32 + 23)
        self.assertEqual(
            self.protocol["execution"]["partition_executions_per_architecture"],
            self.protocol["corpus"]["total_input_arrays"] * 4 * 2,
        )

    def test_four_mantissa_patterns_per_exponent_and_tie_boundaries_match_c_reference(self):
        cases = self.cases()
        self.assertEqual(len(cases), 55)
        self.assertEqual([len(group) for group in cases[:32]], [256] * 31 + [252])
        self.assertEqual(len(cases[32:]), 23)
        exponent_patterns: dict[int, set[int]] = {}
        for group in cases[:32]:
            for value in group:
                raw = bits_of(value)
                exponent = (raw >> 52) & 0x7FF
                fraction = raw & ((1 << 52) - 1)
                exponent_patterns.setdefault(exponent, set()).add(fraction)
        self.assertEqual(set(exponent_patterns), set(range(0x7FF)))
        for exponent in range(0x7FF):
            self.assertEqual(exponent_patterns[exponent], set(MANTISSA_PATTERNS))
        self.assertTrue(all(math.isfinite(value) for group in cases for value in group))
        self.assertTrue(all(0 <= len(group) <= 256 for group in cases))

        lines = []
        expectations = []
        for values in cases:
            expected_units, expected_bits = reference(values)
            try:
                python_result = exact_binary64_sum(values)
            except OverflowError:
                expected_float = -math.inf if expected_units < 0 else math.inf
                self.assertEqual(expected_bits, bits_of(expected_float))
            else:
                self.assertEqual(bits_of(python_result), expected_bits)
            raw = " ".join(f"{bits_of(value):016x}" for value in values)
            for requested_threads in (1, 2, 4, 8):
                lines.append(f"{requested_threads} {len(values)} {raw}")
                for cyclic in (0, 1):
                    expectations.append((expected_units, expected_bits, requested_threads, cyclic, len(values)))

        completed = subprocess.run(
            [str(self.binary)], input="\n".join(lines) + "\n",
            check=True, capture_output=True, text=True, timeout=180,
        )
        outputs = completed.stdout.splitlines()
        self.assertEqual(len(outputs), len(expectations))
        observed_threads = set()
        observed_schedules = set()
        for output, (expected_units, expected_bits, requested, cyclic, count) in zip(outputs, expectations):
            fields = output.split("\t")
            self.assertEqual(int(fields[0]), cyclic)
            self.assertEqual(int(fields[1]), requested)
            actual = int(fields[2])
            self.assertGreaterEqual(actual, 1)
            self.assertLessEqual(actual, requested)
            self.assertEqual(int(fields[3]), count)
            observed_threads.add(actual)
            observed_schedules.add(cyclic)
            states = [signed_accumulator(value) for value in fields[4:8]]
            self.assertEqual(states, [expected_units] * 4)
            result_bits = [int(value, 16) for value in fields[8:12]]
            self.assertEqual(result_bits, [expected_bits] * 4)
            self.assertTrue(all(len(value) == 40 * 16 for value in fields[4:8]))
        self.assertEqual(observed_schedules, {0, 1})
        self.assertGreater(max(observed_threads), 1, "OpenMP runtime did not create a multi-thread team")


if __name__ == "__main__":
    unittest.main()
