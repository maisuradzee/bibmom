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
        for _ in range(64):
            count = rng.randint(1, 96)
            values = []
            for _ in range(count):
                sign = rng.getrandbits(1) << 63
                exponent = rng.choice([0, 1, 2, 10, 500, 900, 1022, 1023, 1024, 1500, 2000, 2045, 2046])
                fraction = rng.getrandbits(52)
                raw = sign | (exponent << 52) | fraction
                values.append(struct.unpack(">d", struct.pack(">Q", raw))[0])
            cases.append(values)
        return cases

    def test_serial_and_partition_merge_orders_match_exact_python_reference(self):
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
            for shards in (1, 2, 4, 8):
                raw = " ".join(f"{bits_of(value):016x}" for value in values)
                lines.append(f"{shards} {len(values)} {raw}")
                expectations.append((expected_units, expected_bits, shards, len(values)))

        completed = subprocess.run(
            [str(self.binary)], input="\n".join(lines) + "\n",
            check=True, capture_output=True, text=True, timeout=60,
        )
        outputs = completed.stdout.splitlines()
        self.assertEqual(len(outputs), len(expectations))
        width = 40 * 16
        for output, (expected_units, expected_bits, shards, count) in zip(outputs, expectations):
            fields = output.split("\t")
            self.assertEqual(int(fields[0]), shards)
            self.assertEqual(int(fields[1]), count)
            states = [signed_accumulator(value) for value in fields[2:6]]
            self.assertEqual(states, [expected_units] * 4)
            result_bits = [int(value, 16) for value in fields[6:10]]
            self.assertEqual(result_bits, [expected_bits] * 4)
            self.assertTrue(all(len(value) == width for value in fields[2:6]))

    def test_nonfinite_inputs_are_rejected(self):
        nan_bits = bits_of(float("nan"))
        completed = subprocess.run(
            [str(self.binary)], input=f"2 1 {nan_bits:016x}\n",
            check=False, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(completed.returncode, 3)


if __name__ == "__main__":
    unittest.main()
