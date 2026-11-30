# NOEMA-2026-005 — Geometric memory working-set sweep

- **თარიღი:** 2026-11-30
- **სტატუსი:** Draft / Preliminary — three hosted runs reproduced; no independent physical-host review

## საკვლევი კითხვა

How do the same serial and OpenMP reduction methods behave as a fixed synthetic binary64 input grows from 24 MiB to 768 MiB, relative to each runner's reported L3 cache topology, and how stable are the timing results across hosted runner contexts?

## რატომ არის ეს გაფართოება საჭირო

The earlier 96 MiB experiment was smaller than the reported L3 capacity on the AWS hosted runner (480 MiB) and below/near the L3 capacity on other runner contexts. The four-size sweep spans different nominal cache-capacity ratios, but a capacity ratio alone does not prove residency or DRAM traffic. Repeated hosted runs expose runner-context variability before any performance interpretation.

## ფაქტები და ჰიპოთეზა

**FACT**
- The input pattern repeats [2^53, 1, -2^53] in IEEE-754 binary64; its exact mathematical sum is the repeat count.
- Each triplet contains three 8-byte binary64 values, so input bytes = repeat_count × 24.
- Linux sysfs exposes cache level, type, size, shared_cpu_list and id as distinct attributes. The numeric cache index is not the level. [Linux kernel sysfs ABI](https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-devices-system-cpu).
- OpenMP dynamic team-size control is documented separately; the benchmark records observed team size. [OpenMP 6.0](https://www.openmp.org/spec-html/6.0/openmpse149.html).

**HYPOTHESIS**
As the resident input grows beyond a runner's reported L3 capacity, effective input throughput and relative method timing may change. The direction and size of any change are not assumed; runner contention, CPU model/frequency, cache topology, NUMA placement and scheduling may dominate.

## მეთოდი ან ექსპერიმენტის გეგმა

Four working sets use triplet counts divisible by 1, 2, 4 and 8:

| Label | Repeat count | Exact input bytes |
|---|---:|---:|
| 24 MiB | 1,048,576 | 25,165,824 |
| 96 MiB | 4,194,304 | 100,663,296 |
| 384 MiB | 16,777,216 | 402,653,184 |
| 768 MiB | 33,554,432 | 805,306,368 |

Each size uses the existing 15-case matrix: three serial baselines plus three OpenMP methods at 1, 2, 4 and 8 requested workers. Each case has one warm-up and five measured repetitions (75 measured runs per size; 300 per sweep).

The runner enumerates cache entries across every CPU, reads level/type/size/shared_cpu_list/id, deduplicates repeated views only by explicit sharing metadata, and accepts a nominal L3 capacity only when exactly one level-3 Unified instance is identified. Multiple L3 instances are not summed.

## REPRODUCED RESULT — three hosted runs

All three runs used the same C-source SHA-256, Python-runner SHA-256 and protocol SHA-256. Every embedded report's canonical SHA-256 was independently recomputed and matched.

| Run | Host context | Reported L3 | Ratios (24/96/384/768 MiB) | Workflow |
|---|---|---:|---|---|
| Azure first | GitHub-hosted Azure x86-64, 4 CPUs, cpuset 0–3 | 32 MiB | 0.75 / 3 / 12 / 24 | [46359363565](https://github.com/maisuradzee/bibmom/actions/runs/46359363565) |
| AWS | GitHub-hosted AWS x86-64, 4 CPUs, cpuset 0–3 | 480 MiB | 0.05 / 0.2 / 0.8 / 1.6 | [46360265853](https://github.com/maisuradzee/bibmom/actions/runs/46360265853) |
| Azure repeat | GitHub-hosted Azure x86-64, 4 CPUs, cpuset 0–3 | 32 MiB | 0.75 / 3 / 12 / 24 | [46360803405](https://github.com/maisuradzee/bibmom/actions/runs/46360803405) |

Correctness was identical in all three runs:
- Serial naive 0/5; serial long double and Neumaier 5/5.
- OpenMP naive partials 0/20; OpenMP long-double and Neumaier-state 20/20.

Four-worker effective input throughput ranges:

| Run | Naive | Long double | Neumaier |
|---|---:|---:|---:|
| Azure first | 31.233–33.762 GB/s | 16.725–16.910 GB/s | 17.470–17.729 GB/s |
| AWS | 44.094–55.115 GB/s | 21.416–28.812 GB/s | 9.057–19.467 GB/s |
| Azure repeat | 31.324–61.795 GB/s | 18.832–21.980 GB/s | 21.827–25.076 GB/s |

The two Azure-labelled runs show material run-to-run throughput variation despite the same platform label and nominal L3 size. The metadata does not prove they used the same physical VM or CPU model. The AWS run has a different reported L3 capacity and a different performance profile. Do not pool these timings or present them as portable speedups.

All runs requested eight OpenMP workers on a four-CPU cpuset; those cases were oversubscribed. Effective input throughput includes arithmetic, allocation, OpenMP runtime and scheduling overhead. It is not DRAM bandwidth. The nominal working-set/L3 ratio does not prove cache residency, eviction, memory-controller traffic or NUMA placement.

## მეთოდოლოგიური აუდიტი — fixed order და shared-array confounding

Direct C-source inspection found an important performance-comparison limitation:
- One aligned binary64 input array is allocated and initialized once, then reused for all 15 cases.
- Cases execute in fixed order: three serial methods first, then OpenMP methods grouped by requested worker count and method.
- There is no explicit cache flush, counterbalanced/randomized method order, per-method process isolation or cold/warm phase.
- The timed OpenMP function allocates and frees three worker-state arrays inside every run; wall time also includes OpenMP runtime and scheduling overhead.

Therefore later methods may observe a different cache state from earlier methods, and effective input throughput is a composite metric. The current timings are exploratory and must not be used to rank algorithms or infer DRAM bandwidth. The correctness counts remain valid for the tested fixture and code path.

**Future protocol v2 (UNTESTED IDEA):** preregister counterbalanced/randomized method order, explicit warm-cache and controlled cold/streaming phases, separate process/RSS measurements, first-touch/NUMA policy, CPU model/microcode/frequency, and hardware cache/memory-controller counters. Report state-allocation overhead separately from reduction time. Do not alter protocol v1 or retroactively reinterpret its frozen runs.

## შედეგების შენახვა და წარმომავლობა

- Azure first summary: `data/noema-005/memory-working-set-sweep-summary-2026-11-30.json`; raw JSON SHA-256 `cdebbeb06532cbda27b51d1d810bb71196ed8c9a88a19c48f5e94626b585a1e7`; artifact digest `sha256:f0d49cce21ca60b92559b2fb795ba77c049db989638732306e248e6a93dac401`.
- AWS summary: `data/noema-005/memory-working-set-sweep-summary-aws-2026-11-30.json`; raw JSON SHA-256 `7fc21b14af0d6de68c2dfc9be962f347e66b7d6b59e8e4b8152b20fa5cf59df9`; artifact digest `sha256:3fdc321b05d46ca07fd5fd78cc2a18c1d1ac8ada7112bc6406f2689b49c344e2`.
- Azure repeat summary: `data/noema-005/memory-working-set-sweep-summary-azure-repeat-2026-11-30.json`; raw JSON SHA-256 `4928d23ea428c06b4d4b5608cf2b9c2c1237ceba451ad174f52dc49708ba89cc`; artifact digest `sha256:28566788441c6d30be1d273f806d6fcfb5a73cce892760b1a2260c7629ff4689`.
- Cross-runner comparison: `data/noema-005/memory-working-set-sweep-cross-runner-comparison-2026-11-30.json`.
- The first raw result is frozen in-repository as base64-gzip with manifest and Quality CI reproduction. The second and third raw reports remain available as GitHub Actions artifacts with 30-day retention; compact summaries and digests are committed.

## შემოწმების სტატუსი

- Protocol/result schemas, exact-head sweep runner, embedded-report validator and mutation tests: implemented.
- Three hosted sweep workflows: passed; all four reports validated in each run.
- Per-run summary schemas and cross-runner comparison tests: added.
- Exact-head PR Quality/native/WRP checks must pass after the current documentation/test updates; no merge is claimed.
- Main after PR #525: Quality CI 1,701 passed / 1 optional skip; WRP and Pages deployment passed.

## შემდეგი ნაბიჯები

1. Repeat on independently administered physical x86-64 and ARM64 hosts.
2. Record CPU model, microcode, frequency, per-socket cache topology, NUMA placement and memory-controller/cache-miss counters where available.
3. Keep each host/run separate; do not pool hosted timings.
4. Retain Preliminary status until independent review and physical-host evidence exist.

## შეზღუდვები

- All three runs are GitHub-hosted virtual machines, not independent physical-host replications.
- The cancellation fixture is synthetic and adversarial, not representative scientific application data.
- No memory-controller counters, cache-miss counters, NUMA placement trace or verified DRAM traffic were collected.
- Reported L3 capacity is nominal topology metadata; the ratio does not prove cache residency or eviction.
- Azure platform labels do not prove the same physical VM or CPU microarchitecture.
- Eight requested workers were oversubscribed on four visible CPUs.
- No production algorithm recommendation follows from this sweep alone.


## წყაროები

- Linux kernel, *sysfs ABI: CPU cache attributes*, accessed 2026-11-30: https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-devices-system-cpu — supports the cache level/type/size/shared_cpu_list/id discovery fields; cache index is not treated as cache level.
- OpenMP Architecture Review Board, *OpenMP API Specification 6.0 — omp_set_dynamic*, accessed 2026-11-30: https://www.openmp.org/spec-html/6.0/openmpse149.html — documents dynamic team-size adjustment; actual team size is recorded independently of requested workers.
- NOEMA-005 exact-head sweep protocol, version 1, SHA-256 `230549b3bbdf4e000cc49c7f741432cc23ff14003f91a1fc7e2e9d9ab12f42cc`: `data/noema-005/memory-working-set-sweep-protocol-2026-11-30.json`.
- Run artifacts: GitHub Actions workflow runs 46359363565, 46360265853 and 46360803405; per-run result JSON and artifact SHA-256 values are recorded in `data/noema-005/memory-working-set-sweep-summary*.json`.
