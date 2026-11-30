# NOEMA-2026-083 — Counterbalanced four-size memory working-set sweep

- **თარიღი:** 2026-11-30
- **სტატუსი:** Preliminary — one exact-head hosted full sweep reproduced; independent physical-host review pending
- **მტკიცებულების სტატუსი:** REPRODUCED RESULT for one hosted run; HYPOTHESIS for performance stability; no general performance claim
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


## REPRODUCED RESULT — Run118 exact-head hosted sweep

The four-size MEMORY-004 workflow completed successfully on exact PR head `29b85aeb07b01a9089e9683cb4dece8e9975ddb5`.

- Workflow: [46380616429](https://github.com/maisuradzee/bibmom/actions/runs/46380616429)
- Artifact ID: `15357993542`; uploaded ZIP SHA-256: `efdab01e0af1ed19c90932f1a68172df6898616cc03db68bfc682d0ff3d10927`
- Frozen raw JSON SHA-256: `32baf1cd6c0a5d92d45d2b64eaa028997770a4330fa9dfc72b21e9a9329b57b5`
- Frozen gzip payload SHA-256: `7fe129753edc2353637a0c73561315a37765a1dffb8345d47bdb7b763368d7f5`
- Protocol SHA-256: `dc1cb1c317da08c023226bf543121389c1b7a72f902a25d7d828c128afb7e9d6`
- Counterbalanced order-protocol SHA-256: `c3a48349ba385190d0ccdaa878c31db3578829c8df0f596511dd95f140a48c34`
- Schedule SHA-256: `37cb28352c091c63c128ecc0ce41a77ada740dec0a178dfc6e1abd5d0469e5ac`
- C source SHA-256: `630689e7638466d9044c132f2c6982634444bca03d819446717b2218924c7748`
- Python runner SHA-256: `f6fed53e040d027ec0f09a0cb92294d718265c9d6fd247dbc20ccc3e1ba41121`
- Captured: 2026-11-30 08:19:03 UTC.

### Host context

The workflow ran on one GitHub-hosted AWS Linux x86-64 environment: `Linux-7.0.0-1018-aws-x86_64-with-glibc2.43`, 4 reported CPUs and one uniquely identified L3 Unified cache of 491520 KiB (480 MiB). The four working-set/L3 ratios were 0.05, 0.20, 0.80 and 1.60. Host context was internally consistent across the four size reports.

### Correctness — same counts at all four sizes

| Method | Serial correct runs | OpenMP correct runs |
|---|---:|---:|
| Naive | 0/5 | 0/20 |
| Long double | 5/5 | 20/20 |
| Neumaier / Neumaier state | 5/5 | 20/20 |

These counts match the deliberately cancellation-sensitive fixture. They do not establish correctness for arbitrary inputs or production scientific workloads.

### Four-worker median wall time (milliseconds)

| Working set | Naive partials | Long double | Neumaier state |
|---|---:|---:|---:|
| 24 MiB | 1.273 | 0.881 | 1.458 |
| 96 MiB | 5.845 | 5.739 | 11.720 |
| 384 MiB | 11.000 | 21.649 | 46.632 |
| 768 MiB | 19.339 | 38.852 | 95.223 |

Each median is based on five measured rounds for that case. These values are descriptive for one hosted execution only. The naive method is incorrect on the fixture, so its lower time is not a valid accuracy/performance trade-off. No method ranking or speedup claim is made.

All requested eight-worker cases observed eight threads while the runner exposed four CPUs. These cases are oversubscribed. The 4-worker cases observed four threads.

### Interpretation and limitations

- **FACT:** four sizes × 15 cases × 5 rounds = 300 measured case-runs; the exact schedule and all four embedded reports passed the frozen validator.
- **REPRODUCED RESULT:** the same correctness counts were reproduced across the four working-set sizes on one hosted AWS x86-64 context.
- **INFERENCE:** the timing medians vary by working-set size and method in this single run, but one host and five rounds cannot separate algorithm cost from CPU frequency, cache state, runtime overhead or host contention.
- **HYPOTHESIS:** counterbalanced case order may reduce within-run order confounding; paired repeated runs on multiple hosts are still required.
- **UNTESTED IDEA:** counterbalance working-set-size order and repeat on independently administered physical x86-64 and ARM64 hosts.

The nominal L3 ratios do not prove cache residency, misses or DRAM traffic. Effective input throughput remains a composite metric, not hardware memory bandwidth. The working-set-size order is fixed; only case order within each size is counterbalanced.

The raw report is preserved at `data/noema-005/raw/memory-working-set-counterbalanced-sweep-run118-2026-11-30.json.gz.b64` with manifest and reproducer. The reproduction script validates the raw SHA-256, gzip SHA-256, protocol/schedule digests and every embedded report.

## შემოწმების სტატუსი — Run118

- Exact-head MEMORY-004 four-size sweep: **Passed**.
- x86-64 and ARM64 native counterbalanced smoke tests: **Passed**; these are smoke tests, not independent full sweeps.
- Frozen-result reproduction is integrated into Quality CI by PR #551; exact-head CI is pending. This preprint remains Preliminary.
- Independent physical-host replication: not performed.
- External scientific workload validation: not performed.
- Publication status: Preliminary; not independently reviewed or published.
