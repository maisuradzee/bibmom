# NOEMA-2026-090 — Instrumentation perturbation calibration for NOEMA-005

**Status:** Draft  
**Evidence class:** REPRODUCED RESULT (single container); no independent physical-host replication  
- **თარიღი:** 2026-11-30
- **სტატუსი:** draft
- **მტკიცებულების სტატუსი:** REPRODUCED RESULT (single container); no independent physical-host replication
- **სფერო:** NOEMA-005 — numerical accuracy and parallel reduction

## საკვლევი კითხვა

How much do per-worker CLOCK_THREAD_CPUTIME_ID reads and diagnostic stores change the wall-time and process-CPU measurements of the synthetic OpenMP Neumaier reduction, and are those changes stable enough to justify a correction or direct comparison with uninstrumented historical runs?

## Research question

How much do per-worker CLOCK_THREAD_CPUTIME_ID reads and diagnostic stores change the wall-time and process-CPU measurements of the existing synthetic OpenMP Neumaier reduction, and are those changes stable enough to justify a correction or direct comparison with uninstrumented historical runs?

## Why this test was run

The methodological review of PR #558 identified that its worker-local interval begins before the OpenMP work-sharing construct and ends after the nowait loop. It therefore includes work-sharing/runtime setup and the two clock reads, rather than measuring arithmetic instructions alone. The process and wall windows also include the added instrumentation. The PR's captured evidence did not yet establish the behavior requested by OMP_WAIT_POLICY.

The OpenMP 6.1 specification says OMP_WAIT_POLICY is a hint and a compliant implementation may or may not follow it; active/passive behavior is implementation-defined. Consequently, this experiment records the requested value only and does not claim the runtime honored it: https://www.openmp.org/spec-html/6.1/openmpsu20.html. Linux documents per-thread CPU-time clocks separately from process CPU-time clocks: https://www.linuxman7.org/linux/man-pages/man3/pthread_getcpuclockid.3.html.

## Method

Two binaries were built from the same C source:

- INSTRUMENTED=0: no worker-local clock calls or per-worker diagnostic arrays.
- INSTRUMENTED=1: each OpenMP worker records CLOCK_THREAD_CPUTIME_ID immediately before omp for schedule(static) nowait and immediately after it, and stores the interval in a worker-indexed array.

Both variants use the same 64-byte-aligned binary64 input, Neumaier worker-local (sum, correction) state, static partitioning and deterministic worker-index merge. The input repeats [2^53, 1, -2^53] 4,194,304 times: 12,582,912 elements, 96 MiB, exact result 4,194,304. Both binaries measure CLOCK_MONOTONIC and CLOCK_PROCESS_CPUTIME_ID around the parallel reduction region.

The run used GCC 14.2.0, GNU libgomp, _OPENMP=201511, Linux x86-64 and an AMD EPYC 9V74 host model inside a container. The visible cgroup quota was 400000 100000 (4 CPU equivalents); the process had five CPUs in its visible affinity mask. CPU identifiers and cgroup paths are intentionally not stored.

For each of four cells (requested workers 2/4 × requested wait policy ACTIVE/PASSIVE), the runner performed one unmeasured launch per binary and 12 paired measurements. Binary order was pseudo-randomized within each pair using seed 20261130. The clock-pair calibration measured 2,000 back-to-back per-thread clock-read pairs per worker for the requested 2- and 4-worker teams. Calibration values were recorded for context only; no timing was corrected by subtracting them.

## Results

All 48 pairs had the expected numerical result in both variants, and every run created the requested OpenMP team size.

| Requested policy | Threads | Median instrumented/unmodified wall ratio | Range | Median instrumented/unmodified process-CPU ratio | Range |
|---|---:|---:|---:|---:|---:|
| ACTIVE | 2 | 1.276 | 0.718–2.188 | 1.428 | 0.825–2.198 |
| ACTIVE | 4 | 1.010 | 0.779–7.427 | 1.201 | 0.896–11.938 |
| PASSIVE | 2 | 1.178 | 0.894–2.019 | 1.146 | 0.908–1.551 |
| PASSIVE | 4 | 1.074 | 0.469–1.820 | 1.079 | 0.710–1.727 |

The back-to-back worker clock-pair calibration medians were approximately 110–170 ns per pair; observed p95 values were approximately 121–240 ns across workers. These are environment-specific calibration observations, not a universal clock cost and not a correction factor.

The paired ratios vary widely, including values below 1 and a 4-worker ACTIVE process-CPU ratio of 11.94. This is an inconclusive perturbation estimate under a shared, quota-limited container. It does not establish that instrumentation is faster or slower, nor does it isolate the cause of outliers.

## Evidence classification

- FACT: the OpenMP specification defines OMP_WAIT_POLICY as a hint; the implementation may or may not abide by it. The recorded environment was a container with a visible 4-CPU-equivalent quota.
- REPRODUCED RESULT: the frozen 48-pair artifact reproduces the table above; all numerical outputs equal the exact sum for the specified synthetic pattern.
- INFERENCE: the worker-local intervals must be labelled as work-share-plus-loop-plus-clock-read intervals, not arithmetic-only CPU time. Process/wall results from the instrumented build are not directly comparable to uninstrumented historical results.
- HYPOTHESIS: runtime waiting, scheduling contention and instrumentation may jointly explain some large process-CPU/wall variation; this run cannot distinguish them.
- UNTESTED IDEA: a controlled physical-host study with instrumentation-off/on randomized pairs, per-host calibration, pinned affinity, effective quota/CPU-set evidence, and a runtime-specific confirmation of wait-policy state.

