# NOEMA-2026-091 — Full finite-exponent differential coverage for the C/Python exact binary64 accumulator

**Status:** draft  
**Evidence class:** pending exact-head CI; no result is claimed in this draft  
**Date:** 2026-11-30  
**Parent stream:** NOEMA-2026-005

## Research question

Does the native 40-limb C/OpenMP accumulator produce the same exact signed accumulator state and final binary64 bit pattern as the Python fixed-point reference across every finite binary64 exponent field, varied input grouping, static/cyclic partitions, and forward/reverse/balanced shard merges?

## Rationale

The existing differential harness already compares Python Fraction references, the Python fixed-point accumulator and a C/OpenMP 40-limb accumulator. Its randomized corpus selected from a small set of exponent fields. The new test adds stratified coverage of all 2,047 finite exponent-field values (0 through 2,046), plus seeded mixed-exponent arrays. This is a coverage improvement, not a new numerical algorithm or a performance claim.

## Pre-registered method

- Preserve the ten existing edge fixtures.
- Generate one finite binary64 bit pattern for every exponent field 0–2,046, with deterministic random sign and 52-bit fraction, using seed 0x4E4F454D41313038.
- Split the 2,047 values into eight groups of at most 256 values, respecting the C harness input cap.
- Add 128 deterministic mixed-exponent arrays of 1–96 values, with exponent fields sampled from 0–2,046 using the same seed.
- For every case, request OpenMP teams of 1, 2, 4 and 8 workers and run both schedule(static) and schedule(static,1).
- Compare the serial exact integer reference and all C forward, reverse and balanced merge states against Python Fraction arithmetic.
- Compare final binary64 bit patterns, not approximate decimal strings.
- Retain explicit overflow-to-infinity, minimum-subnormal, cancellation and signed-zero fixtures.
- Reject NaN and infinities at the native input boundary.

Expected deterministic corpus size is 146 input arrays. Each array is evaluated under four requested team sizes and two partition schedules, for 1,168 partition executions. This is a test design count, not a statement that CI has passed.

## Evidence classification

- **FACT:** finite IEEE-style binary64 values are integer multiples of 2^-1074; the repository's Python reference constructs the exact rational sum with Fraction.
- **REPRODUCED RESULT:** pending exact-head CI and frozen test output.
- **INFERENCE:** full exponent-field coverage should expose exponent-distribution gaps in the previous selected-exponent corpus, but it does not exhaust all 52-bit mantissas or all possible input sequences.
- **HYPOTHESIS:** broader exponent coverage may reveal a C/Python conversion or merge discrepancy not exercised by the prior corpus.
- **UNTESTED IDEA:** extend the same corpus to multiple compilers and independently administered physical x86-64/ARM64 hosts after hosted CI succeeds.

## Limitations

- One generated mantissa/sign pattern per exponent field is not exhaustive over binary64 values.
- The test is synthetic and does not establish application-level accuracy or performance.
- GitHub-hosted runners are not independent bare-metal replication.
- OpenMP requested team sizes do not guarantee that every runner creates the full team; actual team sizes are recorded and constrained to 1..requested.
- No timing correction, speedup, memory-bandwidth or physical-host claim is made.

## Reproduction

The test is tests/test_noema005_c_python_differential.py and compiles tests/noema005_c_python_differential_harness.c against scripts/noema005_native_accumulator_benchmark.c. It uses GCC, OpenMP, Python Fraction, deterministic seeds and exact binary64 bit comparisons. Run the repository's full NOEMA Quality CI on the exact PR head; the evidence status must remain pending until the run completes successfully.

## Next step

After exact-head CI, preserve the test-run ID, tested head SHA, observed OpenMP team sizes, compiler/runtime versions and the final pass/skip counts. Only then update this draft's result section. Keep physical-host replication as a separate future experiment.
