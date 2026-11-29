# NOEMA-2026-041 — Run81: OpenMP scheduling and compensated-state merge order

- **ID:** NOEMA-2026-041
- **Status:** preliminary
- **Evidence status:** REPRODUCED RESULT / INFERENCE / HYPOTHESIS / UNTESTED IDEA
- **Date:** 2026-11-29
- **Research stream:** NOEMA-2026-005
- **Scope:** synthetic IEEE-754 binary64 reduction on one managed KVM x86-64 guest

## Research question

After Run80 showed that retaining the complete Neumaier (sum, compensation) state protects accuracy on two cancellation fixtures, do OpenMP static versus dynamic scheduling, chunk size, or pairwise tree merging of full compensation states improve correctness or runtime under a four-CPU quota?

## Human benefit

Accurate parallel reductions matter in simulation, scientific computing, monitoring, and decision systems where rounding errors can alter downstream decisions. A reliable result is useful only if the implementation also has predictable runtime and memory behaviour. This experiment is a narrow algorithmic test, not a claim about any production workload.

## Protocol

- Native C11 with GCC 14.2.0 and OpenMP 4.5 (macro 201511).
- Compiler flags: -O3 -fopenmp -std=c11 -march=native -fno-fast-math -ffp-contract=off.
- Two deterministic binary64 cancellation layouts, each 4,194,304 groups of [1e16, 1, -1e16], 12,582,912 values and 100,663,296 input bytes. The exact mathematical sum is 4,194,304.
- Two merge orders, both preserving each worker's full Neumaier state: serial merge and pairwise tree merge.
- OpenMP schedules: static and dynamic; chunk sizes: 4,096 and 65,536 loop iterations.
- Requested and observed worker counts: 1, 2 and 4.
- One warm-up and four measured repetitions per cell: 48 cells, 48 warm-ups and 192 measured rows.
- Wall time: CLOCK_MONOTONIC_RAW; process CPU time: CLOCK_PROCESS_CPUTIME_ID; memory: process ru_maxrss high-water mark.
- Inputs, raw report, summary, source and runner are SHA-256 pinned. The runner regenerates the inputs and both compressed artifacts.

## REPRODUCED RESULT — correctness

All 192 measured rows returned the exact integer sum 4,194,304. The same correctness result held for both merge orders, both schedules, both chunk sizes, both input layouts and all observed worker counts (1, 2, 4).

## REPRODUCED RESULT — descriptive timing

| Comparison | Result |
|---|---:|
| Four-worker / one-worker speedup, median of 16 matched comparisons | 3.412× |
| Four-worker / one-worker speedup range | 2.924×–3.953× |
| Dynamic / static wall-time ratio at four workers, median of 8 comparisons | 1.073 |
| Dynamic schedule faster comparisons | 3/8 |
| Pairwise-tree / serial-state wall-time ratio, median of 24 comparisons | 1.002 |
| Pairwise-tree / serial-state ratio range | 0.483–1.183 |
| Maximum process RSS high-water mark | 100,240 KiB |

Ratios below 1 mean the numerator was faster. In this frozen batch, dynamic scheduling was slower in the median and faster in only 3 of 8 comparisons. Pairwise tree merging was effectively tied with serial state merging at the median, with substantial cell-to-cell variation. Neither alternative has a stable general advantage in this experiment.

Four workers were faster than one worker in the tested cells, but this is a single managed guest and synthetic memory-resident input. It is not evidence of general application speedup or DRAM-bandwidth scaling.

## Environment and provenance

