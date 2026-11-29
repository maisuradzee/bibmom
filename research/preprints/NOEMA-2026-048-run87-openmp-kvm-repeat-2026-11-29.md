# NOEMA-2026-048 — Run87: repeated 256 MiB OpenMP cancellation scan

- **ID:** NOEMA-2026-048
- **Status:** preliminary
- **Date:** 2026-11-29
- **Research stream:** NOEMA-2026-005
- **Pillarz:** RESEARCH, INNOVATION
- **Evidence status:** FACT / REPRODUCED RESULT / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

Does a repeated native C11/OpenMP run on a second managed execution instance reproduce the exactness matrix and timing profile of the existing 256 MiB cancellation scan, and does it support a stable preference for serial or pairwise-tree merging of full Neumaier states?

## Human benefit

Parallel reductions are used in scientific, engineering and monitoring systems. A numerically reliable implementation should preserve the information needed for accurate aggregation, while performance claims must be based on repeatable measurements rather than a single favorable timing cell. This is a narrow numerical-method experiment, not evidence of direct public-health impact.

## Protocol

- Deterministic little-endian binary64 pattern: `[1e16, 1, -1e16, 1]` repeated 8,388,608 times.
- 33,554,432 values; 268,435,456 input bytes (256 MiB); exact mathematical sum: 16,777,216.
- Four methods: naive scalar partials, Kahan scalar partials, full Neumaier `(sum, compensation)` states with serial merge, and full Neumaier states with pairwise-tree merge.
- Requested and observed OpenMP teams: 1, 2 and 4 workers.
- One warm-up and five measured repetitions per algorithm/worker cell: 12 cells, 72 raw rows, 60 measured rows.
- GCC 14.2.0; `-std=c11 -O3 -fopenmp -march=native -fno-fast-math -ffp-contract=off -Wall -Wextra -Werror`.
- Runtime settings: `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`.
- Timing uses `CLOCK_MONOTONIC_RAW`; process peak RSS is `ru_maxrss`.
- Source, raw CSV and deterministic input are SHA-256 pinned; the runner is pinned by its Git blob SHA-1 and repository commit.

## Results

**REPRODUCED RESULT — exactness.** The 30 measured runs using full Neumaier states (serial and tree merge) returned the exact expected sum in 30/30 cases. Naive and Kahan scalar partials returned an incorrect result in 0/30 cases. The actual OpenMP team sizes were 1, 2 and 4 as requested.

| Method | Workers | Median wall time | Effective scan throughput | Exact runs |
|---|---:|---:|---:|---:|
| Naive | 1 | 30.082 ms | 8.93 GB/s | 0/5 |
| Naive | 2 | 14.737 ms | 18.22 GB/s | 0/5 |
| Naive | 4 | 7.373 ms | 36.41 GB/s | 0/5 |
| Kahan | 1 | 113.209 ms | 2.37 GB/s | 0/5 |
| Kahan | 2 | 57.319 ms | 4.68 GB/s | 0/5 |
| Kahan | 4 | 29.103 ms | 9.22 GB/s | 0/5 |
| Neumaier state, serial merge | 1 | 36.152 ms | 7.43 GB/s | 5/5 |
| Neumaier state, serial merge | 2 | 18.213 ms | 14.74 GB/s | 5/5 |
| Neumaier state, serial merge | 4 | 13.434 ms | 19.98 GB/s | 5/5 |
| Neumaier state, tree merge | 1 | 36.862 ms | 7.28 GB/s | 5/5 |
| Neumaier state, tree merge | 2 | 18.423 ms | 14.57 GB/s | 5/5 |
| Neumaier state, tree merge | 4 | 9.400 ms | 28.56 GB/s | 5/5 |

Effective scan throughput is input bytes divided by wall time; it is not a hardware DRAM-bandwidth measurement. Process peak RSS was 263,040 KiB. The cgroup counter delta recorded one throttled period and 230 microseconds of throttled time during this run.

## Comparison with Run82

