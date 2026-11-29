# NOEMA-2026-060 — NOEMA-005: five 30-repeat ARM64 real-thread batches

- **ID:** NOEMA-2026-060
- **Date:** 2026-11-29
- **Status:** preliminary
- **Research stream:** NOEMA-2026-005
- **Experiment:** NOEMA-2026-005-REAL-THREADS-002
- **Evidence labels:** FACT / REPRODUCED RESULT / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

Does the Neumaier compensation-state merge preserve correctly rounded results under actual native CPU threads on hosted ARM64 CPython builds, and do speedup observations remain stable across repeated hosted-run batches?

## Human benefit

Reliable parallel reductions matter in scientific, engineering and data-analysis workloads. A result that is fast but numerically wrong can corrupt downstream models; an accurate method that is slower must also be reported honestly so users can choose it deliberately.

## Method

Five successful GitHub Actions workflow runs (#64, #65, #66, #74 and #76) each executed four hosted ARM64 cells:

- Ubuntu 24.04 ARM64 and macOS 15 ARM64;
- GIL-enabled CPython 3.14.10 and free-threaded CPython 3.14.10t;
- two deterministic binary64 cancellation layouts;
- naive scalar partials, scalar Neumaier, Neumaier (sum, compensation) state merge, and worker-local math.fsum partials;
- workers 1, 2, 4 and 8;
- contiguous and round-robin partitioning;
- one warm-up and 30 measured repetitions per configuration.

Each cell contains 64 threaded configurations (1,920 threaded measurements) and six serial baselines (180 serial measurements). Across five batches this gives 38,400 threaded measurements and 3,600 serial baseline measurements. The exact reference is the rational sum of the input binary64 values rounded once to binary64. Wall time uses perf_counter_ns; process CPU time uses process_time_ns; memory is tracemalloc peak delta only.

Twenty public artifact ZIPs were downloaded and checked. Their byte counts and SHA-256 digests matched GitHub artifact metadata; the sanitized JSON report byte counts and SHA-256 digests were also computed. The manifest links each artifact and records its 2026-12-29 expiry.

## Results

| Measure | Result across five batches |
|---|---:|
| Threaded measurements | 38,400 |
| Serial baseline measurements | 3,600 |
| Neumaier state exact-reference matches | 9,600 / 9,600 (100%) |
| Naive scalar partials exact | 0 / 9,600 |
| Scalar Neumaier exact | 8,400 / 9,600 (87.5%) |
| Worker-local math.fsum partials exact | 8,400 / 9,600 (87.5%) |
| Neumaier-state configuration medians above 1.0 | 25 / 320 |
| Free-threaded CPU/wall ratio above 1.05 | 3,497 / 4,800 |
| GIL-enabled CPU/wall ratio above 1.05 | 5 / 4,800 |

Median wall-time speedup for the Neumaier-state method varied by runner/runtime cell:

| Cell | Run64 | Run65 | Run66 | Run74 | Run76 |
|---|---:|---:|---:|---:|---:|
| macOS ARM64, free-threaded | 1.085 | 0.890 | 0.888 | 0.698 | 0.825 |
| macOS ARM64, GIL-enabled | 0.851 | 0.788 | 0.753 | 0.739 | 0.739 |
| Ubuntu ARM64, free-threaded | 0.667 | 0.655 | 0.625 | 0.635 | 0.689 |
| Ubuntu ARM64, GIL-enabled | 0.748 | 0.781 | 0.749 | 0.740 | 0.745 |

Nineteen of twenty run/cell medians were below 1.0. Only 25 of 320 individual configuration medians exceeded 1.0. The five hosted batches do not support a general wall-time speedup claim. The free-threaded cells show process CPU/wall ratios above 1.05 in 3,497 of 4,800 Neumaier-state repetitions, consistent with concurrent CPU use for this workload, but CPU concurrency is not the same as lower wall time.

Median traced Python allocation peak was 25,375 bytes in GIL-enabled cells and 287,315 bytes in free-threaded cells (11.323×). This is tracemalloc peak, not process RSS or total native memory; no causal explanation is asserted.

## Evidence classification

- **FACT:** five successful benchmark workflows completed all four hosted ARM64 cells; each report contains 64 configurations and 30 repetitions per configuration.
- **REPRODUCED RESULT:** the Neumaier (sum, compensation) state merge matched the exact rational reference in 9,600/9,600 runs. The scalar partial methods did not.
- **INFERENCE:** preserving compensation state across partition merges is important for exactness on this cancellation-heavy input family. The speedup results are unstable and mostly below 1.0.
- **HYPOTHESIS:** the exactness advantage will persist for other cancellation-heavy workloads, but this requires new input families and independent implementation.
- **UNTESTED IDEA:** compare pairwise, binned/superaccumulator and native OpenMP implementations on controlled bare-metal ARM64 with cache/DRAM hardware counters.

## Limitations and exclusions

- The workload is synthetic and deterministic; it does not represent every production numerical distribution.
- GitHub-hosted runners are not bare metal. CPU quota, host contention, thermal/frequency state and host variation remain confounders.
- Process CPU/wall above one is not a wall-time speedup.
- tracemalloc does not measure RSS or all native allocations.
- No cache/DRAM hardware counters were collected.
- Run64's benchmark workflow succeeded, but Quality CI on that earlier head failed because the protocol draft lacked required metadata. The draft was corrected; Quality CI passed on runs65 and66.
- Run74 was produced on the superseded PR #447 branch based on an earlier Main. Its benchmark source, protocol and input were unchanged; its four-cell benchmark and Quality CI passed. Its exact head SHA is retained in the manifest.
- Run75 is excluded because report validation failed after the workflow passed an expected-repetition CLI argument to an older validator interface. The validator and tests were corrected, and Run76 passed on the final PR #449 head.
- The raw GitHub Actions artifacts expire on 2026-12-29. The repository preserves ZIP and report hashes and download links, but not the full raw per-repetition JSON.

## Reproduction

Download the 20 ZIP artifacts from data/noema-005/arm64-30-repeat-artifact-manifest-2026-11-29.json, save them as <run-number>-<artifact-name>.zip in one directory, then run:

    python scripts/reproduce_noema005_arm64_30_repeat.py --artifact-dir /path/to/artifacts

The script verifies ZIP digests, report SHA-256/byte counts, native-thread identity, the full matrix and exact-reference totals, then recomputes the frozen aggregate. The CI test validates the frozen summary schema and aggregation logic on a synthetic 30-repeat fixture.

## Sources

1. Higham, N. J. (1993). The accuracy of floating point summation. SIAM Journal on Scientific Computing. https://doi.org/10.1137/0914050
2. PEP 703 — Making the Global Interpreter Lock Optional in CPython. https://peps.python.org/pep-0703/
3. Python 3.14 free-threading guide. https://docs.python.org/3.14/howto/free-threading-python.html
4. CPython Fraction documentation. https://docs.python.org/3/library/fractions.html
5. GitHub Actions workflow run #64. https://github.com/maisuradzee/bibmom/actions/runs/46277191409
6. GitHub Actions workflow run #65. https://github.com/maisuradzee/bibmom/actions/runs/46277739861
7. GitHub Actions workflow run #66. https://github.com/maisuradzee/bibmom/actions/runs/46278000524
8. GitHub Actions workflow run #74. https://github.com/maisuradzee/bibmom/actions/runs/46278849844
9. GitHub Actions workflow run #76. https://github.com/maisuradzee/bibmom/actions/runs/46279284404

## Publication decision

Preliminary only. No independent external review has been performed. The results apply only to this deterministic cancellation workload on hosted ARM64 runners; no bare-metal or general performance claim is made.