- Guest-reported CPU: AMD EPYC 9V74; architecture x86-64; virtualization KVM.
- Five CPUs visible; cgroup quota 400000 100000 (four CPU-equivalents).
- Memory limit: 4 GiB; one NUMA node.
- GCC 14.2.0; OpenMP macro 201511 (OpenMP 4.5).
- Interleaved input SHA-256: 403c4370dbf41581f2df40a202cdac59e0cd10763fed94d4367cf32459e9e64c.
- Grouped input SHA-256: 9b432668c57d94c0d2a3db41ed0beb0dbf173395dabd3019ce03a8652bbbd927.
- Compressed raw artifact SHA-256: 299dbcc263f6f845c1ca9fce321c71245f9c32a8c0235ab8bad08b90e50218b2.
- Uncompressed raw report SHA-256: 42fa8771b1785c2f039ec7f95ab54e16b8d9fd238e75634ae65b8fa40eee20e6.
- Compressed summary SHA-256: fa5efa8e72614f2249ad853306615413b7a9d9081798709d64fe70ac74a71fd2.
- C source SHA-256: e20d16773d65aa85b4c139d368117e5db3ceec4be0ac39fb33ae7788260fba6b.
- Python runner SHA-256: 5fe35d915f2a85a5b41b459c959ef0e39c3f99a47d7ca87d3c5107f6f77dddf1.

## INFERENCE

- Preserving the full compensation state remains the key correctness condition for these cancellation fixtures; changing the merge tree did not improve median runtime in a stable way.
- The dynamic schedule's median ratio above 1 and mixed per-cell results do not justify replacing static scheduling as a general default.
- The observed four-worker improvement is consistent with parallel execution on this guest, but it cannot be generalized beyond the synthetic workload and four-CPU quota.

## HYPOTHESIS

On a multi-socket or NUMA system, a hierarchical reduction that first merges worker states within each NUMA node and then merges node states may reduce cross-node traffic without losing full compensation state.

## UNTESTED IDEA

Compare Neumaier full-state, pairwise tree, binned accumulation and exact/superaccumulator approaches on physical x86-64 and ARM64 hosts using representative memory-bandwidth-bound workloads, hardware counters, CPU affinity and independent repetitions.

## Limitations

- One managed KVM x86-64 guest only; no bare-metal or independent-host replication.
- Five CPUs were visible but the cgroup quota was four CPU-equivalents.
- Synthetic cancellation inputs are not representative production data.
- Four measured repetitions per cell are descriptive; no confidence interval or cross-host uncertainty estimate is claimed.
- Earlier unretained pilot runs showed timing variability; only the final frozen batch is preserved and used for the numerical summary.
- ru_maxrss is process high-water RSS, not per-algorithm incremental memory or DRAM traffic.
- No physical ARM64, NUMA scaling, cache/DRAM counters or independent numerical-method review was performed.

## Next steps

1. Repeat on user-controlled bare-metal x86-64 and physical ARM64.
2. Add representative memory-bandwidth-bound workloads and hardware DRAM/cache counters.
3. Compare hierarchical NUMA reduction, binned accumulation and exact/superaccumulator algorithms.
4. Obtain independent numerical-method review before any Published status.

## Sources

1. Higham, N. J. (1993). The Accuracy of Floating Point Summation. SIAM Journal on Scientific Computing, 14(4), 783–799. https://doi.org/10.1137/0914050
2. Ogita, T., Rump, S. M., & Oishi, S. (2005). Accurate Sum and Dot Product. SIAM Journal on Scientific Computing, 26(6), 1955–1988. https://doi.org/10.1137/030601818
3. OpenMP Architecture Review Board. (2021). OpenMP API Specification 5.2. https://www.openmp.org/spec-html/5.2/openmp.html
4. GCC Project. GNU Offloading and Multi Processing Runtime Library (libgomp). https://gcc.gnu.org/onlinedocs/libgomp/
5. NOEMA. (2026-11-29). Run80 native OpenMP cancellation benchmark and frozen artifacts, PR #394. https://github.com/maisuradzee/bibmom/pull/394

## Verification status

The native benchmark was executed in this run; the raw artifact, summary, C source and Python runner are hash-pinned. Frozen artifact/schema/statistics tests and a small native OpenMP smoke test are added for CI. This remains a Preliminary single-guest result, not independent hardware replication.
