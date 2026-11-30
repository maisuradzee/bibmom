# NOEMA-2026-083 — Counterbalanced four-size memory working-set sweep

- **ID:** NOEMA-2026-083
- **Status:** draft / preregistered engineering protocol
- **Evidence status:** UNTESTED IDEA for any performance improvement; the frozen order schedule itself is a deterministic protocol artifact
- **Date:** 2026-11-30
- **Scope:** synthetic binary64 reduction on one hosted Linux x86-64 runner per workflow run

## Research question

Does applying the already smoke-tested 15-case counterbalanced schedule to each size in the existing 24/96/384/768 MiB working-set matrix produce a reproducible, source-pinned full sweep while preserving the existing correctness and measurement-order checks?

This protocol does not test whether counterbalancing improves hardware performance, proves cache residency, or measures DRAM bandwidth.

## Human / scientific value

The immediate value is methodological: reduce the risk that fixed within-process case order is mistaken for an algorithm effect, and preserve enough raw timing/provenance to make later comparisons auditable. No application-level scientific benefit is claimed until representative workloads are tested.

## Preregistered design

- Four input sizes: 24, 96, 384 and 768 MiB.
- Fifteen cases per size: three serial baselines plus three OpenMP methods at requested worker counts 1, 2, 4 and 8.
- One untimed warm-up per case, in reverse base order.
- Five interleaved rounds per size, each containing every case exactly once.
- 75 measured case-runs per size; 300 measured case-runs per workflow execution.
- Frozen SHA-256 counter-mode Fisher–Yates order protocol and recorded schedule digest.
- Exact PR-head SHA, C-source SHA-256, Python-runner SHA-256, order-protocol SHA-256, cache-topology metadata, actual OpenMP team sizes, raw wall/CPU samples and per-case correctness counts.
- The outer sweep is experiment MEMORY-004; the embedded native reports identify the versioned MEMORY-003 runner.

## Acceptance criteria

1. The frozen order protocol reproduces from its seed and schema.
2. Every native report contains the exact expected warm-up and five-round trace.
3. All four reports share the exact tested head, C source and runner digests.
4. The four byte counts match the preregistered repeat counts.
5. The report validator reproduces medians, throughput arithmetic, correctness counts and L3 capacity ratios.
6. Actual OpenMP thread counts are reported and match the requested team sizes for this run; if they do not, the run fails rather than silently treating requested workers as actual workers.
7. The outer result is clearly marked as a single hosted-runner experiment, not a physical-host replication.

## Evidence labels and interpretation

- **FACT:** the protocol fixes 15 cases, five measured rounds and four working-set sizes, yielding 300 measured case-runs per run.
- **REPRODUCED RESULT:** only after the exact-head workflow executes and the frozen output passes the validator. No result is claimed in this draft.
- **INFERENCE:** interleaving can reduce confounding from monotonically changing within-process conditions compared with a simple back-to-back order; it does not remove all host noise.
- **HYPOTHESIS:** counterbalanced order will make timing less sensitive to within-run drift than the old fixed case order. This requires repeated, paired runs to test.
- **UNTESTED IDEA:** extend counterbalancing across working-set size order and then repeat on independently administered physical x86-64 and ARM64 hosts.

## Limitations

- The working-set size order remains fixed at 24, 96, 384, 768 MiB; only case order within each size is counterbalanced.
- Five measurements per case are descriptive and are not a high-powered timing study.
- GitHub-hosted runners are virtualized and may experience host contention, migration, thermal/power variation and noisy-neighbour effects.
- A working set larger than nominal L3 capacity does not prove DRAM traffic or cache misses.
- Effective input throughput includes arithmetic, allocation, OpenMP runtime and scheduling overhead; it is not DRAM bandwidth.
- The cancellation sequence `[2^53, 1, -2^53]` is adversarial and synthetic, not representative of a scientific application.
- The 8-worker case can be oversubscribed on a runner with fewer than eight available CPUs.
- Whole-process peak RSS is not per-method memory attribution.

## Sources

- Georges, A., Buytaert, D. & Eeckhout, L. (2007). *Statistically Rigorous Java Performance Evaluation*. OOPSLA '07, 57–76. https://doi.org/10.1145/1297027.1297033
- Kalibera, T. & Jones, R. (2013). *Rigorous Benchmarking in Reasonable Time*. ISMM 2013, 63–74. https://doi.org/10.1145/2464157.2464160
- Linux kernel sysfs CPU cache ABI: https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-devices-system-cpu
- OpenMP API Specification 6.0, `omp_set_dynamic`: https://www.openmp.org/spec-html/6.0/openmpse149.html

## Next step

Run the exact-head four-size workflow. Keep the result preliminary and descriptive. Only after the hosted sweep is reproduced should the same source and protocol be run on independently administered physical x86-64 and ARM64 systems.
