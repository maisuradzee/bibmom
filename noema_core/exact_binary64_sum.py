from __future__ import annotations

from collections.abc import Iterable
from fractions import Fraction
import math
import sys

BINARY64_SCALE_EXPONENT = 1074
BINARY64_SCALE_DENOMINATOR = 1 << BINARY64_SCALE_EXPONENT


def _require_binary64() -> None:
    info = sys.float_info
    if (info.radix, info.mant_dig, info.min_exp, info.max_exp) != (2, 53, -1021, 1024):
        raise RuntimeError("exact_binary64_sum requires an IEEE-style binary64 Python float")
    if float.fromhex("0x0.0000000000001p-1022") != math.ldexp(1.0, -1074):
        raise RuntimeError("runtime does not expose the binary64 minimum subnormal")


def exact_binary64_sum(values: Iterable[float]) -> float:
    """Sum finite built-in binary64 floats exactly, then convert once to float.

    Each finite binary64 value is an integer multiple of 2**-1074. The
    arbitrary-precision integer accumulator therefore preserves the exact
    rational sum independently of input order. Conversion through Fraction
    happens once at the end. This is a correctness/reference prototype, not
    a performance-optimised or parallel production kernel.

    Exact zero is canonicalised to +0.0. If the exact result is outside the
    finite binary64 range, Fraction-to-float conversion raises OverflowError.
    """
    _require_binary64()
    accumulator = 0
    count = 0

    for index, value in enumerate(values):
        if type(value) is not float:
            raise TypeError(f"values[{index}] must be a built-in float")
        if not math.isfinite(value):
            raise ValueError(f"values[{index}] must be finite")

        numerator, denominator = value.as_integer_ratio()
        exponent = denominator.bit_length() - 1
        if denominator != (1 << exponent) or exponent > BINARY64_SCALE_EXPONENT:
            raise ValueError(f"values[{index}] is not representable on the binary64 subnormal lattice")

        accumulator += numerator << (BINARY64_SCALE_EXPONENT - exponent)
        count += 1

    if count == 0:
        return 0.0
    return float(Fraction(accumulator, BINARY64_SCALE_DENOMINATOR))
