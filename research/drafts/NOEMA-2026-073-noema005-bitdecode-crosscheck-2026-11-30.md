# NOEMA-2026-073 — Bit-level independent cross-check of the exact binary64 integer lattice

**Date:** 2026-11-30  
**Status:** Draft research note; not in the public catalogue; no external independent review  
**Research stream:** NOEMA-005

## Research question

Can a direct IEEE-style binary64 bit-field decoder independently map finite inputs onto the exact integer lattice of multiples of \(2^{-1074}\), and does its integer state agree with the existing as_integer_ratio()-based prototype?

## FACT

For an IEEE-style binary64 value, the sign, exponent field and fraction field determine its exact finite value. Subnormal values are integer multiples of \(2^{-1074}\). For normal values, the hidden leading significand bit and exponent field give the corresponding left shift on the same integer lattice. This representation makes integer-state addition associative and commutative; it does not by itself prove that a parallel implementation is faster or correct under a bounded fixed-width representation.

Sources:
- IEEE Std 754-2019: https://standards.ieee.org/standard/754-2019.html
- Python 3.13 struct module: https://docs.python.org/3.13/library/struct.html
- Python 3.13 fractions module: https://docs.python.org/3.13/library/fractions.html
- N. J. Higham (1993), “The Accuracy of Floating Point Summation”, SIAM Journal on Scientific Computing 14(4), 783–799, DOI: https://doi.org/10.1137/0914050

## REPRODUCED RESULT

The separate bit-field decoder was executed on CPython 3.13.5, Linux x86-64, in the managed runtime. It does not import or call the existing as_integer_ratio() accumulator for its integer-state construction.

- 16,376 singleton cases: four selected mantissa patterns, both signs, across all 2,047 finite exponent fields. Zero bitwise mismatches after applying the documented canonical-positive-zero policy; one negative-zero input is intentionally returned as +0.0.
- 500 deterministic random finite-float arrays (seed 20261130; 4,375 values) matched an exact Fraction.from_float reference in 500/500 cases; zero overflow arrays and zero bitwise mismatches.
- 2,000 simulated partition/merge trials across 1/2/4/8 local integer partitions; zero integer-state mismatches. These are sequential partition and merge simulations, not actual CPU threads.
- All 24 permutations of [1e16, 1.0, -1e16, 1.0] returned 2.0.
- Four explicit round-to-nearest ties-to-even fixtures passed bitwise.
- Largest-subnormal plus minimum-subnormal returned the minimum normal value.
- Overflow, non-finite and non-float inputs were rejected; empty input returned +0.0.

Frozen result and reproducer:
- data/noema-005/bitdecode-crosscheck-run134-2026-11-30.json
- scripts/reproduce_noema005_bitdecode_crosscheck.py --check
- tests/test_noema005_bitdecode_crosscheck.py

## INFERENCE

The bit-field decoder is a second, structurally different route to the same exact integer lattice used by the existing ratio-based Python prototype. Agreement across selected exponent/mantissa cases and seeded arrays increases confidence in the representation as a correctness oracle. The partition experiment supports the mathematical merge property of the unbounded integer state, not real-thread execution or bounded-memory C behavior.

## HYPOTHESIS

A C11/OpenMP implementation using thread-local exponent bins and a rigorously bounded carry/overflow strategy could preserve merge-order independence with lower allocation overhead than Python arbitrary-precision integers.

## UNTESTED IDEA

Implement a C/OpenMP version, compare against both Python integer-lattice decoders and MPFR, then measure runtime, peak RSS, native allocation, cache/DRAM counters and scaling on independently administered physical x86-64 and ARM64 hosts.

## Limitations

- Only four selected mantissa patterns per sign were tested for each finite exponent field; this is not exhaustive mantissa coverage.
- The random corpus is deterministic but finite.
- The reference uses Python Fraction and the same final Python rational-to-float conversion; no MPFR or external rounding oracle was used.
- The partition/merge test does not start threads or measure parallel runtime.
- No C/OpenMP kernel, memory bound, performance, energy or bare-metal benchmark was produced.
- The result has not received external independent review and is not promoted to Published.

## Next steps

1. Implement and prove a bounded-state C/OpenMP accumulator, including overflow/carry invariants.
2. Differential-test it against both Python decoders and MPFR.
3. Run real thread-count and arbitrary merge-tree tests.
4. Obtain independent physical-host replication and keep correctness, runtime and memory claims separate.
