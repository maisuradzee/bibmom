from __future__ import annotations

from fractions import Fraction
import math
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "tests" / "noema005_c_python_differential_harness.c"
sys.path.insert(0, str(ROOT))
from noema_core.exact_binary64_sum import exact_binary64_sum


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


class Noema005CPythonDifferentialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        compiler = shutil.which("gcc")
        if compiler is None:
            raise unittest.SkipTest("GCC is required for the C/Python differential harness")
        cls.tempdir = tempfile.TemporaryDirectory(prefix="noema005-c-python-diff-")
        cls.binary = Path(cls.tempdir.name) / "c-python-differential"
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
        minimum_subnormal = float.fromhex("0x0.0000000000001p-1022")
        maximum = sys.float_info.max
        cases = [
            [1e16, 1.0, -1e16, 1.0],
            [minimum_subnormal, minimum_subnormal, -minimum_subnormal],
            [maximum, -maximum, 1.0],
            [1.0, 2.0 ** -53],
            [math.nextafter(1.0, 2.0), 2.0 ** -53],
            [maximum, maximum],
            [-maximum, -maximum],
            [-0.0, -0.0],
            [-0.0, 0.0],
            [minimum_subnormal, -minimum_subnormal, -minimum_subnormal],
        ]
        rng = random.Random(0x4E4F454D41313038)
        # Stratified coverage: every finite binary64 exponent field (0..2046)
        # appears exactly once, in chunks that respect the C harness's 256-value cap.
        exponent_values = []
        for exponent in range(0x7FF):
            sign = rng.getrandbits(1) << 63
            fraction = rng.getrandbits(52)
            raw = sign | (exponent << 52) | fraction
            exponent_values.append(struct.unpack(">d", struct.pack(">Q", raw))[0])
        for start in range(0, len(exponent_values), 256):
            cases.append(exponent_values[start:start + 256])

        # Additional seeded mixed-exponent arrays exercise varied partition shapes.
        for _ in range(128):
            count = rng.randint(1, 96)
            values = []
            for _ in range(count):
                sign = rng.getrandbits(1) << 63
                exponent = rng.randint(0, 0x7FE)
                fraction = rng.getrandbits(52)
                raw = sign | (exponent << 52) | fraction
                values.append(struct.unpack(">d", struct.pack(">Q", raw))[0])
            cases.append(values)
        return cases

    def test_corpus_covers_every_finite_exponent_field(self):
        cases = self.cases()
        self.assertEqual(len(cases), 146)
        self.assertEqual([len(group) for group in cases[10:18]], [256] * 7 + [255])
        exponent_coverage = {
            (bits_of(value) >> 52) & 0x7FF
            for group in cases[10:18]
            for value in group
        }
        self.assertEqual(exponent_coverage, set(range(0x7FF)))
        self.assertTrue(all(math.isfinite(value) for group in cases for value in group))
        self.assertTrue(all(len(group) <= 256 for group in cases))

    def test_actual_openmp_static_and_cyclic_partitions_match_exact_reference(self):
        cases = self.cases()
        lines = []
        expectations = []
        for values in cases:
            expected_units, expected_bits = reference(values)
            try:
                python_result = exact_binary64_sum(values)
            except OverflowError:
                self.assertTrue(math.isinf(struct.unpack(">d", struct.pack(">Q", expected_bits))[0]))
            else:
                self.assertEqual(bits_of(python_result), expected_bits)
            raw = " ".join(f"{bits_of(value):016x}" for value in values)
            for requested_threads in (1, 2, 4, 8):
                lines.append(f"{requested_threads} {len(values)} {raw}")
                for cyclic in (0, 1):
                    expectations.append((expected_units, expected_bits, requested_threads, cyclic, len(values)))

        completed = subprocess.run(
            [str(self.binary)], input="\n".join(lines) + "\n",
            check=True, capture_output=True, text=True, timeout=120,
        )
        outputs = completed.stdout.splitlines()
        self.assertEqual(len(outputs), len(expectations))
        width = 40 * 16
        observed_threads = set()
        observed_schedules = set()
        observed_by_request: dict[tuple[int, int], set[int]] = {}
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
            observed_by_request.setdefault((cyclic, requested), set()).add(actual)
            states = [signed_accumulator(value) for value in fields[4:8]]
            self.assertEqual(states, [expected_units] * 4)
            result_bits = [int(value, 16) for value in fields[8:12]]
            self.assertEqual(result_bits, [expected_bits] * 4)
            self.assertTrue(all(len(value) == width for value in fields[4:8]))

        self.assertEqual(observed_schedules, {0, 1})
        self.assertGreater(max(observed_threads), 1, "OpenMP runtime did not create a multi-thread team")
        print("Observed OpenMP team sizes by schedule/requested team:", sorted(
            (schedule, requested, sorted(actual_sizes))
            for (schedule, requested), actual_sizes in observed_by_request.items()
        ))

    def test_nonfinite_inputs_are_rejected(self):
        nan_bits = bits_of(float("nan"))
        completed = subprocess.run(
            [str(self.binary)], input=f"2 1 {nan_bits:016x}\n",
            check=False, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(completed.returncode, 3)


if __name__ == "__main__":
    unittest.main()
