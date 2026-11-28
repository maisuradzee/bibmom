# NOEMA-2026-032 — Resident-array accuracy and scaling for OpenMP reduction

- **Status:** Preliminary
- **Date:** 2026-11-29
- **Stream:** NOEMA-005
- **Evidence:** one frozen, reproducible managed-KVM experiment; no independent-host replication
- **Question:** how do naive and Neumaier summation compare on the same 96 MiB resident binary64 array under a four-CPU cgroup quota?

## Evidence labels

- **FACT:** the environment reported x86-64, KVM, AMD EPYC 9V74 80-Core Processor, GCC 14.2.0, five affinity CPUs (0–4), and \`cpu.max=400000 100000\` (four-CPU quota).
- **FACT:** the input has 12,582,912 binary64 elements (96 MiB). Each four-value block sums exactly to 2; the total reference is 6,291,456.
- **REPRODUCED RESULT:** 200 measured runs, 20 configurations, two layouts, four methods and ten measured repetitions after two warmups. The verifier checks raw compressed/uncompressed hashes, source/runner hashes, input-spec digest, JSON Schemas, configuration matrix, actual thread counts, per-thread IDs/timing, exactness flags and derived medians.
- **INFERENCE:** naive summation returned the exact reference in 0/100 runs; serial and worker-local full-state Neumaier returned it in 100/100 runs. This supports retaining both \`sum\` and \`correction\` during worker-local reduction and merge for these cancellation fixtures.
- **INFERENCE:** Neumaier eight-worker medians were close to four-worker medians (8/4 ratios 1.018 and 0.985 across the two layouts); this is a single KVM observation, not a general worker-count rule.
- **HYPOTHESIS:** under a four-CPU quota, worker counts above four are unlikely to provide reliable benefit for this memory-resident scan.
- **UNTESTED IDEA:** compare Pairwise, Binned and exact/superaccumulator methods on physical x86-64 and ARM64 hosts with DRAM counters.

## Method

A 96 MiB array was allocated once at 64-byte alignment and reused for all methods. Layout A repeats \`[1e16, 1, -1e16, 1]\`; layout B repeats \`[1e16, 1, 1, -1e16]\`. Methods were serial naive, serial Neumaier, OpenMP naive partials and OpenMP worker-local full-state Neumaier. Parallel runs requested 1/2/4/8 workers; actual teams and native thread IDs were recorded. Timing separated monotonic wall time, process CPU time and per-worker thread CPU time. Peak RSS is process-wide \`ru_maxrss\`, not DRAM traffic.

## Results

Medians of ten measured repetitions; milliseconds rounded to three decimals.

| Layout | Method | Workers | Median wall ms | Exact runs |
|---|---|---:|---:|---:|
| Interleaved | Serial naive | 1 | 10.539 | 0/10 |
| Interleaved | Serial Neumaier | 1 | 13.121 | 10/10 |
| Interleaved | OpenMP naive | 1 | 10.673 | 0/10 |
| Interleaved | OpenMP naive | 2 | 5.651 | 0/10 |
| Interleaved | OpenMP naive | 4 | 2.987 | 0/10 |
| Interleaved | OpenMP naive | 8 | 2.961 | 0/10 |
| Interleaved | OpenMP Neumaier full-state | 1 | 13.385 | 10/10 |
| Interleaved | OpenMP Neumaier full-state | 2 | 9.191 | 10/10 |
| Interleaved | OpenMP Neumaier full-state | 4 | 4.995 | 10/10 |
| Interleaved | OpenMP Neumaier full-state | 8 | 5.084 | 10/10 |
| Grouped | Serial naive | 1 | 10.705 | 0/10 |
| Grouped | Serial Neumaier | 1 | 14.069 | 10/10 |
| Grouped | OpenMP naive | 1 | 10.866 | 0/10 |
| Grouped | OpenMP naive | 2 | 5.479 | 0/10 |
| Grouped | OpenMP naive | 4 | 2.898 | 0/10 |
| Grouped | OpenMP naive | 8 | 2.901 | 0/10 |
| Grouped | OpenMP Neumaier full-state | 1 | 14.078 | 10/10 |
| Grouped | OpenMP Neumaier full-state | 2 | 7.383 | 10/10 |
| Grouped | OpenMP Neumaier full-state | 4 | 5.373 | 10/10 |
| Grouped | OpenMP Neumaier full-state | 8 | 5.294 | 10/10 |

All 100 naive runs were inexact; all 100 Neumaier runs matched the exact fixture reference. Peak process RSS was 99,072 KiB. Four-worker Neumaier was 2.627× and 2.618× faster than serial Neumaier for the two layouts; eight-worker Neumaier was 2.581× and 2.657× faster. No DRAM counter was available.

## Provenance

- C source: \`scripts/noema005_run71_resident_array.c\`
- Runner: \`scripts/run_noema005_run71_resident_array.py\`
- Raw report: \`data/noema-005/raw/run71-resident-array-raw-2026-11-29.json.gz\`
- Manifest: \`data/noema-005/run71-resident-array-manifest-2026-11-29.json\`
- Verifier: \`scripts/verify_noema005_run71_resident_array.py\`
- Tests: \`tests/test_noema005_run71_resident_array.py\`
- Compressed raw SHA-256: \`f9848fcb0c0bda1782075428dc7c0a536536e4f0bc476cf85e4577ed1995c777\` (8,082 bytes)
- Uncompressed JSON SHA-256: \`42ac9240c6510379c95a9c96782dd0476bbf54a489e21fe68314bb610450207a\` (108,764 bytes)
- Source SHA-256: \`bc3750633de3fd186d3cd3dedb5e3b97037d91bd5b05180349c5bd71fff32d29\`
- Runner SHA-256: \`6236710254f7ca4c50d4df159b26b7cb74c19821188968d5173eb3ebd558338a\`
- Input-spec SHA-256: \`b62a31fb0e443d0a24d31376d5096174d1428981f6ca763eb4626e267843bb6c\`

## Limitations

One managed KVM host; no bare-metal x86-64 or physical ARM64 replication; one four-CPU cgroup quota; shared-host timing noise; two synthetic cancellation layouts; ten measured repetitions; no confidence interval; no hardware performance counters or NUMA/frequency controls; peak RSS is not per-thread memory or DRAM bandwidth. No production reduction behavior changed.

## References

- Higham, N. J. (1993). The accuracy of floating point summation. *SIAM Journal on Scientific Computing*, 14(4), 783–799. https://doi.org/10.1137/0914050.
- Ogita, T., Rump, S. M., & Oishi, S. (2005). Accurate sum and dot product. *SIAM Journal on Scientific Computing*, 26(6), 1955–1988. https://doi.org/10.1137/030601818.
- OpenMP Architecture Review Board. OpenMP API Specification 4.5 (2015). https://www.openmp.org/wp-content/uploads/openmp-4.5.pdf

## Next step

Repeat on independently administered bare-metal x86-64 and physical ARM64 hosts; add Pairwise, Binned and exact/superaccumulator implementations; record RSS, native memory and DRAM counters; obtain independent reproduction before any production algorithm change.


## Run 72 derived scaling audit — eight workers versus four (2026-11-29)

**REPRODUCED RESULT:** a deterministic re-analysis of the frozen Run 71 manifest compares the median wall time at eight workers with the median at four workers for both OpenMP methods and both cancellation layouts. No new benchmark run was performed.

| Layout | Method | 4-worker median (ns) | 8-worker median (ns) | 8/4 ratio |
|---|---|---:|---:|---:|
| Interleaved cancellation | OpenMP naive | 2,987,210 | 2,960,600 | 0.991092 |
| Interleaved cancellation | OpenMP Neumaier full-state | 4,994,772 | 5,083,946 | 1.017853 |
| Grouped cancellation | OpenMP naive | 2,898,261 | 2,900,511 | 1.000776 |
| Grouped cancellation | OpenMP Neumaier full-state | 5,373,064 | 5,294,421 | 0.985363 |

**INFERENCE:** the direction is mixed: two comparisons have a lower eight-worker median and two have a higher eight-worker median. This single managed KVM host therefore does not support a general eight-worker advantage or a portable worker-count policy. The small differences are descriptive only; ten repetitions per configuration and no confidence intervals do not establish statistical significance.

The derived JSON is produced by scripts/analyze_noema005_run71_scaling.py after the original raw artifact, source, runner, input specification, manifest and schemas pass the existing Run 71 verifier. The derived output and its schema are frozen separately. No production reduction code or default worker policy changed.

**NEXT:** physical x86-64 and ARM64 runs, Pairwise/Binned/Exact alternatives, memory/DRAM counters, at least 20 repetitions per configuration and independent-host reproduction.
