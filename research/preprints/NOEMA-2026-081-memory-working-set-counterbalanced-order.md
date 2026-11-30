# NOEMA-2026-081 — Counterbalanced measurement order for NOEMA-005

**Status:** Preliminary / preregistered scheduler prototype  
**Date:** 2026-11-30  
**Parent study:** NOEMA-2026-078  
**Experiment:** NOEMA-2026-005-MEMORY-003  
**Frozen protocol:** `data/noema-005/memory-working-set-order-protocol-2026-11-30.json`

## Research question

Does deterministic counterbalanced case ordering reduce sensitivity of memory-working-set reduction timings to fixed within-process execution order without changing the number of measured runs?

## Source audit

The current `scripts/noema005_memory_bandwidth_benchmark.c` executes the three serial cases first, then the OpenMP cases in worker-count order 1/2/4/8. Each case runs one warm-up followed by five measured repetitions consecutively. The parent Python working-set sweep also runs 24, 96, 384 and 768 MiB in fixed order.

This means algorithm identity is confounded with case position and elapsed time within a process. It is a **potential time-order confound**, not evidence that any existing result is biased. No historical result is invalidated by this audit.

## Research basis

Georges, Buytaert and Eeckhout (2007) explicitly distinguish back-to-back measurements (aaabbb) from interleaved measurements (ababab) in their benchmark-methodology comparison and discuss systematic versus random measurement errors. Their paper motivates explicit experimental design and statistical treatment; it does not establish bias in this NOEMA C benchmark.

Kalibera and Jones (2013) argue that systems benchmarks must account for non-determinism and allocate repetitions where uncertainty arises. Their work motivates recording order and retaining repeated measurements, not assuming that five repetitions are automatically sufficient.

## Scheduler prototype

The new deterministic scheduler keeps the existing measurement count unchanged:

- 15 cases: three serial methods and three OpenMP methods at 1/2/4/8 requested workers.
- One warm-up per case, in reverse base order.
- Five measured rounds, each containing all 15 cases exactly once.
- 75 measured runs per working set (15 × 5), unchanged from the parent protocol.
- A SHA-256 counter-mode Fisher–Yates permutation pins the base order to seed 20261130.
- Cyclic offsets [0, 4, 8, 12, 1] move every case to five distinct positions across rounds.
- Serial baselines are calculated after all cases finish, so the serial cases do not have to execute first.
- The exact schedule is reproduced by `scripts/reproduce_noema005_measurement_order.py` and protected by mutation tests.

## Evidence classification

- **FACT:** The current native C source and Python sweep execute cases and working-set sizes in a fixed order.
- **REPRODUCED RESULT:** The deterministic scheduler produces 15 unique cases per round, five rounds, 75 measured runs per working set, and five distinct positions for every case. The native smoke report is checked against the exact warm-up and five-round trace and the frozen schedule digest.
- **INFERENCE:** Fixed order can confound algorithm identity with within-process time drift; the magnitude and direction are unknown.
- **HYPOTHESIS:** Interleaving may reduce sensitivity to time-order effects while preserving the sample count.
- **UNTESTED IDEA:** The schedule's effect on native C/OpenMP timing variance has not yet been measured.

## Limitations and next step

The deterministic schedule is now integrated into a separate versioned native C runner that reuses the existing reduction kernels. The runner performs one reverse-order warm-up per case, five interleaved rounds, and emits the exact warm-up/base/round order in its report. A tiny hosted smoke test uses 64 triplets to validate the actual C/OpenMP execution path, exactness and order trace. It is a correctness/metadata smoke test only: its timing values are not a performance result, and the four-size parent sweep remains on the legacy fixed-order runner. Counterbalancing does not control VM host migration, CPU contention, thermal state, power limits, NUMA placement or memory-controller behavior. The parent working-set size order remains fixed and should be counterbalanced as a separate factor.

Next: integrate the new runner into the full four-size working-set sweep, counterbalance the order of working-set sizes as a separate factor, then run a preregistered hosted performance experiment followed by independent physical x86-64 and ARM64 replications. No performance claim or Published promotion is justified.

## Sources

1. Georges, A., Buytaert, D. & Eeckhout, L. (2007). *Statistically Rigorous Java Performance Evaluation*. OOPSLA '07, 57–76. https://doi.org/10.1145/1297027.1297033. The paper compares back-to-back and interleaved measurements and analyses systematic and random error.
2. Kalibera, T. & Jones, R. (2013). *Rigorous Benchmarking in Reasonable Time*. ISMM 2013, 63–74. https://doi.org/10.1145/2464157.2464160. The paper develops a statistically rigorous approach to repetition and uncertainty in systems benchmarking.
