# NOEMA-2026-033 — Native OpenMP comparison of floating-point reduction algorithms

- **Status:** Preliminary
- **Portfolio stream:** NOEMA-2026-005
- **Date:** 2026-11-29
- **Evidence labels:** FACT / REPRODUCED RESULT / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

How do naive, Kahan, Neumaier, platform `long double`, and recursive pairwise reductions behave across two deterministic cancellation layouts and 1/2/4/8 actual OpenMP workers?

## Human benefit

Scientific and engineering calculations can change when worker count or partitioning changes. The experiment tests whether preserving a compensated partial state reduces that risk. It is a synthetic numerical-method comparison, not a production workload.

## Method

- Native C11 with OpenMP; GCC 14.2.0.
- Flags: `-O3 -std=c11 -Wall -Wextra -Werror -fopenmp -ffp-contract=off -fno-fast-math`.
- 4,194,304 binary64 values (32 MiB).
- Two fixtures: repeated `[1e16, 1, -1e16, 1]`; and grouped positive-large, positive-one, negative-large, positive-one blocks.
- Five algorithms, two layouts, four requested team sizes (1, 2, 4, 8): 40 configurations.
- Two warmups and 20 measured repetitions per configuration: 800 timed reductions.
- Every OpenMP team size was checked against the requested size.
- Timing uses `CLOCK_MONOTONIC_RAW`; each timed call includes OpenMP team creation/join, but excludes allocation, input generation, compilation, process startup and output.
- The exact reference is analytically `N/2 = 2,097,152`. A separate `Fraction.from_float` test verifies the exact binary64 block arithmetic.

The host was an x86-64 KVM guest reporting Intel Xeon Platinum 8370C, five visible logical CPUs, one NUMA node, a four-CPU-equivalent cgroup quota and 4 GiB memory limit. Eight workers were therefore oversubscribed relative to the quota.

## Results

| Algorithm | Exact repetitions | Total | Exact rate |
|---|---:|---:|---:|
| Naive | 0 | 160 | 0% |
| Kahan (thread-local scalar partials; Kahan merge) | 40 | 160 | 25% |
| Neumaier (thread-local sum + compensation; both fields merged with Neumaier) | 160 | 160 | 100% |
| `long double` | 120 | 160 | 75% |
| Recursive pairwise (sequential leaves up to 256 values) | 0 | 160 | 0% |

Neumaier 8-worker / 4-worker median wall-time ratios were 1.116499 for interleaved and 1.041446 for grouped input. In this run, the 8-worker median was higher in both layouts. Other methods showed mixed scaling directions. These are descriptive medians on one shared virtual host, not confidence intervals or a general scaling rule.

## Evidence classification

- **FACT:** 40 configurations and 800 timed calls were executed; actual OpenMP team sizes matched requests.
- **REPRODUCED RESULT:** worker-local Neumaier sum-plus-compensation, merged with Neumaier, matched the analytic exact reference in 160/160 repetitions.
- **INFERENCE:** preserving each worker's compensation state avoided the partition-dependent error seen in the other tested implementations on these fixtures.
- **HYPOTHESIS:** full compensated partial-state merging will remain more robust across a broader range of cancellation-heavy workloads.
- **UNTESTED IDEA:** add binned and exact/superaccumulator implementations and reproduce on bare-metal x86-64 and physical ARM64.

## Frozen artifacts and verification

- C source: `scripts/noema005_run73.c`
- Runner: `scripts/run_noema005_run73.py`
- Raw compressed JSON: `data/noema-005/raw/run73-native-openmp-algorithms-raw-2026-11-29.json.gz`
- Derived compressed JSON: `data/noema-005/run73-native-openmp-algorithms-derived-2026-11-29.json.gz`
- Manifest: `data/noema-005/run73-native-openmp-algorithms-manifest-2026-11-29.json`
- Schemas: `data/noema-005/run73-native-openmp-algorithms-{raw,manifest,derived}.schema.json`
- Reproduction command: `python scripts/run_noema005_run73.py --check`

The verifier checks compressed and uncompressed raw/derived SHA-256 values, source SHA-256, runner SHA-256, input-spec SHA-256, configuration count and the frozen derived result.

Key hashes:
- Raw compressed: `26418b0ba349503b0944439d8aaea5cafa92010bd43ebabdfdc08b3bc596068c`
- Raw uncompressed: `b6cee0eae3f90e71843757a310514bae56bc7e488a602582910d2af47b24f448`
- Derived compressed: `a2f7b75305e562ec34e3b8cdbeb0143fc1465ede01897a42c36e9ec05e6dc516`
- Derived uncompressed: `dacc82f59eda071cf9b706c85421ce1c3cbfacae7cd99e29322f8df8dfb1eb8d`
- C source: `276582451f916bf5aa0aa04d7ec880c6e695611280508aca9224e8ed039fb941`
- Runner: `c40d6dfe706363107de886185977e319e8322df2fc54df12efa6b667890209c4`
- Input specification: `4847772fca52960bb817105216189e42a5ce9fb3ab9953db3c5d6b747623ea06`
- Binary: `9e7777ab1f6d0d9793e75e0dc4f00d124e8097b7a06ddd089f9dee920ab07dea`

## Sources

1. Higham, N. J. (1993). The Accuracy of Floating Point Summation. *SIAM Journal on Scientific Computing*, 14(4), 783–799. https://doi.org/10.1137/0914050
2. Ogita, T., Rump, S. M., & Oishi, S. (2005). Accurate Sum and Dot Product. *SIAM Journal on Scientific Computing*, 26(6), 1955–1988. https://doi.org/10.1137/030601818
3. OpenMP Architecture Review Board. (2015). *OpenMP API Specification 4.5*. https://www.openmp.org/wp-content/uploads/openmp-4.5.pdf

## Limitations

One managed KVM guest; no bare-metal or independent-host replication; synthetic fixtures only; no production dataset; no binned or exact superaccumulator; no CPU pinning, frequency locking, NUMA variation or hardware DRAM counters. `long double` precision is ABI-dependent. Pairwise reduction is recursive bisection, not a binned/exact accumulator. Timings include OpenMP team startup and shared-host scheduling. No production algorithm was changed.

This record remains Preliminary and does not establish a universal algorithm ranking or worker-count policy.
