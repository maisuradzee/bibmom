# NOEMA-2026-043 — Run82: cancellation accuracy under a 256 MiB memory scan

- **ID:** NOEMA-2026-043
- **Status:** preliminary
- **Evidence status:** FACT / REPRODUCED_RESULT / INFERENCE / HYPOTHESIS / UNTESTED_IDEA
- **Date:** 2026-11-29
- **Research stream:** NOEMA-2026-005
- **Pillars:** RESEARCH, INNOVATION

## Research question

For a deterministic cancellation-heavy binary64 input occupying 256 MiB, how do naive, Kahan, and full-state Neumaier reductions compare for exact-result recovery and wall-time scan throughput on 1, 2 and 4 actual OpenMP workers? The run does not record a verified last-level-cache size, so no cache-residency comparison is claimed.

## Human benefit

Numerically stable reductions matter in scientific and engineering pipelines where aggregation error can change a decision or invalidate a result. This experiment also makes the accuracy/performance trade-off visible instead of treating faster execution as sufficient evidence of a better algorithm.

## Input and method

A native C11/OpenMP program generated a deterministic little-endian binary64 array in memory. The repeating four-value pattern was [1e16, 1, -1e16, 1], repeated 8,388,608 times:

- 33,554,432 binary64 values;
- 268,435,456 input bytes (256 MiB);
- exact mathematical sum: 16,777,216;
- deterministic input SHA-256: f38b214978b0c3adf9e0ea1fb953352d567f812432ebedb30738a80c20325645.

The program compared four methods: naive thread-local partial sums, Kahan thread-local partial sums, Neumaier (sum, compensation) states merged serially, and the same full states merged as a pairwise tree. Each of the 12 algorithm/worker cells had one warm-up and five measured repetitions. Requested worker counts were 1, 2 and 4; the raw artifact records the actual OpenMP team size.

Compilation used GCC 14.2.0 with -std=c11 -O3 -fopenmp -march=native -fno-fast-math -ffp-contract=off -Wall -Wextra -Werror. Runtime binding was OMP_DYNAMIC=FALSE, OMP_PROC_BIND=close, OMP_PLACES=cores.

## Results

**Evidence status: REPRODUCED_RESULT.** The final frozen run contained 12 warm-ups and 60 measured rows. Both Neumaier full-state variants returned the exact expected result in all 30 measured runs. Naive and Kahan partial-sum variants returned the wrong result in all 30 measured runs for this input. The final run recorded zero additional cgroup throttled periods and zero additional throttled microseconds.

| Method | Workers | Median wall time | Effective scan throughput | Exact runs |
|---|---:|---:|---:|---:|
| Naive | 1 | 28.692 ms | 9.36 GB/s | 0/5 |
| Naive | 2 | 16.278 ms | 16.49 GB/s | 0/5 |
| Naive | 4 | 8.017 ms | 33.48 GB/s | 0/5 |
| Kahan | 1 | 118.088 ms | 2.27 GB/s | 0/5 |
| Kahan | 2 | 59.030 ms | 4.55 GB/s | 0/5 |
| Kahan | 4 | 31.970 ms | 8.40 GB/s | 0/5 |
| Neumaier state, serial merge | 1 | 35.646 ms | 7.53 GB/s | 5/5 |
| Neumaier state, serial merge | 2 | 23.334 ms | 11.50 GB/s | 5/5 |
| Neumaier state, serial merge | 4 | 13.520 ms | 19.85 GB/s | 5/5 |
| Neumaier state, tree merge | 1 | 37.999 ms | 7.06 GB/s | 5/5 |
| Neumaier state, tree merge | 2 | 26.874 ms | 9.99 GB/s | 5/5 |
| Neumaier state, tree merge | 4 | 13.543 ms | 19.82 GB/s | 5/5 |

Effective scan throughput is calculated as input bytes divided by measured wall time. It is **not** a hardware DRAM-bandwidth measurement. The tree merge was slightly slower at four workers (13.543 vs 13.520 ms) and slower at two workers (26.874 vs 23.334 ms). The two-thread tree cell had a wide range (18.132–27.120 ms). No general tree-merge advantage is claimed.

