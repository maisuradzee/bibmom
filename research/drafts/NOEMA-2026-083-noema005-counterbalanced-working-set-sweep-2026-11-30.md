# NOEMA-2026-083 — Counterbalanced four-size memory working-set sweep

- **თარიღი:** 2026-11-30
- **სტატუსი:** Draft / Preliminary protocol — full sweep pending
- **მტკიცებულების სტატუსი:** UNTESTED IDEA for any performance improvement
- **კვლევითი ნაკადი:** NOEMA-2026-005
- **სფერო:** synthetic binary64 reduction; one hosted Linux x86-64 runner per workflow execution

## საკვლევი კითხვა

Does applying the already smoke-tested 15-case counterbalanced schedule to each size in the existing 24/96/384/768 MiB working-set matrix produce a reproducible, source-pinned full sweep while preserving the existing correctness and measurement-order checks?

This protocol does not test whether counterbalancing improves hardware performance, proves cache residency, or measures DRAM bandwidth.

## ადამიანური სარგებელი და პრიორიტეტი

The immediate benefit is methodological: reduce the risk that fixed within-process case order is mistaken for an algorithm effect, and preserve enough raw timing and provenance to make later comparisons auditable. No application-level scientific benefit is claimed until representative workloads are tested.

## მოკლე შეჯამება

A separate MEMORY-004 experiment reuses the versioned MEMORY-003 native counterbalanced runner for all four preregistered working-set sizes. The old MEMORY-002 fixed-order protocol and frozen result remain unchanged. The full sweep has not yet executed successfully.

## მტკიცებულების ეტიკეტები

- **FACT:** 15 cases × 5 interleaved rounds × 4 sizes = 300 measured case-runs per hosted workflow execution.
- **REPRODUCED RESULT:** none for MEMORY-004 until the exact-head workflow completes and its embedded reports pass validation.
- **INFERENCE:** interleaving can reduce confounding from monotonically changing within-process conditions compared with a simple back-to-back order; it does not remove all host noise.
- **HYPOTHESIS:** counterbalanced order will make timing less sensitive to within-run drift than the old fixed case order. This requires repeated paired runs to test.
- **UNTESTED IDEA:** counterbalance the four working-set sizes as a separate factor and repeat on independently administered physical x86-64 and ARM64 hosts.

## მეთოდი ან ექსპერიმენტის გეგმა

- Four input sizes: 24, 96, 384 and 768 MiB.
- Fifteen cases per size: three serial baselines plus three OpenMP methods at requested worker counts 1, 2, 4 and 8.
- One untimed warm-up per case, in reverse base order.
- Five interleaved rounds per size, each containing every case exactly once.
- 75 measured case-runs per size; 300 measured case-runs per workflow execution.
- Frozen SHA-256 counter-mode Fisher–Yates order protocol; each report records the exact schedule trace and digest.
- Each embedded report records the exact PR-head SHA, C-source SHA-256, Python-runner SHA-256, order-protocol SHA-256, cache-topology metadata, actual OpenMP team sizes, raw wall/CPU samples and correctness counts.
- The outer sweep is experiment MEMORY-004; embedded native reports identify the versioned MEMORY-003 runner.
- The working-set sizes remain in fixed order 24, 96, 384, 768 MiB. Only the 15 cases within each size are counterbalanced.

## შედეგები და ინტერპრეტაცია

No MEMORY-004 performance result is claimed yet. The first workflow attempt exposed two implementation issues: shell line-continuation escaping in the workflow and missing required draft metadata/Georgian headings. Both are being corrected before any result is accepted.

## წყაროები

- Georges, A., Buytaert, D. & Eeckhout, L. (2007). *Statistically Rigorous Java Performance Evaluation*. OOPSLA '07, 57–76. https://doi.org/10.1145/1297027.1297033
- Kalibera, T. & Jones, R. (2013). *Rigorous Benchmarking in Reasonable Time*. ISMM 2013, 63–74. https://doi.org/10.1145/2464157.2464160
- Linux kernel sysfs CPU cache ABI: https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-devices-system-cpu
- OpenMP API Specification 6.0, `omp_set_dynamic`: https://www.openmp.org/spec-html/6.0/openmpse149.html

## შეზღუდვები და გაურკვევლობები

- The working-set size order remains fixed; only case order within each size is counterbalanced.
- Five measurements per case are descriptive and do not provide a high-powered timing study.
- GitHub-hosted runners are virtualized and may experience host contention, migration, thermal/power variation and noisy-neighbour effects.
- A working set larger than nominal L3 capacity does not prove DRAM traffic or cache misses.
- Effective input throughput includes arithmetic, allocation, OpenMP runtime and scheduling overhead; it is not DRAM bandwidth.
- The cancellation sequence `[2^53, 1, -2^53]` is adversarial and synthetic, not representative of a scientific application.
- The 8-worker case may be oversubscribed on a runner with fewer than eight available CPUs.
- Whole-process peak RSS is not per-method memory attribution.

## შემდეგი ნაბიჯები

1. Correct the workflow shell escaping and draft metadata.
2. Rerun exact-head Quality CI, the four-size counterbalanced sweep, x86-64/ARM64 smoke tests and frozen-result reproduction.
3. Validate all four embedded reports and preserve the exact artifact digest.
4. Only after the hosted sweep is reproduced, repeat on independent physical x86-64 and ARM64 hosts.
5. Counterbalance working-set-size order as a separate factor before drawing cross-size timing conclusions.

## შემოწმების სტატუსი

- **Protocol/schema:** added; validation pending rerun.
- **Native smoke tests:** passed on hosted x86-64 and ARM64 for the current PR head.
- **Legacy MEMORY-002 sweep:** passed and unchanged.
- **MEMORY-004 full sweep:** first attempt failed before compilation because the workflow passed a literal backslash argument; no measurement result was produced.
- **Independent physical-host replication:** not performed.
- **Publication status:** draft only; not independently reviewed and not published.
