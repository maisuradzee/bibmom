# NOEMA-005 Run80 — native OpenMP cancellation and compensated-state reduction

- **ID:** NOEMA-2026-040
- **Research stream:** NOEMA-2026-005
- **Date:** 2026-11-29
- **Status:** preliminary
- **Evidence status:** FACT, REPRODUCED_RESULT, INFERENCE, HYPOTHESIS, UNTESTED_IDEA
- **Scope:** one managed x86-64 KVM guest; native C/OpenMP CPU threads; synthetic binary64 cancellation inputs

## Research question

When a real OpenMP team partitions a cancellation-sensitive binary64 sum, does merging each worker's full Neumaier state preserve the correctly rounded expected integer more reliably than naive partial sums or scalar Kahan partials? What do wall time and aggregate process CPU time show under a four-CPU-equivalent quota?

## Human / engineering benefit

A numerically stable reduction can prevent silent loss of small contributions in parallel scientific and engineering workloads. This experiment only tests a synthetic numerical fixture; it does not establish suitability for any production workload.

## Method

- Compiler: GCC 14.2.0; compile flags: `-O3 -fopenmp -std=c11 -march=native -fno-fast-math -ffp-contract=off`.
- OpenMP macro: `_OPENMP=201511` (OpenMP 4.5 level).
- Two deterministic input layouts, each with 4,194,304 groups and 12,582,912 binary64 values (100,663,296 bytes):
  - **interleaved:** repeated `[1e16, 1, -1e16]`;
  - **grouped:** all `1e16`, then all `1`, then all `-1e16`.
- Exact expected sum: 4,194,304, representable as binary64.
- Algorithms: naive per-worker scalar sum; per-worker Kahan scalar plus Kahan merge; per-worker Neumaier `(sum, compensation)` state with both fields merged into a global Neumaier state.
- Requested and observed team sizes: 1, 2, 4 and 8; OpenMP `schedule(static)`; one warmup plus five measured repetitions per cell.
- Total: 24 cells, 120 measured rows and 24 warmup rows.
- Timing: `CLOCK_MONOTONIC_RAW` wall time and `CLOCK_PROCESS_CPUTIME_ID` process CPU time; `getrusage(RUSAGE_SELF).ru_maxrss` process high-water RSS.
- The runner regenerates both inputs and verifies their SHA-256 values; the frozen raw JSON is gzip-compressed with deterministic mtime and separately hashed.

## FACT — environment

- Guest-reported CPU model: AMD EPYC 9V74; five CPUs visible.
- Hypervisor flag: KVM.
- cgroup CPU quota: `400000 100000`, i.e. four CPU-equivalents.
- cgroup memory limit: 4 GiB.
- One NUMA node was visible.
- GCC 14.2.0; `_OPENMP=201511`.

The CPU model is guest-reported and does not identify the underlying physical host or prove exclusive cores.

## REPRODUCED_RESULT — frozen correctness matrix

Measured rows only (warmups excluded):

| Layout | Naive | Kahan partials | Neumaier full state |
|---|---:|---:|---:|
| Interleaved | 0/20 | 0/20 | **20/20** |
| Grouped | 10/20 | 15/20 | **20/20** |
| **Total** | **10/40** | **15/40** | **40/40** |

All requested teams (1, 2, 4, 8) were actually created. The 8-worker cases oversubscribed the four-CPU-equivalent quota; they do not represent eight available CPU-equivalents.

## REPRODUCED_RESULT — descriptive Neumaier-state timing

Median wall seconds across five repetitions:

| Layout | 1 worker | 2 workers | 4 workers | 8 workers |
|---|---:|---:|---:|---:|
| Interleaved | 0.014899 | 0.007566 | 0.003915 | 0.004585 |
| Grouped | 0.013633 | 0.007017 | 0.003624 | 0.003567 |

The 4-worker median was about 3.8× lower than the 1-worker median in these two fixtures. Eight workers did not provide a consistent improvement over four: it was slower on the interleaved fixture and marginally faster on the grouped fixture. With five repetitions and a virtualized quota, these are descriptive observations, not a general speedup claim.

Median process-CPU / wall-time ratios for Neumaier-state were approximately 1.0, 1.97, 3.77 and 3.91 (interleaved), and 1.0, 1.96, 3.80 and 3.85 (grouped). This confirms concurrent CPU consumption in this run; it does not imply wall-time improvement.

Peak process RSS high-water marks were 294,936 KiB (interleaved) and 295,164 KiB (grouped). This includes the resident input and process high-water state; it is not per-algorithm incremental memory or DRAM traffic.

## INFERENCE

For these two cancellation layouts and this static contiguous partitioning, preserving and merging each worker's complete Neumaier state was the only tested method that remained exact in every measured configuration. Scalar partials lose information in some worker/layout combinations.

## HYPOTHESIS

The full-state merge may remain more robust under other partitionings and larger worker counts, but this requires separate tests with pairwise/tree merges, dynamic scheduling, different chunk sizes and other numerical distributions.

## UNTESTED_IDEA

A deterministic pairwise tree merge of full compensation states may reduce serial merge cost at high worker counts. It was not implemented or tested in Run80.

## Limitations

- One managed KVM x86-64 guest only; this is not bare-metal, physical-host or independent-host replication.
- The guest-reported CPU model does not identify the underlying physical processor.
- Five visible CPUs coexist with a four-CPU-equivalent cgroup quota; eight workers intentionally oversubscribe the quota.
- Synthetic cancellation fixtures are not representative production datasets.
- Only static scheduling and one fixed partitioning protocol were tested.
- Five repetitions are descriptive; no confidence intervals or general performance claims are made.
- Peak RSS is a process high-water mark; native allocation breakdown and DRAM bandwidth/counters were not measured.
- No ARM64 or independent external reproduction was performed.

## Frozen artifacts

- Raw report (gzip): `data/noema-005/run80-openmp-raw.json.gz`
- Raw JSON SHA-256 after decompression: `b1533b491fe394cf39b79ecaf475ec886384a99a1a94b7ce1627cf65270caf14`
- Compressed artifact SHA-256: `223206ec9143ee030fb63990ada74e973ac117de3ddc43e8b7fd273ce6f01870`
- Input SHA-256 — interleaved: `403c4370dbf41581f2df40a202cdac59e0cd10763fed94d4367cf32459e9e64c`
- Input SHA-256 — grouped: `9b432668c57d94c0d2a3db41ed0beb0dbf173395dabd3019ce03a8652bbbd927`
- Reproduction command: `python scripts/noema005/run80.py`

## Sources

- Higham, N. J. (1993). *The Accuracy of Floating Point Summation*. SIAM Journal on Scientific Computing, 14(4), 783–799. https://doi.org/10.1137/0914050
- Ogita, T., Rump, S. M., & Oishi, S. (2005). *Accurate Sum and Dot Product*. SIAM Journal on Scientific Computing, 26(6), 1955–1988. https://doi.org/10.1137/030601818
- IEEE Computer Society (2019). *IEEE Std 754-2019: IEEE Standard for Floating-Point Arithmetic*. https://standards.ieee.org/ieee/754/6210/

No independent peer review has been completed. This record remains preliminary.