## Evidence classification

### FACT

- The recorded environment reported x86-64, AMD EPYC 9V74, KVM, five visible CPUs, one NUMA node, a four-CPU-equivalent cgroup quota and a 4 GiB memory limit.
- GCC reported version 14.2.0. The run used OpenMP through -fopenmp and recorded the actual worker team in every raw row.
- The final run's cgroup delta recorded zero additional throttled periods and zero additional throttled microseconds during the measured process.
- The frozen raw CSV and C source are SHA-256 pinned in the manifest. For provenance, the manifest distinguishes the local execution-copy hash (595d3c40b0e2ec48cf634790e73a61f1057754feacfb41c4553c5883a647e1f2) from the committed reproduction-runner hash (4ea1ba603dbdcd67a93d07d870c19847efa8690cb0c485b993173eeb905102bb); the CI test verifies the committed runner and frozen raw artifact.

### REPRODUCED_RESULT

- Neumaier full-state serial and tree merges matched the exact integer result in 30/30 measured runs.
- Naive and Kahan partial sums did not match the exact result in 30/30 measured runs.
- The tree merge was slightly slower at both two and four workers in this run; no universal merge-order advantage is claimed.

### INFERENCE

- Retaining the compensation component through the merge was necessary for this particular cancellation fixture; a scalar partial sum discarded information needed to recover the exact total.
- A faster scan is not necessarily a useful result: naive and Kahan were faster or slower by different margins but failed the exactness check for this fixture.
- The small and workload-specific timing differences do not justify making a pairwise tree the default merge strategy.

### HYPOTHESIS

- A hierarchical Neumaier-state merge may remain competitive on larger worker counts or NUMA systems, but this must be measured with controlled affinity and hardware counters.

### UNTESTED IDEA

- Add a representative scientific workload and compare Neumaier-state reduction against binned and exact/superaccumulator methods on physical x86-64 and ARM64 hosts.

## Limitations

1. This was one managed KVM x86-64 container, not a bare-metal host or an independent physical-host replication.
2. Five CPUs were visible but the cgroup quota was four CPU-equivalents; the four-worker result does not establish scaling beyond that quota.
3. The input is a synthetic cancellation fixture, not a representative application dataset.
4. Only five measured repetitions per cell were collected; no confidence intervals or broad speedup claim are justified.
5. No hardware DRAM/cache counters or controlled CPU-frequency measurements were available. Effective scan throughput must not be described as measured DRAM bandwidth.
6. Peak RSS is a process high-water mark, not per-algorithm incremental memory.
7. The experiment establishes exact agreement for this frozen input only, not a universal correctly-rounded guarantee for all binary64 arrays.

## Reproduction

From the repository root, run:

~~~bash
OMP_DYNAMIC=FALSE OMP_PROC_BIND=close OMP_PLACES=cores \
  python scripts/noema005/run82.py --output-dir data/noema-005
~~~

The runner regenerates the input deterministically, compiles the C program, records environment/cgroup metadata, and writes the raw CSV and full manifest. The CI smoke test uses a smaller input; the frozen-result test verifies the committed hashes and exactness matrix without claiming a second physical-host run.

## Sources

- Higham, N. J. (1993). The Accuracy of Floating Point Summation. SIAM Journal on Scientific Computing, 14(4), 783–799. https://doi.org/10.1137/0914050
- Ogita, T., Rump, S. M., & Oishi, S. (2005). Accurate Sum and Dot Product. SIAM Journal on Scientific Computing, 26(6), 1955–1988. https://doi.org/10.1137/030601818
- OpenMP Architecture Review Board. (2021). OpenMP API Specification 5.2. https://www.openmp.org/spec-html/5.2/openmp.html
- GCC Project. GNU Offloading and Multi Processing Runtime Library (libgomp). https://gcc.gnu.org/onlinedocs/libgomp/