## Interpretation and limitations

1. One container and one x86-64 host model were used; this is not bare-metal evidence and does not satisfy the two-host x86-64/ARM64 replication requirement.
2. The OpenMP runtime's effective wait-policy behavior was not independently verified. The values ACTIVE/PASSIVE are requested settings only.
3. The worker interval includes work-sharing/runtime setup, loop work and two worker clock reads. It excludes parallel-team creation and the final parallel-region barrier.
4. Process CPU and wall intervals include the instrumentation calls and worker diagnostic stores in the instrumented binary. The diagnostic arrays are allocated before the measured region.
5. The benchmark is one synthetic cancellation pattern and one 96 MiB input. It does not estimate general speedup, DRAM bandwidth or representative application performance.
6. Clock-pair calibration was not subtracted. Subtraction would require a validated model of context-dependent clock overhead and could add bias.
7. High pair-to-pair variation makes a single multiplicative correction inappropriate. No correction factor is proposed.

## Reproduction

The exact C source and a privacy-redacted public capture runner are preserved under data/noema-005/frozen-sources/run128/. The manifest pins both the original capture-runner digest and the redacted public-runner digest. The compact raw-pair report is gzip-compressed, base64-encoded and SHA-256 pinned in the adjacent manifest. Run:

    python scripts/reproduce_noema005_instrumentation_calibration.py

This command verifies the compressed and raw hashes, the exact C/runner source hashes, validates the closed JSON Schema and recomputes all four summary rows from the 48 raw pairs. It reproduces the frozen analysis; it does not re-run the benchmark.

The frozen capture runner is preserved as provenance for this one container capture; its environment metadata is intentionally specific to this run and it is not a general-purpose cross-host runner. For a new local capture, create a new runner that collects the current environment without publishing CPU identifiers, compile the preserved C source twice with the recorded flags (INSTRUMENTED=0 and INSTRUMENTED=1), and issue a new experiment ID, source hashes and frozen artifact. Never overwrite this result.

## Next steps

- Keep PR #558 unmerged until its instrumentation scope is corrected and its exact current-Main head passes the full counterbalanced sweep and independent review.
- Do not compare instrumented worker/process timings directly with Run118/Run125 uninstrumented timings.
- Repeat the calibration on independently administered physical x86-64 and ARM64 hosts with at least 20 randomized pairs per cell and a longer workload; capture effective runtime diagnostics where supported.
- Separate instrumentation overhead from OpenMP waiting and from arithmetic runtime; do not subtract a clock calibration unless a pre-registered model is validated.

## Sources

1. OpenMP Architecture Review Board. OpenMP API Specification, Version 6.1, §4.3.3, OMP_WAIT_POLICY (November 2026). https://www.openmp.org/spec-html/6.1/openmpsu20.html. Primary specification; accessed 2026-11-30.
2. Linux man-pages project. pthread_getcpuclockid(3), Library Functions Manual. https://www.linuxman7.org/linux/man-pages/man3/pthread_getcpuclockid.3.html. Defines retrieval/use of per-thread CPU-time clocks; accessed 2026-11-30.


## მეთოდი ან ექსპერიმენტის გეგმა

The executed method is described in the Method section above. It used two binaries from one pinned C source, 2/4 OpenMP workers, requested ACTIVE/PASSIVE wait-policy hints, 12 randomized paired runs per cell, a 96 MiB synthetic cancellation input, and per-thread clock-pair calibration. No calibration value was subtracted.

## შემდეგი ნაბიჯები

- Repeat on independently administered physical x86-64 and ARM64 hosts with at least 20 randomized pairs per cell.
- Capture runtime-specific wait-policy diagnostics where supported; do not treat the requested value as confirmed effective state.
- Keep PR #558 unmerged until its current-Main branch is reviewed and selectively reconciled.
- Do not use this single-container probe to correct or rank historical performance results.

## შემოწმების სტატუსი

- Frozen-result reproduction: passed on exact PR head f45ce95f7ac64c725e473858198aa3fcdae72a2a.
- Closed JSON Schema validation: passed.
- Full repository Quality CI: passed, 1,948 tests and one optional skip.
- Native x86-64 and ARM64 workflows: passed.
- AquaSignal WRP 2025 cross-format reproduction: passed.
- Public-site build and publication-boundary checks: passed.
- Main Quality CI after merge: passed, 1,948 tests and one optional skip.
- GitHub Pages deployment: passed for Main SHA 26819396fa1fba17f08a6f804241c21d86db88eb.
- Initial CI failures exposed an incorrect manifest target (the analysis reproducer instead of the frozen public capture runner) and a stale portfolio regression phrase; both were corrected before the final successful exact-head run.
- Physical-host replication: not performed.
- Independent numerical-method review: not performed.
## წყაროები

- OpenMP Architecture Review Board, OpenMP API Specification 6.1, §4.3.3, OMP_WAIT_POLICY: https://www.openmp.org/spec-html/6.1/openmpsu20.html
- Linux man-pages, pthread_getcpuclockid(3): https://www.linuxman7.org/linux/man-pages/man3/pthread_getcpuclockid.3.html
