# NOEMA-2026-005 — ARM64 experiment-002 extended repetition protocol

- **თარიღი:** 2026-11-29
- **სტატუსი:** draft
- **ID:** NOEMA-2026-005-REAL-THREADS-002 / 30-repeat extension
- **Batch evidence:** GitHub Actions workflow runs #64 and #65

- **Study:** NOEMA-2026-005 (continuation; no new research stream)
- **Experiment:** NOEMA-2026-005-REAL-THREADS-002
- **Batch:** workflow runs #64 and #65 (completed)
- **Snapshot:** 2026-11-29
- **Status:** executed on hosted ARM64; both workflow runs completed successfully. Their sanitized artifacts were downloaded and independently checked; the frozen repository manifest is being prepared separately.

## საკვლევი კითხვა

Does the accuracy and CPU-concurrency evidence from earlier hosted ARM64 batches remain stable when each threaded configuration is measured 30 times instead of three?

## Research question

Do the accuracy and CPU-concurrency observations from the three earlier hosted ARM64 batches remain stable when each threaded configuration is measured 30 times rather than three times?

## Why extend the repetition count

Run51, Run52 and Run58 used the same deterministic cancellation inputs and four runner/runtime cells, but only three measured repetitions per configuration. The accuracy totals reproduced; timing medians varied between batches, including two macOS cells above 1.0 in Run52 that returned below 1.0 in Run58. Thirty repetitions provide a more informative within-cell timing distribution and permit robust dispersion summaries. They do not replace independent bare-metal replication.

## მეთოდი ან ექსპერიმენტის გეგმა

The workflow uses four hosted ARM64 cells (Ubuntu/macOS × GIL-enabled/free-threaded), two deterministic cancellation layouts, four methods, workers 1/2/4/8, contiguous and round-robin partitioning, one warm-up and 30 measured repetitions. Each cell contains 64 threaded configurations and six serial baselines. Exact-reference accuracy and distinct native-thread identity are hard acceptance checks; no speedup threshold is imposed.

## Fixed workload and matrix

- Runner/runtime cells: Ubuntu 24.04 ARM64 and macOS 15 ARM64, each with GIL-enabled CPython 3.14.10 and free-threaded CPython 3.14.10t.
- Two deterministic binary64 input layouts: `triplet_order` and `grouped_cancellation`.
- Repeat count: 65,536 triplets; 196,608 values per layout.
- Methods: naive scalar partials, Neumaier scalar partials, Neumaier `(sum, compensation)` state merge, and worker-local `math.fsum` scalar partials.
- Workers: 1, 2, 4, 8.
- Partitioning: contiguous and round-robin.
- Warm-ups: one; measured repetitions: **30**.
- No random input and no random seed.
- Reference: exact rational sum of the input binary64 values, rounded once to binary64.
- Wall time: `time.perf_counter_ns`; process CPU time: `time.process_time_ns`.
- Memory: `tracemalloc` peak delta only; it is not RSS or a complete native-allocation measure.

## Measurement volume per completed batch

- 64 threaded configurations per runner/runtime cell.
- 30 measured repetitions per configuration: **1,920 threaded measurements per cell**.
- Four cells: **256 configurations and 7,680 measured threaded runs**.
- Six serial baselines per cell (two layouts × three serial methods), 30 repetitions: 180 serial measurements per cell, 720 across four cells.
- Neumaier-state exact-reference acceptance: 16 configurations per cell × 30 repetitions = **480/480 per cell**, or **1,920/1,920 across all four cells**.

Both completed workflow runs produced these counts in every runner/runtime cell.

## Acceptance rules

1. All four jobs must verify ARM64, CPython and the requested GIL state at runtime.
2. Every report must contain the complete 64-configuration matrix and 30 measured repetitions per case.
3. Every measured run must prove distinct native thread IDs for its requested worker count; raw IDs are removed before public artifact upload.
4. Every Neumaier compensation-state run must equal the correctly rounded exact reference.
5. All raw wall-time and process-CPU sample arrays must be retained in the sanitized artifacts so medians and dispersion can be independently recomputed.
6. No wall-time speedup threshold is imposed. A process-CPU/wall ratio above one is not a wall-time speedup.
7. The four public artifact ZIP digests and sanitized report SHA-256/byte counts must be recorded before a frozen aggregate is added to the repository.

## წყაროები

- CPython free-threading design: https://peps.python.org/pep-0703/
- Python 3.14 free-threading documentation: https://docs.python.org/3.14/howto/free-threading-python.html
- GitHub-hosted runner architecture documentation: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- Floating-point summation accuracy (Higham, 1993): https://doi.org/10.1137/0914050

## შემდეგი ნაბიჯები

1. Freeze the eight sanitized reports and GitHub artifact digests in a manifest.
2. Add an independent reproducer for report hashes, matrix counts, exact-reference totals, medians and dispersion.
3. Compare workflow runs #64 and #65 without pooling unlike runner/runtime cells.
4. Request bare-metal x86-64/ARM64 replication; do not claim general speedup from hosted runners.

## შემოწმების სტატუსი

Workflow runs #64 and #65 each completed all four ARM64 runner/runtime jobs successfully. Every report contains 64 threaded configurations, 30 repetitions per case, six serial baselines, native-thread identity checks and exact-reference validation. The four ZIP digests in each run were independently recomputed from downloaded bytes. Run #64 and #65 raw reports are being frozen with a separate reproduction script; this does not establish bare-metal or external replication.

## Evidence classification and limitations

- **FACT:** the workflow definition specifies four ARM64 runner/runtime cells and the fixed deterministic matrix.
- **REPRODUCED RESULT:** in each of workflow runs #64 and #65, the Neumaier `(sum, compensation)` state merge matched the correctly rounded exact reference in 1,920/1,920 threaded runs (480/480 per cell). Naive scalar partials were 0/1,920; scalar Neumaier and worker-local `math.fsum` partials were each 1,680/1,920.
- **INFERENCE:** a 30-repetition distribution is more informative about within-run timing variability than three repetitions, but it does not establish between-host or between-day generality.
- **HYPOTHESIS:** the Neumaier compensation-state merge will continue to match the exact reference for this constructed input family.
- **UNTESTED IDEA:** compare native C/OpenMP and binned/superaccumulator methods on the same controlled bare-metal ARM64 host.

Hosted runners are not user-controlled bare metal. The synthetic cancellation workload does not represent all production data distributions. Runner CPU quotas, thermal/frequency state, virtualization and shared-host contention remain potential confounders. No cache/DRAM hardware counters are collected. External independent replication is still required.
