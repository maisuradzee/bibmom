# NOEMA-2026-064 — Run97 Kahan-state merge comparison

**Date:** 2026-11-29 · **Status:** Preliminary · **Stream:** NOEMA-2026-005

## Question and method

Does preserving each OpenMP worker's Kahan (sum, correction) state improve cancellation-heavy reductions when merged with Kahan or Neumaier, compared with full Neumaier state, naive, long double and pairwise methods?

A C11/OpenMP benchmark processed 8,388,608 binary64 values (64 MiB) in two deterministic layouts: repeated [1e16, 1, -1e16, 1] and grouped blocks of the same values. The exact sum is N/2 = 4,194,304, checked with Python fractions.Fraction. Seven methods were run at 1, 2 and 4 requested and observed threads; each of 42 configurations used two warm-ups and ten measured repetitions (420 reductions). Timing includes OpenMP team creation/join, scan and merge.

Compiler: GCC 14.2.0; flags: -O3 -std=c11 -Wall -Wextra -Werror -fopenmp -ffp-contract=off -fno-fast-math. Environment: Linux x86-64, guest-reported AMD EPYC 9V74, KVM, five visible CPUs, four CPU-equivalents cgroup quota, 4 GiB memory limit. Peak process RSS: 95,884 KiB. Bare-metal status is not verified.

## Results — exact-reference matches

| Method | Interleaved | Grouped | Total |
|---|---:|---:|---:|
| Naive | 0/30 | 0/30 | 0/60 |
| Kahan scalar partial | 0/30 | 10/30 | 10/60 |
| Kahan state + Kahan merge | 0/30 | 10/30 | 10/60 |
| Kahan state + Neumaier merge | 0/30 | 30/30 | 30/60 |
| Neumaier state + Neumaier merge | **30/30** | **30/30** | **60/60** |
| long double | 30/30 | 10/30 | 40/60 |
| Pairwise | 0/30 | 0/30 | 0/60 |

Full Neumaier state matched the exact integer reference in all 60 runs. Kahan state with Neumaier merge improved the grouped layout to 30/30 but remained 0/30 on the interleaved layout. Kahan state with Kahan merge was 10/60, the same aggregate count as scalar Kahan.

## Median wall time (ms)

| Layout / method | 1 thread | 2 threads | 4 threads |
|---|---:|---:|---:|
| Interleaved — naive | 7.355 | 3.785 | 1.953 |
| Interleaved — Kahan scalar | 30.848 | 15.483 | 8.078 |
| Interleaved — Kahan state + Kahan merge | 30.897 | 15.415 | 7.863 |
| Interleaved — Kahan state + Neumaier merge | 28.415 | 14.784 | 7.749 |
| Interleaved — Neumaier state | 9.038 | 4.487 | 3.268 |
| Interleaved — long double | 16.421 | 8.213 | 3.974 |
| Interleaved — pairwise | 5.492 | 2.768 | 1.634 |
| Grouped — naive | 7.084 | 3.529 | 1.790 |
| Grouped — Kahan scalar | 27.926 | 14.016 | 7.265 |
| Grouped — Kahan state + Kahan merge | 28.056 | 14.332 | 7.028 |
| Grouped — Kahan state + Neumaier merge | 27.922 | 15.537 | 8.001 |
| Grouped — Neumaier state | 8.902 | 4.738 | 2.544 |
| Grouped — long double | 16.299 | 8.621 | 4.441 |
| Grouped — pairwise | 5.444 | 3.118 | 1.522 |

Timings are descriptive for one managed guest, include team creation/join and are not DRAM-bandwidth or general speedup claims.

## Evidence classification

- **FACT:** 42 configurations and 420 measured samples; actual OpenMP teams matched requests.
- **REPRODUCED RESULT:** exact-match counts in the table reproduce from the frozen raw samples and Fraction oracle.
- **INFERENCE:** retaining a correction term alone is insufficient; local accumulation and merge method both matter in these fixtures.
- **HYPOTHESIS:** ranking changes across broader random, skewed and application-shaped distributions.
- **UNTESTED IDEA:** binned/superaccumulator methods, persistent teams, physical ARM64 and controlled bare-metal x86-64 with pinning, NUMA and hardware counters.

## Limitations

One managed KVM guest only; no external-team or physical-host replication. Synthetic fixtures only. No CPU pinning, frequency locking, NUMA experiment, hardware counters or DRAM bandwidth. The exact oracle uses Fraction; MPFR was not available. long double is ABI-dependent, not a portable exact accumulator. Ten repetitions are descriptive; no confidence intervals or production claim are made.

## Reproduction

    python scripts/reproduce_noema005_run97.py
    python -m unittest discover -s tests -p 'test_noema005_run97_kahan_state.py' -v

To run a new benchmark, use scripts/run_noema005_run97.py with a new output directory and preserve the new run ID.

## Sources

- Higham, N. J. (1993), “The Accuracy of Floating Point Summation,” SIAM Journal on Scientific Computing 14(4), 783–799. https://doi.org/10.1137/0914050
- Ogita, T., Rump, S. M. & Oishi, S. (2005), “Accurate Sum and Dot Product,” SIAM Journal on Scientific Computing 26(6), 1955–1988. https://doi.org/10.1137/030601818
- OpenMP Architecture Review Board, OpenMP API Specification 5.2 (2021): https://www.openmp.org/spec-html/5.2/openmpse57.html
