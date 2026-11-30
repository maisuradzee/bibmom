# NOEMA-2026-085 — MEMORY-004 process CPU/wall attribution audit

- **თარიღი:** 2026-11-30
- **სტატუსი:** Preliminary
- **კვლევითი ნაკადი:** NOEMA-2026-005
- **მტკიცებულების სტატუსი:** REPRODUCED RESULT — frozen-artifact re-analysis; not a new benchmark run
- **სფერო:** one GitHub-hosted AWS Linux x86-64 MEMORY-004 report

## საკვლევი კითხვა

Can the MEMORY-004 `CLOCK_PROCESS_CPUTIME_ID` samples be interpreted as CPU time attributable to each named reduction method, and are the paired process-CPU/wall samples consistent with the host metadata that was recorded?

## ადამიანური სარგებელი

A timing-validity audit prevents a benchmark from presenting process-wide CPU accounting as algorithm-specific CPU cost. This protects later scientific and engineering decisions from unsupported throughput or efficiency rankings.

## მოკლე შეჯამება

The original GitHub Actions artifact ZIP was downloaded and its SHA-256 matched the manifest. The decompressed raw JSON SHA-256 also matched the manifest. A deterministic analysis of all 300 paired process-CPU/wall samples found 19 ratios above the reported four-CPU count plus a 0.05 diagnostic margin. All 19 occurred in the 24 MiB working-set group. Five flagged samples were serial-naive samples. The maximum ratio was 7.592913 for `openmp_naive_partials@4`, 24 MiB, round 3.

The report records `CLOCK_PROCESS_CPUTIME_ID` and `CLOCK_MONOTONIC`, but it does not record worker-local CPU clocks, effective CPU affinity/cpuset, cgroup quota ancestry or per-thread cgroup membership. Therefore the threshold is only a diagnostic comparison against the reported CPU count; it is not proof of a host or code defect. Process CPU time is process-wide and cannot be attributed solely to the named reduction kernel.

## მტკიცებულების ეტიკეტები

- **FACT:** MEMORY-004 contains four working sets, 15 cases per size and five paired timing samples per case, for 300 paired observations.
- **FACT:** the host report lists four CPUs and the native source measures process CPU with `CLOCK_PROCESS_CPUTIME_ID`.
- **REPRODUCED RESULT:** artifact ZIP SHA-256 `efdab01e0af1ed19c90932f1a68172df6898616cc03db68bfc682d0ff3d10927` and raw report SHA-256 `32baf1cd6c0a5d92d45d2b64eaa028997770a4330fa9dfc72b21e9a9329b57b5` were independently checked. Recomputed counts: 288/300 process-CPU samples exceed wall time; 19/300 exceed 4.05; 5/60 serial samples exceed 4.05; maximum ratio 7.592913.
- **INFERENCE:** process-wide CPU time is not a method-attributed worker CPU measurement. The missing affinity/cgroup/per-thread metadata prevents a defensible effective-capacity interpretation.
- **HYPOTHESIS:** the small 24 MiB cases may be more sensitive to runtime/measurement overhead or background thread activity; this cannot be distinguished from clock/accounting or runner-placement effects from this report.
- **UNTESTED IDEA:** repeat the same source with per-thread `CLOCK_THREAD_CPUTIME_ID`, `sched_getaffinity()` inside every worker, `/proc/self/cgroup`, the complete visible cgroup-v2 `cpu.max` ancestor chain, thread count and an independent task-clock counter.

## მეთოდი

1. Download the original workflow artifact ZIP and verify its SHA-256 against the committed manifest.
2. Verify the raw JSON SHA-256 and compressed payload SHA-256 using the existing Run118 frozen reproducer.
3. Recompute each ratio from the paired raw samples: `process_cpu_samples_ns[i] / wall_samples_ns[i]`.
4. Count observations above the reported CPU count plus 0.05. This is explicitly a diagnostic threshold, not an effective-cpuset bound or confidence interval.
5. Recompute serial-only counts and per-working-set maxima; preserve no raw timing samples in the derived public audit.

Reproducer and frozen output:
- `scripts/reproduce_noema005_memory004_cpu_wall_audit.py`
- `data/noema-005/memory004-process-cpu-wall-audit-run118-2026-11-30.json`
- `data/noema-005/memory004-process-cpu-wall-audit-run118-2026-11-30.schema.json`
- `tests/test_noema005_memory004_cpu_wall_audit.py`

## ინტერპრეტაცია და შეზღუდვები

The 19 flagged samples are concentrated in the smallest working set. Five are labelled serial-naive, which is a reason not to interpret the process-wide clock as CPU time consumed only by the serial reduction loop. It is not proof that the runner used more than four effective CPUs: the report does not include the effective cpuset or cgroup quota chain.

The arithmetic correctness counts from MEMORY-004 remain a separate result and are not invalidated by this timing audit. Wall-time samples remain descriptive for one hosted runner and five repetitions. No general speedup ranking, physical-host result, DRAM-bandwidth claim or representative scientific-workload claim is made.

The audit does not establish the cause of the discrepancy. The next experiment must collect worker-local CPU clocks and the full execution-resource provenance before process CPU/wall ratios are used for performance interpretation.

## წყაროები

1. NOEMA-005 MEMORY-004 workflow artifact and manifest, run 46380616429: https://github.com/maisuradzee/bibmom/actions/runs/46380616429
2. Linux `clock_gettime(2)`: https://man7.org/linux/man-pages/man2/clock_gettime.2.html — process CPU time is an aggregate process clock.
3. Linux kernel cgroup v2 documentation: https://docs.kernel.org/admin-guide/cgroup-v2.html — effective cpuset and CPU quota semantics.

## დამოუკიდებელი რეცენზია

No independent numerical-method or systems-performance review has been completed. The study remains Preliminary and must not be promoted to Published.
