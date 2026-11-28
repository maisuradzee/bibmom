# NOEMA-2026-026 — Run 66 native OpenMP compensated-reduction and thread-clock reproduction

- **Date:** 2026-11-28
- **Status:** Preliminary; reproducible synthetic computational record
- **Stream:** NOEMA-2026-005
- **Research question:** Does merging each worker's complete Neumaier accumulator state preserve an exact synthetic cancellation sum across real OpenMP worker threads, and what runtime evidence is available in the current constrained execution environment?

## Evidence classification

- **FACT:** The test uses IEEE binary64 values with a 53-bit significand. The integer reference value 250,000 is exactly representable in binary64.
- **REPRODUCED_RESULT:** 16 configurations, two input layouts, four method classes, worker counts 1/2/4 and 20 measured repetitions per configuration produced 320 measured runs. OpenMP Neumaier state merging returned the exact reference in 120/120 OpenMP runs; naive partial sums returned it in 0/120.
- **REPRODUCED_RESULT:** The runtime observed the requested 1, 2 and 4 OpenMP threads in every case. The four-thread Neumaier median speedup over the matching serial Neumaier baseline was 2.018x for triplet order and 1.689x for grouped cancellation in this run.
- **INFERENCE:** The correction term must be preserved when partial states are merged; summing only scalar partial sums loses information on these cancellation fixtures.
- **HYPOTHESIS:** Carrying the complete compensated state will remain more accurate than scalar partial merging across broader application distributions; this has not been tested here.
- **UNTESTED IDEA:** Compare Pairwise, Binned and exact/superaccumulator reductions under the same native-thread, input-hash and timing protocol.

## Method

The C/OpenMP harness generates values on the fly, so the input array is not resident in memory:

1. **Triplet order:** repeat [+2^53, +1, -2^53] 250,000 times.
2. **Grouped cancellation:** 250,000 positive 2^53 values, then 250,000 ones, then 250,000 negative 2^53 values.

Each layout contains 750,000 binary64 values and has exact mathematical sum 250,000. The benchmark compares serial naive summation, serial Neumaier summation, OpenMP naive scalar partials and OpenMP Neumaier (sum, correction) partial states. The OpenMP merge incorporates both each worker's sum and correction using Neumaier addition.

Compiler: GCC 14.2.0, flags -std=c11 -O2 -fopenmp -Wall -Wextra -Werror. Two warmups and 20 measured repetitions were used for each case. Wall time uses CLOCK_MONOTONIC; process CPU time uses CLOCK_PROCESS_CPUTIME_ID; per-thread CPU time uses CLOCK_THREAD_CPUTIME_ID inside each OpenMP region. Peak RSS was cross-checked using C getrusage and /usr/bin/time -v.

## Results

| Layout | Workers | Neumaier exact runs | Median wall speedup vs serial Neumaier |
|---|---:|---:|---:|
| Triplet order | 1 | 20/20 | 0.989x |
| Triplet order | 2 | 20/20 | 1.014x |
| Triplet order | 4 | 20/20 | 2.018x |
| Grouped cancellation | 1 | 20/20 | 0.874x |
| Grouped cancellation | 2 | 20/20 | 0.899x |
| Grouped cancellation | 4 | 20/20 | 1.689x |

Naive OpenMP scalar partial sums returned the exact result in 0/120 runs. The full Neumaier state returned it in 120/120 runs. This is a result for these two deliberately adversarial synthetic inputs, not a general proof for arbitrary data.

The 4-worker thread-CPU/wall median ratio was approximately 3.99, consistent with the four-core cgroup quota. The managed Linux container exposed five CPUs, had a four-core quota and a hypervisor flag; bare-metal execution was not verified. Process-wide peak RSS was 896 KiB, independently matching GNU time. The input values were generated on the fly, so this is not a resident-array or memory-bandwidth benchmark.

Two serial process-clock samples and one OpenMP process-clock sample exceeded the quota-plus-0.25 outlier threshold; all raw samples are retained. No OpenMP per-thread CPU-clock sample exceeded that threshold. Medians are descriptive only; this single environment does not establish a general speedup.

## Reproduction and provenance

- C source: scripts/noema005_run66_openmp.c
- Runner: scripts/run_noema005_run66_openmp.sh
- Raw JSON schema: data/noema-005/run66-openmp-raw.schema.json
- Compressed raw samples: data/noema-005/run66-openmp-raw-2026-11-28.json.gz.b64
- Manifest: data/noema-005/run66-openmp-manifest-2026-11-28.json
- Verifier: scripts/verify_noema005_run66_bundle.py
- Tests: tests/test_noema005_run66_bundle.py

The verifier checks raw/gzip/base64 SHA-256, source and runner hashes, generated-input hashes, schema, 16-case matrix, 320 sample counts, medians, matching-serial speedups, thread counts, accuracy counts and RSS cross-check.

## Limitations

- One managed Linux x86-64 virtualized container only; no bare-metal x86-64 or physical ARM64 replication was performed.
- No CPU pinning, NUMA control, frequency control, hardware DRAM counters or representative application dataset was available.
- Only naive and Neumaier methods were measured; Pairwise, long double, Binned and exact/superaccumulator algorithms remain untested in this run.
- Peak RSS is a process-wide high-water mark, not per-method memory usage. The generated-on-the-fly fixture has no resident input array.
- The synthetic cancellation patterns are deliberately adversarial and do not represent a general scientific workload.
- Raw timing outliers remain in the frozen data; no performance claim should be generalized from these medians.
- Independent numerical-method review and physical-device replication remain outstanding.

## Sources

1. Nicholas J. Higham, “The Accuracy of Floating Point Summation,” SIAM Journal on Scientific Computing, 14(4), 783–799 (1993), https://doi.org/10.1137/0914050.
2. Takeshi Ogita, Siegfried M. Rump and Shin'ichi Oishi, “Accurate Sum and Dot Product,” SIAM Journal on Scientific Computing, 26(6), 1955–1988 (2005), https://doi.org/10.1137/030601818.
