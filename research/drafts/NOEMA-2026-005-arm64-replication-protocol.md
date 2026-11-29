# NOEMA-2026-005 — ARM64 real-thread replication protocol

- **ID:** NOEMA-2026-005 (continuation; no new study ID)
- **Experiment ID:** `NOEMA-2026-005-REAL-THREADS-002`
- **თარიღი:** 2026-11-29
- **Protocol revision:** 2026-11-29
- **სტატუსი:** `executed` — experiment 002 completed on all four hosted ARM64 runner/runtime cells; the frozen aggregate and artifact hashes are recorded in `data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.json`.
- **Status:** `executed` — experiment 002 completed on all four hosted ARM64 runner/runtime cells; the frozen aggregate and artifact hashes are recorded in `data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.json`.
- **Base commit:** `b61eb884d7c802ac6fbadb1fd5a4ab6488f35c0c`

## საკვლევი კითხვა

Do the numerical-accuracy findings and CPU-concurrency observations from the existing x86-64 CPython real-thread benchmark reproduce on independently hosted ARM64 machines, and how do GIL-enabled and free-threaded CPython modes differ on those machines?

This is a replication and extension of NOEMA-2026-005, not a new independent study.

## Why this protocol revision is required

The historical ARM64 reports were produced with three threaded methods and 48 configurations per runner. The current benchmark script and validator now define **four** methods, including worker-local `math.fsum` scalar partials, and therefore expect **64** configurations per runner. The workflow has also moved from CPython 3.14.4 to 3.14.10 / 3.14.10t. The previous protocol did not describe the current executable experiment and must not be used to interpret its artifacts.

## Evidence classification

### FACT

1. The repository workflow currently targets `ubuntu-24.04-arm` and `macos-15`, with standard CPython `3.14.10` and free-threaded CPython `3.14.10t`. It verifies the actual ARM64 architecture, CPython implementation, `sys._is_gil_enabled()` and `Py_GIL_DISABLED` at runtime.
2. The benchmark uses the Python standard library only and records native thread IDs. A job with the wrong architecture or GIL state fails rather than being silently reclassified.
3. GitHub's hosted-runner reference lists the runner families and their published hardware characteristics; runner hardware and capacity may change over time.

### REPRODUCED RESULT — historical experiment 001

Two historical four-cell ARM64 runs used three methods (naive scalar partials, Neumaier scalar partials and Neumaier full state), 48 configurations per runner and three repetitions per configuration:

