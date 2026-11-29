# NOEMA-2026-072 — Fixed-point integer accumulator prototype for exact binary64 summation

**Date:** 2026-11-30  
**Status:** Preliminary — prototype and deterministic tests; no independent review  
**Research stream:** NOEMA-005

## Research question

Can finite binary64 inputs be accumulated as exact integer multiples of the smallest positive binary64 subnormal, so that input order does not affect the exact sum and only one float conversion occurs at the end?

## FACT

- Python's float `as_integer_ratio()` exposes a rational pair exactly equal to the stored floating-point value. The Python 3.13 documentation describes the exact-ratio contract and the `Fraction` constructor's exact conversion from floats.
- Higham's peer-reviewed analysis compares multiple floating-point summation methods and concludes that no single method is uniformly most accurate for every case. This motivates workload-specific evaluation rather than declaring one compensated algorithm universally best.

Sources:
- Python 3.13, Built-in Types — float.as_integer_ratio: https://docs.python.org/3.13/library/stdtypes.html#float.as_integer_ratio
- Python 3.13, fractions: https://docs.python.org/3.13/library/fractions.html
- N. J. Higham (1993), “The Accuracy of Floating Point Summation”, SIAM Journal on Scientific Computing 14(4), 783–799, DOI: https://doi.org/10.1137/0914050

## Prototype architecture

For a binary64 runtime, every finite value is an integer multiple of (2^{-1074}). For each input (x), obtain the exact pair (n/d) from `x.as_integer_ratio()`. Since (d) is a power of two and no larger than (2^{1074}), convert it to the fixed-point lattice:

[
x = n 	imes 2^{-(log_2 d)}
]

[
A leftarrow A + n 	imes 2^{1074-log_2 d}
]

The signed arbitrary-precision integer (A) therefore represents the exact sum as (A/2^{1074}). The prototype converts that rational to a Python float once at the end.

Integer addition is associative and commutative, so partial integer accumulators could in principle be merged in any order. This is an architectural property of the representation, not yet a tested parallel implementation.

## REPRODUCED RESULT

Executed in Python 3.13.5 on a managed Linux x86-64 environment; no timing or memory benchmark was run.

- All 24 permutations of the cancellation fixture ([10^{16}, 1, -10^{16}, 1]) returned exactly 2.0.
- 500 deterministic finite-float lists (seed 20261130; 1–12 values per list, exponents sampled from -1000 to 900, with occasional subnormal/zero values) matched a separate exact `Fraction.from_float` accumulation followed by one float conversion in 500/500 cases.
- The minimum-subnormal fixture ([5e-324, 5e-324, -5e-324]) returned (5e-324).
- Non-finite inputs were rejected; non-float and Boolean inputs were rejected; an exact sum outside finite binary64 range raised `OverflowError`.
- Exact zero is canonicalised to positive zero.

The frozen result is reproduced by:

```bash
python scripts/reproduce_noema005_superaccumulator.py --check
python -m unittest discover -s tests -p 'test_noema005_fixed_point_superaccumulator.py' -v
```

## INFERENCE

The fixed-point representation removes summation-order dependence for the exact integer accumulator state. It provides a simple independent oracle candidate for validating C/OpenMP reduction kernels. The final float conversion and input-domain contract still require careful treatment in a production implementation.

## HYPOTHESIS

A bounded-bin or fixed-width C superaccumulator may reduce allocation and runtime costs while retaining merge-order independence, provided the maximum term count and exponent range are formally bounded and overflow is detected.

## UNTESTED IDEA

Implement a C11/OpenMP variant with thread-local integer bins and deterministic merge; compare exactness, runtime, peak RSS, cache/DRAM counters and scaling against full Neumaier state and MPFR on independently administered bare-metal x86-64 and ARM64 hosts.

## Limitations

- This is a Python arbitrary-precision integer prototype, not a C/OpenMP kernel.
- No runtime, RSS, native allocation, cache, DRAM or energy benchmark was performed.
- No MPFR cross-check or independent external implementation was run.
- The tests compare two exact-rational accumulation paths that share Python's final Fraction-to-float conversion; they do not independently validate the conversion with MPFR.
- Only finite built-in Python floats on a binary64 runtime are accepted; integers, Booleans, Decimal, NaN and infinities are rejected.
- Exact zero is returned as +0.0; preserving the sign of an all-negative-zero input sequence is outside this prototype's contract.
- Overflow is surfaced as `OverflowError`; the prototype does not return infinity.
- No general performance advantage or production readiness is claimed.

## Next steps

1. Implement a C/OpenMP fixed-bin accumulator with explicit bounded-state and overflow analysis.
2. Compare the C implementation against this Python prototype and MPFR on deterministic adversarial and random fixtures.
3. Measure runtime, RSS, native allocations and hardware counters on physical x86-64 and ARM64 hosts.
4. Test arbitrary merge trees and thread counts while keeping accuracy and performance claims separate.
