# NOEMA-2026-074 — Static range proof for the native 40-limb binary64 accumulator

- **ID:** NOEMA-2026-074
- **Date:** 2026-11-30
- **Status:** Preliminary; static arithmetic audit only
- **Research stream:** NOEMA-2026-005
- **Pillars:** RESEARCH / INNOVATION

## Research question

Does the existing native C/OpenMP exact accumulator have sufficient signed integer headroom for every input length accepted by its current benchmark driver, and how does that relate to the newer Python fixed-point prototype?

## FACT — existing C implementation

The pinned source `scripts/noema005_native_accumulator_benchmark.c` (blob SHA `50f3ef40ee5c28d56c643c0e9fe79992faf8c8a1`) already contains a native exact accumulator:

- `EXACT_LIMBS = 40`, each 64 bits: 2,560-bit signed two's-complement state.
- Values are represented in integer units of (2^{-1074}).
- `exact_add_double_checked` rejects non-finite inputs.
- `exact_add_accumulator_checked` detects signed overflow and leaves the target unchanged on overflow.
- `exact_to_binary64` performs a round-to-nearest, ties-to-even conversion.
- The benchmark driver now declares `MAX_REPEAT_COUNT = 10^12` and `VALUES_PER_REPEAT = 3` as named C macros; the cap guard, count expression and triplet index use those macros.
- The current fixture values are (+2^{53}), (+1), and (-2^{53}).

This is an existing C/OpenMP implementation. The Python prototype in NOEMA-2026-072 is a separate arbitrary-precision implementation, not the first C implementation in the repository.

## REPRODUCED RESULT — conservative integer bound

For a finite binary64 value, its exact integer representation on the (2^{-1074}) lattice has magnitude at most

[
((2^{53})-1),2^{2045} < 2^{2098}.
]

The benchmark accepts at most (10^{12}) repeats and constructs three values per repeat:

[
N le 3	imes 10^{12} < 2^{42}.
]

Therefore, even if every input were the largest finite binary64 value with the same sign,

[
left|sum_{i=1}^{N} x_iight|_{	ext{lattice}}
< 2^{42},2^{2098}
=2^{2140}.
]

The positive signed limit of a 2,560-bit two's-complement accumulator is (2^{2559}-1). The conservative exponent gap is therefore **419 bits**. The negative bound is also far inside the signed range.

For the current cancellation fixture, every term has magnitude at most (2^{53}), so

[
sum |x_i| < 2^{42},2^{53}=2^{95},
]

leaving at least **2,464 bits** below the positive signed limit.

The repository reproducer first verifies the exact Git blob SHA-1, parses the three C macros, and checks that the source still enforces the repeat cap and derives the element count/index from the declared macros. Only then does it recompute these integer inequalities from the pinned constants:

```bash
python scripts/reproduce_noema005_native_range_bound.py
python -m unittest discover -s tests -p 'test_noema005_native_range_bound.py' -v
```

## INFERENCE

For the current benchmark's accepted repeat-count and three-values-per-repeat construction, the 40-limb accumulator cannot overflow from finite binary64 input magnitude alone. The existing overflow checks remain necessary for future callers that may use an unbounded stream, a larger count, a different scale, or merged states not constrained by the current driver.

The Python arbitrary-precision prototype and the C fixed-width accumulator share the same (2^{-1074}) lattice concept but have different storage and overflow contracts. They must not be treated as bitwise-equivalent until a differential test compares exact output bits.

## HYPOTHESIS

A deterministic differential harness that feeds identical binary64 bit patterns into the Python and C implementations, then combines partial states through multiple merge trees, can identify conversion or merge discrepancies before performance comparisons.

## Methodology and limitations

This is a static integer proof bound to the exact C Git blob and the parsed source contract. It is not itself a runtime test, compiler run, OpenMP execution, performance benchmark or independent hardware replication. The arithmetic is reproduced by Python integer operations; the C implementation was source-inspected but not compiled in this run.

## Next steps

1. Add a C/Python differential test using fixed binary64 bit patterns, subnormals, cancellation, ties-to-even and near-overflow values.
2. Exercise serial and OpenMP partition/merge trees and compare final 64-bit output representations.
3. Preserve overflow checks and test that a synthetic out-of-contract merge fails closed.
4. Benchmark runtime and memory on physical x86-64 and ARM64 systems with pinned affinity, frequency and NUMA provenance.

## Publication decision

Preliminary only. The integer inequalities are reproducible, but cross-implementation equivalence, compiler behavior, performance and independent hardware replication remain untested.