- Run [45752987940](https://github.com/maisuradzee/bibmom/actions/runs/45752987940), head `4fe358edd532d1861544951682e9125f67a4e156`: Neumaier-state exact-reference accuracy 192/192; Neumaier scalar 168/192; naive scalar 0/192. Process-CPU/wall ratio exceeded 1.05 in 208/288 free-threaded samples and 2/288 GIL-enabled samples.
- Run [46032894362](https://github.com/maisuradzee/bibmom/actions/runs/46032894362), summarized in `data/noema-005/arm64-threaded-benchmark-summary-2026-11-27.json`: Neumaier-state 192/192; Neumaier scalar 168/192; naive scalar 0/192. Process-CPU/wall ratio exceeded 1.05 in 202/288 free-threaded samples and 4/288 GIL-enabled samples.

These are separate hosted-runner executions. Their CPU/wall ratios indicate aggregate CPU use, not wall-time speedup. They are not pooled with the pending four-method experiment.

### REPRODUCED RESULT — current experiment

Workflow [46254089134](https://github.com/maisuradzee/bibmom/actions/runs/46254089134) completed all four runner/runtime cells successfully on the exact PR #423 head. It produced 256 configurations and 768 measured threaded runs. Neumaier-state was correctly rounded in 192/192 runs; scalar Neumaier and worker-local math.fsum partials each in 168/192; naive scalar partials in 0/192. For Neumaier-state, CPU-time/wall-time exceeded 1.05 in 70/96 free-threaded samples and 0/96 GIL-enabled samples. Every runner/runtime cell's median speedup remained below 1.0 for every method. This is hosted synthetic evidence of real-thread CPU activity, not general wall-time speedup or bare-metal replication. Four ZIP digests and four sanitized-report SHA-256 values are frozen in `data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.json`.

### INFERENCE

The x86-64 results cannot be assumed to predict ARM64 timing or scaling. The Linux ARM64 and macOS ARM64 runner families have different CPUs, operating systems and virtualisation characteristics, so this is a cross-platform replication, not a controlled same-hardware comparison.

### HYPOTHESIS

The Neumaier `(sum, compensation)` state should preserve the tested binary64 reference on ARM64. Runtime ratios and the relative performance of threaded versus serial execution may differ by CPU, operating system and interpreter build.

### UNTESTED IDEA

A later experiment could compare native C/OpenMP, deterministic tree reductions and binned/superaccumulator methods on the same physical ARM64 host. That work is outside this Python-thread protocol.

## წყაროები

1. GitHub. *GitHub-hosted runners reference*. Official documentation; publication date not stated. https://docs.github.com/en/actions/reference/runners/github-hosted-runners. Accessed 2026-11-29. Supports the runner labels and published hardware descriptions.
2. GitHub. *Linux arm64 hosted runners now available for free in public repositories (Public Preview)*. GitHub Changelog, 2025-01-16. https://github.blog/changelog/2025-01-16-linux-arm64-hosted-runners-now-available-for-free-in-public-repositories-public-preview/. Accessed 2026-11-29.
3. GitHub Actions. *actions/setup-python — Advanced usage*. https://github.com/actions/setup-python/blob/main/docs/advanced-usage.md. Accessed 2026-11-29. Supports the free-threaded `t` version suffix.
4. Python Software Foundation. *Python 3.14 — Support for free threading*. https://docs.python.org/3.14/howto/free-threading-python.html. Accessed 2026-11-29.
5. Python Software Foundation. *What's New in Python 3.14 — Free-threaded mode improvements*. https://docs.python.org/3/whatsnew/3.14.html. Accessed 2026-11-29.

## Current experiment 002 — runtime matrix

| Runner label | Expected architecture | CPython | Expected GIL |
|---|---|---|---|
| `ubuntu-24.04-arm` | ARM64 / aarch64 | 3.14.10 | enabled |
| `ubuntu-24.04-arm` | ARM64 / aarch64 | 3.14.10t | disabled |
| `macos-15` | ARM64 / arm64 | 3.14.10 | enabled |
| `macos-15` | ARM64 / arm64 | 3.14.10t | disabled |

The workflow verifies `platform.machine()`, `sys._is_gil_enabled()` and `sysconfig.get_config_var("Py_GIL_DISABLED")`. A job that lands on the wrong architecture or GIL mode fails.

## მეთოდი ან ექსპერიმენტის გეგმა

### Benchmark parameters

- Script: `scripts/benchmark_noema005_threaded_reduction.py`.
- Synthetic binary64 inputs only; no external or personal data.
- `repeat_count=65536`; two deterministic layouts; 196,608 values per layout.
- Worker counts: 1, 2, 4, 8.
- Partition strategies: contiguous and round-robin.
- Methods: naive scalar partial, Neumaier scalar partial, Neumaier `(sum, compensation)` state, and worker-local `math.fsum` scalar partials.
- Warm-up: 1; measured repetitions: 3.
- No pseudo-random input; `random_seed=null` and randomness is explicitly none.
- Exactly **64 threaded configurations per runner** (2 layouts × 4 worker counts × 2 partitions × 4 methods), 3 repetitions each; 192 measured threaded runs per runner and 768 across the four runner/runtime cells.
- Reference: exact rational sum of the input binary64 values, rounded once to binary64.
- Wall time: `time.perf_counter_ns`; process CPU time: `time.process_time_ns`.
- Memory: `tracemalloc` peak delta only; it is not RSS and does not include all native allocations.
- Native thread identity: `threading.get_native_id()`; every worker must have a distinct native thread ID in each measured run.

## Acceptance and validation

Each runner/runtime report must:
- identify CPython, ARM64 architecture and the expected GIL state;
- contain exactly 64 threaded configurations and 3 measured repetitions per configuration;
- show the expected number of distinct native thread IDs for each worker count;
- produce the correctly rounded reference in all three runs for the Neumaier-state method;
- include both input SHA-256 values, the full protocol and serial baselines;
- pass `scripts/validate_noema005_arm64_report.py`;
- be sanitized before upload as a 30-day public workflow artifact.

For the Neumaier-state method, the acceptance total is 48/48 exact measured runs per runner (2 layouts × 4 worker counts × 2 partitions × 3 repetitions), or 192/192 across all four cells. This is an acceptance criterion, not a result until the workflow completes.

## Limitations and interpretation rules

- The hosted runner families are not a controlled same-hardware comparison.
- Process CPU time divided by wall time above 1.05 is evidence of aggregate CPU use only; it is not proof of a wall-time speedup.
- `tracemalloc` does not measure process RSS or all native allocations.
- The synthetic cancellation inputs are not representative production data.
- Three repetitions per configuration are descriptive; no confidence intervals or general performance claims are made.
- Historical experiment-001 summaries remain unchanged and must not be mixed with experiment-002 artifacts.

## შემოწმების სტატუსი

The existing `.github/workflows/noema005-arm64-replication.yml` ran on exact PR #423 head `ca623c9e90ce57dceaf08745724ccaf6a2f93052`. Quality CI #46254089097 and the four-cell benchmark #46254089134 both succeeded. All four sanitized artifacts were downloaded; each ZIP digest matched the GitHub artifact API digest, and each extracted JSON SHA-256 and byte count were recomputed. The 256-configuration / 768-run aggregate was reproduced locally and frozen. The artifacts expire on 2026-12-29; no raw native thread IDs or detailed host strings were committed.


## შემდეგი ნაბიჯები

1. შეინარჩუნე experiment-001 და experiment-002 ცალკე; არ გააერთიანო განსხვავებული მეთოდების/ინტერპრეტატორების ნედლი დროითი მაჩვენებლები.
2. გაიმეორე იგივე პროტოკოლი user-controlled bare-metal x86-64 და ARM64 მოწყობილობებზე.
3. დაამატე native C/OpenMP და deterministic tree/binned/superaccumulator მეთოდები იმავე input hashes-ით.
4. გაზომე CPU affinity, clocks, RSS/native allocations, cache misses და DRAM bandwidth.
5. ჩაატარე დამოუკიდებელი host-ის გამეორება და მხოლოდ ამის შემდეგ შეაფასე wall-time performance.
