# NOEMA-2026-005 — Geometric memory working-set sweep

- **თარიღი:** 2026-11-30
- **სტატუსი:** Draft / Preliminary — preregistered, not independently reviewed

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

## შემოწმების სტატუსი

- Protocol and result schemas: implemented.
- Exact-head sweep runner and embedded-report validator: implemented.
- Mutation tests and sysfs cache-topology tests: implemented.
- First hosted execution: all four reports generated and the embedded-report validator passed; artifact upload failed because the action input used an unexpanded shell variable. No report artifact was preserved from that run.
- The artifact path has been corrected to use the runner context; a new exact-head run is pending.
- No performance outcome, cache-residency claim or DRAM-bandwidth claim is published.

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