Run82 recorded four-worker medians of 13.520 ms for serial-state merge and 13.543 ms for tree merge (tree/serial ratio 1.002). Run87 recorded 13.434 ms and 9.400 ms respectively (ratio 0.700). The large change in the tree-merge timing, without a corresponding correctness change, means the single Run87 timing cannot establish a stable tree-merge advantage. The two runs are repeats in the same reported KVM/CPU-quota environment class, not independent physical-host replications.

## Evidence classification

### FACT

- The manifest records x86-64, guest-reported AMD EPYC 9V74, KVM, five visible CPUs, a four-CPU-equivalent cgroup quota, one NUMA node and a 4 GiB memory limit.
- GCC reported version 14.2.0; the actual OpenMP team sizes were 1, 2 and 4.
- The deterministic input hash is `f38b214978b0c3adf9e0ea1fb953352d567f812432ebedb30738a80c20325645`.
- The run recorded one additional cgroup-throttled period and 230 microseconds of throttled time.

### REPRODUCED RESULT

- Full Neumaier-state serial and tree variants matched the exact sum in 30/30 measured rows.
- Naive and Kahan scalar partials failed to match the exact sum in 30/30 measured rows for this fixture.

### INFERENCE

- Retaining the compensation component through the merge remains necessary for this particular cancellation fixture.
- The Run82/Run87 timing difference does not support a general preference for pairwise-tree merging; timing is sensitive to the managed execution environment and needs more independent repeats.
- Effective scan throughput must not be reported as DRAM bandwidth without hardware counters and a controlled memory-system protocol.

### HYPOTHESIS

- A hierarchical NUMA-aware merge may reduce cross-node traffic on physical multi-socket systems while preserving full compensation state.

### UNTESTED IDEA

- Compare binned and exact/superaccumulator algorithms on physical x86-64 and ARM64 hosts with controlled affinity, frequency telemetry, NUMA placement and hardware counters.

## Limitations

1. This is one managed KVM x86-64 container run, not bare-metal or independent-host replication.
2. The guest-reported CPU model and four-CPU-equivalent quota match the recorded Run82 environment class; this is a repeat, not a new architecture or independent host.
3. The input is a synthetic cancellation fixture, not a representative production workload.
4. Five measured repetitions per cell are descriptive; no confidence intervals or broad speedup claims are justified.
5. Effective scan throughput is input bytes divided by wall time, not measured DRAM bandwidth.
6. `ru_maxrss` is process high-water RSS, not per-algorithm incremental memory.
7. No physical ARM64, NUMA scaling, hardware DRAM/cache counters or controlled CPU-frequency data were available.
8. The result establishes exact agreement for this frozen input only, not a universal correctly-rounded guarantee for all binary64 arrays.

## Reproduction

From the repository root:

~~~bash
python scripts/noema005/run87.py --output-dir data/noema-005
~~~

The runner compiles the committed C source, regenerates the deterministic input in memory, records the cgroup/environment metadata, and writes the raw CSV and manifest. CI verifies the frozen raw artifact, hashes, schema and exactness matrix; the CI test does not claim a second physical-host execution.

## Sources

1. Higham, N. J. (1993). *The Accuracy of Floating Point Summation*. SIAM Journal on Scientific Computing, 14(4), 783–799. https://doi.org/10.1137/0914050
2. Ogita, T., Rump, S. M., & Oishi, S. (2005). *Accurate Sum and Dot Product*. SIAM Journal on Scientific Computing, 26(6), 1955–1988. https://doi.org/10.1137/030601818
3. OpenMP Architecture Review Board. (2021). *OpenMP API Specification 5.2*. https://www.openmp.org/spec-html/5.2/openmp.html
4. GCC Project. *GNU Offloading and Multi Processing Runtime Library (libgomp)*. https://gcc.gnu.org/onlinedocs/libgomp/

## Verification status

- Native C/OpenMP run: completed in the current managed KVM execution environment.
- Frozen raw CSV, source, runner and input hashes: recorded.
- Manifest schema and frozen-result tests: added; CI pending.
- Independent physical-host replication and numerical-method review: pending.
- Publication status: Preliminary; not Published.
