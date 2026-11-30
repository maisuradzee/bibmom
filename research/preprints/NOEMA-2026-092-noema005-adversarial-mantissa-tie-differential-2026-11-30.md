# NOEMA-2026-092 — adversarial mantissa and tie-boundary differential test

**Date:** 2026-11-30  
**Status:** Preliminary  
**Evidence class:** REPRODUCED RESULT (hosted correctness corpus only)  
**Research stream:** NOEMA-2026-005

## Research question

Does the existing native C/OpenMP signed 40-limb accumulator preserve the same exact accumulator state and correctly rounded binary64 result as the Python Fraction reference when the corpus expands from one pattern per exponent field to four selected mantissa patterns per finite exponent field and includes explicit rounding-boundary, overflow, subnormal/normal and cancellation arrays?

## Method

The deterministic corpus contains:

- all 2,047 finite binary64 exponent fields (0–2046);
- four fraction patterns per exponent field: zero, least-significant fraction bit, bit 51 and all 52 fraction bits set;
- sign bits [0, 1, 0, 1], producing 8,188 stratified values;
- 32 bounded groups (31 × 256 values and a final group of 252);
- 23 additional adversarial arrays for positive/negative halfway cases, tie-adjacent perturbations, overflow boundaries, subnormal/normal transitions, cancellation and zero canonicalisation;
- 55 arrays total;
- requested OpenMP teams 1, 2, 4 and 8, with static and static,1 schedules;
- forward, reverse and balanced shard-merge checks.

This produces 55 × 4 × 2 = **440 partition executions per architecture**. Each native result is compared with an exact rational sum on the 2^-1074 integer lattice. The test compares the complete signed 2,560-bit accumulator state and final binary64 bit pattern for serial and the three merge orders.

## Results

**Hosted x86-64 passed. Hosted ARM64 passed.**

- Exact accumulator-state mismatches: **0**
- Final binary64 bit mismatches: **0**
- Quality CI: run 46460798577 — 1,980 tests passed, 1 optional skip.
- Native replication: run 46460798603 — x86-64 job 141996155712 and ARM64 job 141996156342 both passed.
- Both native jobs installed MPFR 4.2.1; MPFR and integer/Decimal cross-check suites passed.
- The existing reference differential test in the same native workflow observed actual 1/2/4/8 OpenMP teams under both schedules on both runners.

The exact tested PR head was 2e4e408470f50c7d849261133cb7079b22e0738b, based on Main 5ca70e6b39417aec4deece29211ac49be7f317c5. It was merged as 6fdd35f78dfc14ea040d916d9b47e5ab204679f8.

Frozen result: data/noema-005/mantissa-tie-adversarial-result-run130-2026-11-30.json.

## Evidence classification

- **FACT:** binary64 finite exponent fields are 0–2046; the protocol constructs four explicitly specified fraction patterns for each.
- **REPRODUCED RESULT:** the C/OpenMP accumulator and Python Fraction reference agreed bit-for-bit on all 55 synthetic arrays and 440 partition executions on each hosted architecture.
- **INFERENCE:** the native conversion/merge path handled this expanded deterministic sample consistently across hosted x86-64 and ARM64.
- **HYPOTHESIS:** the same equality will persist under additional mantissa sampling, alternate compilers and independently administered physical hosts.
- **UNTESTED IDEA:** a formal proof of the accumulator and exhaustive testing of every 52-bit mantissa or every finite input sequence.

## Limitations

1. Four selected fraction patterns do not exhaust the 2^52 mantissa space.
2. The 23 boundary arrays are targeted examples, not a proof of all halfway and overflow cases.
3. GitHub-hosted runners are not independently administered bare-metal systems.
4. The native workflow used the runner-provided GCC/OpenMP toolchain; no alternate compiler/runtime was tested.
5. This is a correctness experiment only; it makes no speedup, RSS, cache-residency or DRAM-bandwidth claim.
6. No production scientific workload or private data was used.
7. Independent external numerical-method review remains outstanding.

## Sources

1. IEEE Standards Association, *IEEE Std 754-2019 — IEEE Standard for Floating-Point Arithmetic*, 2019-07-22: https://standards.ieee.org/ieee/754/6210/
2. N. J. Higham, “The Accuracy of Floating Point Summation,” *SIAM Journal on Scientific Computing*, 14(4), 783–799 (1993), DOI: 10.1137/0914050.
3. Native C/OpenMP differential harness and Python exact reference, pinned by Git blob SHA in the frozen result record.
4. Exact-head Quality CI and native x86-64/ARM64 workflow runs cited in the frozen result record.

## Next work

Repeat the frozen corpus on independently administered physical x86-64 and ARM64 machines with distinct CPU models; add an alternate compiler/OpenMP runtime; expand directed and randomized mantissa sampling; then conduct separate runtime, memory and DRAM experiments. Keep numerical correctness claims separate from performance claims.
