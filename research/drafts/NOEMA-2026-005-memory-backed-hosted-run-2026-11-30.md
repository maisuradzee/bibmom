# NOEMA-2026-005 — Run112 hosted memory-backed OpenMP result and cache-context audit

- **Date:** 2026-11-30
- **Status:** Preliminary; one exact-head GitHub-hosted x86-64 run, not independent physical-host replication
- **Experiment:** NOEMA-2026-005-MEMORY-001
- **Workflow run:** https://github.com/maisuradzee/bibmom/actions/runs/46352233519
- **Artifact ID:** 15347260659
- **Artifact SHA-256:** `0badf3570fa2afdd70f94e6f861f76c7d768b364bc99731da0b99fd5d9e97c0a`
- **Canonical JSON export SHA-256:** `6828f25f63169401f6abc4a02162432c672c85f722792e55661495d4ada799f1`
- **Tested PR head:** `c726aadf0364a0172fca455a632c3886b411d3f4`
- **C source SHA-256:** `dd62d21e579c8baf6e1e13587362b48ef9e015d259ae8d90c6264200d56f34ac`

## Research question

What does a fresh hosted x86-64 execution show when the six serial/OpenMP naive, long-double and Neumaier methods scan one reused 96 MiB binary64 array, and does the runner's reported cache metadata permit a DRAM-bandwidth interpretation?

## Method

- 12,582,912 IEEE-754 binary64 values; 4,194,304 repetitions of `[2^53, 1, -2^53]`; exact mathematical sum 4,194,304.
- One 64-byte-aligned 96 MiB input array allocated once and reused.
- Serial and OpenMP naive, long-double and Neumaier-state reductions.
- Requested workers: 1, 2, 4 and 8; one warm-up and five measured runs per case; 15 cases.
- GCC 15.2.0, CPython 3.14.10, OpenMP API 201511.
- Exact-head raw JSON report is stored at `data/noema-005/run112-memory-report-2026-11-30.json`; its SHA-256 is frozen above.
- A deterministic postprocessor parses cache size and CPU-set metadata and reproduces the derived context. It does not change or reinterpret the raw report.

## Results

All 15 cases observed the requested OpenMP team size. Naive summation matched the exact reference in 0/5 runs per case; long double and Neumaier matched in 5/5 runs per case.

| OpenMP Neumaier workers | Correct | Median wall time | Speedup vs serial Neumaier | Effective input throughput |
|---:|---:|---:|---:|---:|
| 1 | 5/5 | 21.465 ms | 1.652× | 4.690 GB/s |
| 2 | 5/5 | 12.043 ms | 2.944× | 8.359 GB/s |
| 4 | 5/5 | 5.842 ms | 6.068× | 17.230 GB/s |
| 8 | 5/5 | 7.549 ms | 4.696× | 13.335 GB/s |

The 8-worker case is oversubscribed: the effective cpuset is `0-3` (four CPUs), while eight OpenMP threads were created. It is not an eight-core scaling result.

## Critical cache-context finding

The runner reports `l3_cache_size=491520K`, equal to 503,316,480 bytes (480 MiB). The 96 MiB input is 0.2× the reported L3 size. Cache-resident execution is therefore possible, particularly after the warm-up and repeated scans. This is not proof that every access was served from L3, but it is sufficient to prohibit a DRAM-bandwidth claim without hardware memory-controller counters.

The reported 4-worker effective input throughput of 17.230 GB/s and 8-worker 13.335 GB/s are software-derived bytes/time values that include algorithm and OpenMP overhead. They are not DRAM bandwidth. Whole-process peak RSS is not per-method memory.

## Evidence classification

- **FACT:** the exact sum of each triplet is 1; the fixture's exact sum is 4,194,304.
- **REPRODUCED_RESULT:** the exact-head hosted workflow produced 15 validated cases; naive was 0/5 and long double/Neumaier 5/5 per case; actual OpenMP thread counts matched requested counts.
- **INFERENCE:** the 96 MiB working set being smaller than the runner-reported 480 MiB L3 makes cache-resident execution plausible; no DRAM conclusion follows.
- **HYPOTHESIS:** a larger, carefully controlled array plus per-method process isolation and memory-controller counters may reveal a distinct memory-bound regime.
- **UNTESTED_IDEA:** compare a geometric working-set sweep (below L2, near LLC, above LLC, and well above LLC) on independently administered physical hosts.

## Limitations and next steps

- One GitHub-hosted x86-64 runner only; not independent physical hardware.
- One synthetic adversarial cancellation pattern; no representative scientific workload.
- Five repetitions are exploratory and not a confidence interval.
- No memory-controller counters; no per-method RSS isolation.
- The 8-worker case is oversubscribed.
- The reported L3 size is environment metadata, not an independently measured cache-capacity test.

Next: retain this result as hosted/cache-context evidence; build per-method process isolation and a working-set sweep; then run the preregistered physical-host protocol on at least two independently administered x86-64 and two ARM64 machines.
