# NOEMA-2026-083 — Counterbalanced four-size memory working-set sweep

- **თარიღი:** 2026-11-30
- **სტატუსი:** Preliminary — one exact-head hosted full sweep reproduced; independent physical-host review pending
- **მტკიცებულების სტატუსი:** REPRODUCED RESULT for one hosted run; HYPOTHESIS for performance stability; no general performance claim
- **კვლევითი ნაკადი:** NOEMA-2026-005
- **სფერო:** synthetic binary64 reduction; one hosted Linux x86-64 runner

## საკვლევი კითხვა

Does applying the versioned 15-case counterbalanced schedule to each size in the 24/96/384/768 MiB working-set matrix produce a source-pinned, reproducible sweep while preserving correctness and measurement-order checks?

This experiment does not test whether counterbalancing improves hardware performance, prove cache residency, or measure DRAM bandwidth.

## ადამიანური სარგებელი და პრიორიტეტი

The immediate benefit is methodological: reduce the risk that fixed within-process case order is mistaken for an algorithm effect, and preserve raw timing and provenance for later audit. No application-level scientific benefit is claimed until representative workloads are tested.

## მოკლე შეჯამება

MEMORY-004 completed on exact tested PR head `29b85aeb07b01a9089e9683cb4dece8e9975ddb5` on one GitHub-hosted AWS Linux x86-64 runner. The raw report is frozen with SHA-256 provenance and is independently re-opened by the PR reproducer. The old MEMORY-002 fixed-order protocol and frozen result remain unchanged. The current PR branch adds a reproduction test and CI integration; its first post-update Quality CI run failed earlier in a historical Run117 status test because that test still expected 72 catalogue entries after Run118 added the 73rd. The assertion is being corrected; the full frozen-result reproduction step was skipped in that failed CI run and must pass on the corrected exact head before merge.

## მტკიცებულების ეტიკეტები

- **FACT:** 15 cases × 5 interleaved rounds × 4 working-set sizes = 300 measured case-runs in the completed hosted workflow.
- **REPRODUCED RESULT:** the raw report from workflow 46380616429 has SHA-256 `32baf1cd6c0a5d92d45d2b64eaa028997770a4330fa9dfc72b21e9a9329b57b5`; the downloaded workflow artifact ZIP independently matched manifest SHA-256 `efdab01e0af1ed19c90932f1a68172df6898616cc03db68bfc682d0ff3d10927`.
- **INFERENCE:** interleaving may reduce confounding from monotonically changing within-process conditions compared with a simple back-to-back order; it does not remove host noise.
- **HYPOTHESIS:** counterbalanced order will make timing less sensitive to within-run drift than fixed case order. This requires paired repeated runs to test.
- **UNTESTED IDEA:** counterbalance the four working-set sizes as a separate factor and repeat on independently administered physical x86-64 and ARM64 hosts.

## მეთოდი

- Four input sizes: 24, 96, 384 and 768 MiB.
- Fifteen cases per size: three serial baselines plus three OpenMP methods at requested worker counts 1, 2, 4 and 8.
- One untimed warm-up per case, in reverse base order.
- Five interleaved rounds per size, each containing every case exactly once.
- 75 measured case-runs per size; 300 measured case-runs per workflow execution.
- Frozen SHA-256 counter-mode Fisher–Yates order protocol; each report records the exact schedule trace and digest.
- Each embedded report records the exact experiment head, C-source SHA-256, Python-runner SHA-256, order-protocol SHA-256, cache-topology metadata, actual OpenMP team sizes, raw wall/CPU samples and correctness counts.
- The outer sweep is experiment MEMORY-004; embedded native reports identify the versioned MEMORY-003 runner.
- Working-set sizes remain in fixed order 24, 96, 384, 768 MiB. Only the 15 cases within each size are counterbalanced.

## წყაროები

- Georges, A., Buytaert, D. & Eeckhout, L. (2007). *Statistically Rigorous Java Performance Evaluation*. OOPSLA '07, 57–76. https://doi.org/10.1145/1297027.1297033
- Kalibera, T. & Jones, R. (2013). *Rigorous Benchmarking in Reasonable Time*. ISMM 2013, 63–74. https://doi.org/10.1145/2464157.2464160
- Linux kernel sysfs CPU cache ABI: https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-devices-system-cpu
- OpenMP API Specification 6.0, `omp_set_dynamic`: https://www.openmp.org/spec-html/6.0/openmpse149.html

## შედეგები და ინტერპრეტაცია

### Host context

