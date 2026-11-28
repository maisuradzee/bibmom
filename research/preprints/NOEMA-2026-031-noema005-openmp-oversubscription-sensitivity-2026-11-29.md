# NOEMA-2026-031 — NOEMA-005: native OpenMP oversubscription sensitivity

- **ID:** NOEMA-2026-031
- **Status:** preliminary
- **Date:** 2026-11-29
- **Research stream:** NOEMA-005
- **Evidence status:** FACT (environment metadata), REPRODUCED RESULT (one frozen native run with repeated samples), INFERENCE, HYPOTHESIS, UNTESTED IDEA

## Research question

When a managed Linux container is limited to four CPU-equivalents, does requesting eight native OpenMP workers improve or degrade the accuracy/performance trade-off of naive partial reduction and worker-local Neumaier reduction on deterministic cancellation fixtures?

## Human benefit and priority

Scientific and engineering pipelines can silently lose low-order information during parallel summation. A worker count that exceeds the effective CPU quota may add scheduling and synchronization overhead without improving throughput. The potential benefit is more reliable and resource-aware numerical pipelines; no application-level or population impact is measured here.

## FACT — execution environment and protocol

- x86-64 Linux container; GCC 14.2.0; OpenMP macro 201511; -std=c11 -O2 -fopenmp -Wall -Wextra -Werror.
- Five CPUs were visible, the effective cpuset contained five CPUs, and cgroup cpu.max was 400000 100000, equivalent to a four-core quota.
- Virtualization was detected; bare-metal status was not verified. Host name and exact CPU identifiers were not persisted.
- Two deterministic binary64 cancellation layouts were generated on the fly, each with 750,000 values and exact mathematical sum 250,000.
- Cases: serial naive, serial Neumaier, OpenMP naive partials and OpenMP worker-local Neumaier state; requested workers 1, 2, 4 and 8 for the OpenMP methods.
- Two warmups and 20 measured repetitions per case; 20 cases and 400 measured runs total.
- The run observed the requested 1/2/4/8 OpenMP thread counts, including eight actual threads while the cgroup quota remained four CPU-equivalents.
- Wall time used CLOCK_MONOTONIC; process CPU used CLOCK_PROCESS_CPUTIME_ID; OpenMP worker CPU time summed CLOCK_THREAD_CPUTIME_ID for each worker. Serial values in the worker-sum field are process-clock proxies and must not be compared directly with OpenMP worker sums.

## REPRODUCED RESULT — frozen run

- Serial naive returned the exact integer reference in **0/40** runs (two layouts × 20 repetitions); OpenMP naive partials returned it in **0/160** runs (two layouts × four worker counts × 20 repetitions).
- Serial Neumaier returned the exact integer reference in **40/40** runs; OpenMP worker-local Neumaier state returned it in **160/160** runs.
- In this run, eight-worker median wall time was slower than four-worker median wall time for both algorithms and both layouts:

| Layout | Method | 8-worker / 4-worker median wall time | 4-worker speedup vs matching serial | 8-worker speedup vs matching serial |
|---|---|---:|---:|---:|
| Triplet order | Naive partials | 1.309x | 3.101x | 2.370x |
| Triplet order | Neumaier state | 1.218x | 2.066x | 1.696x |
| Grouped cancellation | Naive partials | 2.084x | 2.704x | 1.297x |
| Grouped cancellation | Neumaier state | 2.099x | 3.321x | 1.582x |

- Process-wide peak RSS was 896 KiB and matched GNU time. Values were generated on the fly; this is not a resident-array memory-bandwidth benchmark.
- The compressed raw report, C source, runner, input hashes and manifest are frozen and checked by the verifier.

## INFERENCE

For this container and these fixtures, requesting eight workers under a four-core quota reduced median throughput relative to four workers. The result is consistent with oversubscription overhead, but this single managed-container run does not isolate scheduler, frequency, virtualisation or runtime effects. It does not establish a universal optimal worker count.

The exactness result demonstrates the importance of retaining both the sum and correction in the Neumaier worker state for these adversarial fixtures. It does not prove that Neumaier is exact for arbitrary input or merge order.

## HYPOTHESIS

A quota-aware worker policy that caps workers near effective CPU capacity will often improve throughput for CPU-bound compensated reductions, while application-specific benchmarking remains necessary.

## UNTESTED IDEA

Compare quota-aware worker selection, Pairwise, Binned and exact/superaccumulator algorithms on resident arrays and representative scientific datasets, then independently repeat on bare-metal x86-64 and physical ARM64.

## Method and reproducibility

- C source: scripts/noema005_run70_openmp_oversubscription.c.
- Runner: scripts/run_noema005_run70_openmp_oversubscription.sh.
- Exact command: --repeat-count 250000 --workers 1,2,4,8 --warmups 2 --repetitions 20, with OMP_DYNAMIC=FALSE.
- Frozen report: data/noema-005/raw/run70-openmp-raw-2026-11-29.json.gz.
- Manifest and JSON Schemas: data/noema-005/run70-openmp-manifest-2026-11-29.json, run70-openmp-manifest.schema.json, run70-openmp-raw.schema.json.
- Reproduce the frozen result check: python scripts/verify_noema005_run70_openmp_oversubscription.py --check.
- Safe rerun: bash scripts/run_noema005_run70_openmp_oversubscription.sh. Its default output is run70-openmp-rerun.json.gz and does not overwrite the frozen raw artifact; optional arguments select a different output gzip and GNU time file.
- Dedicated tests: python -m unittest discover -s tests -p 'test_noema005_run70_openmp_oversubscription.py' -v.

## Limitations

- One managed Linux x86-64 container only; no bare-metal or independent physical-host replication.
- Four-core cgroup quota; eight workers are an oversubscription condition specific to this environment.
- No CPU pinning, NUMA control, frequency control or hardware performance counters.
- Only two synthetic cancellation layouts and naive/Neumaier methods; Pairwise, Binned, long double and exact accumulators were not measured.
- Generated-on-the-fly inputs; no resident-array or DRAM bandwidth result.
- RSS is one process-wide high-water mark, not per-method memory.
- Twenty repetitions provide descriptive medians, not a portable performance guarantee.

## Innovation and safety

The result supports a prototype policy that records both effective CPU quota and actual OpenMP worker count before interpreting speedup. A production implementation should not blindly set workers to the visible CPU count. The policy must be benchmarked against the actual cgroup quota, affinity, runtime and workload. The current production reduction remains unchanged; this experiment is isolated and reversible.

## Sources

1. Nicholas J. Higham, “The Accuracy of Floating Point Summation,” SIAM Journal on Scientific Computing, 14(4), 783–799 (1993), https://doi.org/10.1137/0914050.
2. Takeshi Ogita, Siegfried M. Rump and Shin'ichi Oishi, “Accurate Sum and Dot Product,” SIAM Journal on Scientific Computing, 26(6), 1955–1988 (2005), https://doi.org/10.1137/030601818.
3. OpenMP Architecture Review Board, OpenMP API Specification 4.5, https://www.openmp.org/wp-content/uploads/openmp-4.5.pdf.

## Next steps

1. Run a resident-array benchmark with explicit allocation, memory bandwidth and per-method RSS.
2. Compare Pairwise, Binned and exact/superaccumulator methods.
3. Repeat on bare-metal x86-64 and physical ARM64 with affinity and frequency metadata.
4. Obtain an independent reproduction before any production algorithm change.
