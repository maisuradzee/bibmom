# NOEMA-2026-005 — Geometric memory working-set sweep

- **თარიღი:** 2026-11-30
- **სტატუსი:** Draft / Preliminary — hosted result reproduced, not independently reviewed

## საკვლევი კითხვა

How do the same serial and OpenMP reduction methods behave as a fixed synthetic binary64 input grows from 24 MiB to 768 MiB, relative to the runner's reported L3 cache topology?

## რატომ არის ეს გაფართოება საჭირო

The earlier 96 MiB memory-backed experiment was smaller than the reported L3 capacity on both hosted runners (480 MiB and 260 MiB). Cache-resident execution was possible but not proven. A single working-set size therefore cannot reveal how the benchmark changes as nominal input size crosses the reported cache capacity.

The existing experiment allocates one aligned array and reuses it across serial and OpenMP naive, long-double and Neumaier methods. This extension reuses that executable and changes only the repeat count, keeping the cancellation pattern and method matrix constant.

## ფაქტები და ჰიპოთეზა

**FACT**
- The input pattern is repeated [2^53, 1, -2^53] in IEEE-754 binary64; its exact mathematical sum is the repeat count.
- Each triplet contains three 8-byte binary64 values, so the input byte count is repeat_count × 24.
- Linux documents cache level, type, size, shared_cpu_list and id as distinct sysfs attributes. The cache index number is not itself the cache level. The id identifies a cache instance; shared_cpu_list identifies logical CPUs sharing it. [Linux kernel sysfs ABI](https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-devices-system-cpu)
- OpenMP dynamic team-size adjustment can be disabled, but the benchmark still records observed team sizes rather than assuming the requested number was used. [OpenMP 6.0](https://www.openmp.org/spec-html/6.0/openmpse149.html)

**HYPOTHESIS**
As the resident input grows beyond the runner's reported L3 capacity, effective input throughput and relative method timing may change. The direction and size of any change are not assumed; cache topology, NUMA placement, cgroup limits, scheduling and runner contention may dominate.

## მეთოდი ან ექსპერიმენტის გეგმა

Four working sets use triplet counts divisible by 1, 2, 4 and 8:

| Label | Repeat count | Exact input bytes |
|---|---:|---:|
| 24 MiB | 1,048,576 | 25,165,824 |
| 96 MiB | 4,194,304 | 100,663,296 |
| 384 MiB | 16,777,216 | 402,653,184 |
| 768 MiB | 33,554,432 | 805,306,368 |

Each size uses the existing 15-case matrix: three serial baselines plus three OpenMP methods at 1, 2, 4 and 8 requested workers. Every case has one warm-up and five measured repetitions (75 measured runs per working set; 300 across the sweep).

The runner enumerates cache index directories for every CPU, reads level/type/size/shared_cpu_list/id, deduplicates repeated views only when explicit sharing metadata agrees, and accepts a nominal capacity only when exactly one level-3 Unified instance is identified. If there are multiple L3 instances (for example, per-socket caches) or no unambiguous entry, the L3 ratio is recorded as unknown rather than summing capacities.

The ratio is nominal working-set bytes divided by reported L3 capacity. It does not establish actual cache residency, cache misses, DRAM traffic or NUMA placement.

## წყაროები

1. Linux kernel sysfs ABI, CPU cache attributes: https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-devices-system-cpu
2. OpenMP API Specification 6.0, omp_set_dynamic: https://www.openmp.org/spec-html/6.0/openmpse149.html

## REPRODUCED RESULT

One exact-head GitHub-hosted Linux x86_64 run completed all four working sets and all embedded-report validation. The report is frozen at:

- Compressed result: data/noema-005/memory-working-set-sweep-run114-2026-11-30.json.gz.b64
- Manifest: data/noema-005/memory-working-set-sweep-run114-manifest-2026-11-30.json
- Exact tested head: d1db3b753ff62a5d30aebd8de37a13a787f1a5a2
- Workflow run: https://github.com/maisuradzee/bibmom/actions/runs/46359363565
- Artifact digest: sha256:f0d49cce21ca60b92559b2fb795ba77c049db989638732306e248e6a93dac401
- Raw JSON SHA-256: cdebbeb06532cbda27b51d1d810bb71196ed8c9a88a19c48f5e94626b585a1e7

The runner identified one 32 MiB level-3 Unified cache shared by CPUs 0–3. The nominal working-set ratios were 0.75, 3, 12 and 24. Serial/OpenMP naive reductions were incorrect in 0/5 and 0/20 runs; long-double and Neumaier were correct in 5/5 and 20/20 runs. Effective input throughput for the correct methods was broadly similar across the four sizes in this single hosted run. Eight requested OpenMP workers were observed, while the CPU set was 0–3; the cgroup CPU quota value was unavailable.

This is a REPRODUCED RESULT for one hosted environment and one synthetic cancellation fixture only. It does not prove cache residency, cache misses, DRAM traffic, DRAM bandwidth, NUMA behavior or general application performance. The first hosted execution validated its reports but failed to upload the artifact because the action input did not expand a shell variable; the upload path was corrected and the subsequent run preserved the artifact.

## შემოწმების სტატუსი

- Protocol and result schemas: implemented.
- Exact-head sweep runner and embedded-report validator: implemented.
- Mutation tests and sysfs cache-topology tests: implemented.
- First hosted execution: all four reports generated and the embedded-report validator passed; artifact upload failed because the action input used an unexpanded shell variable.
- Second exact-head execution: all four reports and embedded validations passed; artifact upload succeeded. The result is frozen in the repository as base64-encoded gzip and is reproduced by a dedicated Quality CI test.
- No cache-residency, cache-miss, DRAM-bandwidth or general performance claim is made.

## შემდეგი ნაბიჯები

1. Complete the exact-head four-size sweep and preserve the uploaded artifact plus SHA-256.
2. Reproduce the report hashes, source/runner/head provenance, medians, effective input throughput and correctness counts from the embedded raw samples.
3. Repeat on independently administered physical x86-64 and ARM64 hosts, with memory-controller/cache-miss counters and NUMA placement evidence where available.
4. Keep this material Preliminary until independent review and physical-host evidence exist.

## შეზღუდვები

- The cancellation fixture is synthetic and adversarial, not representative application data.
- A working set larger than reported L3 does not prove every access reaches DRAM.
- No memory-controller counters, cache-miss counters, NUMA placement trace or independent physical-host replication are included.
- Effective input throughput includes arithmetic, allocation, OpenMP runtime and scheduling overhead; it is not hardware DRAM bandwidth.
- Process peak RSS is whole-process and cannot be attributed to an individual method.
- Eight requested workers may be oversubscribed when the runner quota/affinity is below eight.
- No performance gain is assumed and no production algorithm recommendation follows from this sweep alone.