The workflow ran on one GitHub-hosted AWS Linux x86-64 environment: `Linux-7.0.0-1018-aws-x86_64-with-glibc2.43`, 4 reported CPUs and one uniquely identified L3 Unified cache of 491520 KiB (480 MiB). The report records `double_mant_dig=53`, `long_double_mant_dig=64`, `sizeof_long_double=16` and OpenMP version `201511` (OpenMP 4.5). Thus this host's `long double` uses a 64-bit significand in a 16-byte storage object; that ABI detail must be recorded when comparing with ARM64 or other toolchains. The working-set/L3 ratios were 0.05, 0.20, 0.80 and 1.60. Host context was internally consistent across the four size reports.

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

Each median is based on five measured rounds for that case. These values are descriptive for one hosted execution only. The naive method is incorrect on the fixture, so its lower time is not a valid accuracy/performance trade-off. No method ranking or general speedup claim is made.

All requested eight-worker cases observed eight threads while the runner exposed four CPUs; these cases are oversubscribed. Four-worker cases observed four threads.

### Failed initial attempt — superseded

The first MEMORY-004 workflow attempt failed before compilation because shell line-continuation escaping passed a literal backslash argument. It produced no measurement result. The workflow invocation was corrected and the later run 46380616429 completed; the failed attempt is retained as execution history, not treated as part of the result.

### Interpretation and limitations

- **FACT:** four sizes × 15 cases × 5 rounds = 300 measured case-runs; the exact schedule and all four embedded reports passed the experiment validator in the successful workflow.
- **REPRODUCED RESULT:** the same correctness counts were reproduced across the four working-set sizes on one hosted AWS x86-64 context.
- **INFERENCE:** timing medians vary by size and method in this single run, but one host and five rounds cannot separate algorithm cost from CPU frequency, cache state, runtime overhead or host contention.
- **HYPOTHESIS:** counterbalanced case order may reduce within-run order confounding; paired repeated runs on multiple hosts are required.
- **UNTESTED IDEA:** counterbalance working-set-size order and repeat on independently administered physical x86-64 and ARM64 hosts.

Nominal L3 ratios do not prove cache residency, cache misses or DRAM traffic. Effective input throughput is a composite metric, not hardware memory bandwidth. Working-set-size order is fixed; only case order within each size is counterbalanced.

## შეზღუდვები და გაურკვევლობები

- Only one hosted AWS x86-64 full sweep was executed; no independently administered physical-host replication.
- The observed 64-bit `long double` significand and 16-byte storage are toolchain/ABI-specific; do not assume identical `long double` precision on ARM64 or other compilers. Record `LDBL_MANT_DIG`, `sizeof(long double)` and compiler identity in every cross-host comparison.
- Eight-worker cases are oversubscribed on a four-CPU runner.
- Working-set sizes remain in fixed order; only case order within each size is counterbalanced.
- Five measurements per case are descriptive and do not support a general performance ranking.
- Nominal working-set/L3 ratios do not prove cache residency, cache misses or DRAM traffic.
- Effective input throughput includes arithmetic, allocation, OpenMP runtime and scheduling overhead; it is not DRAM bandwidth.
- The cancellation sequence `[2^53, 1, -2^53]` is adversarial and synthetic, not representative of a scientific application.
- Whole-process peak RSS is not per-method memory attribution.
- No external scientific workload validation or independent numerical-method review was performed.

## შემდეგი ნაბიჯები

1. Run the corrected exact-head Quality CI, including frozen-result reproduction, schema checks, native x86-64/ARM64 smoke and WRP reproduction.
2. Keep the tested experiment head and the later documentation/test-only head distinct in the provenance record.
3. Counterbalance working-set-size order as a separate factor before cross-size timing comparisons.
4. Repeat on independently administered physical x86-64 and ARM64 hosts with controlled CPU affinity, quota, power/thermal context and raw reports.
5. Add a separately implemented resident-array workload and isolated per-method process measurements before making any DRAM-bandwidth or per-method memory-attribution claim.

## შემოწმების სტატუსი

- **MEMORY-004 experiment workflow 46380616429:** Passed on tested head `29b85aeb07b01a9089e9683cb4dece8e9975ddb5`.
- **Raw report and artifact ZIP hashes:** independently checked against the manifest in this run.
- **Current PR #551 Quality CI:** failed at `test_run117_status_sync.py` because the historical test expected 72 catalogue entries while the Run118 catalogue correctly contains 73; later reproduction/build steps were skipped. The test assertion is corrected in the PR branch, and a new exact-head run is required.
- **Independent physical-host replication:** not performed.
- **Publication status:** Preliminary; not independently reviewed or published.
