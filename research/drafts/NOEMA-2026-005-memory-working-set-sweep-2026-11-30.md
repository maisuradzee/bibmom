# NOEMA-2026-005 — Geometric memory working-set sweep

- **Date:** 2026-11-30
- **Status:** draft / preregistered; no sweep outcome is claimed in this note
- **Experiment ID:** NOEMA-2026-005-MEMORY-002
- **Evidence boundary:** the input arithmetic and Linux sysfs attribute definitions are facts; the four-size hosted sweep is planned until its exact-head workflow artifact is validated.

## Research question

How do the same serial and OpenMP reduction methods behave as a fixed synthetic binary64 input grows from 24 MiB to 768 MiB, relative to the runner's reported L3 cache topology?

## Why this extension is needed

The earlier 96 MiB memory-backed experiment was smaller than the reported L3 capacity on both hosted runners (480 MiB and 260 MiB). Cache-resident execution was possible but not proven. A single working-set size therefore cannot reveal how the benchmark changes as nominal input size crosses the reported cache capacity.

The existing experiment already allocates one aligned array and reuses it across serial and OpenMP naive, long-double and Neumaier methods. This extension reuses that executable and changes only the repeat count, keeping the cancellation pattern and method matrix constant.

## FACT

- The input pattern is repeated [2^53, 1, -2^53] in IEEE-754 binary64; its exact mathematical sum is the repeat count.
- Each triplet contains three 8-byte binary64 values, so the input byte count is repeat_count × 24.
- Linux documents cache level, type, size and shared_cpu_list as distinct sysfs attributes. The cache index number is not itself the cache level; the implementation must discover level 3 and Unified type from the attributes rather than assume index3 is L3. [Linux kernel sysfs ABI](https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-devices-system-cpu)
- OpenMP dynamic team-size adjustment can be disabled, but the benchmark still records observed team sizes rather than assuming the requested number was used. [OpenMP 6.0](https://www.openmp.org/spec-html/6.0/openmpse149.html)

## HYPOTHESIS

As the resident input grows beyond the runner's reported L3 capacity, effective input throughput and relative method timing may change. The direction and size of any change are not assumed; cache topology, NUMA placement, cgroup limits, scheduling and runner contention may dominate.

## Preregistered design

Four working sets use triplet counts divisible by 1, 2, 4 and 8:

| Label | Repeat count | Exact input bytes |
|---|---:|---:|
| 24 MiB | 1,048,576 | 25,165,824 |
| 96 MiB | 4,194,304 | 100,663,296 |
| 384 MiB | 16,777,216 | 402,653,184 |
| 768 MiB | 33,554,432 | 805,306,368 |

Each size uses the existing 15-case matrix: three serial baselines plus three OpenMP methods at 1, 2, 4 and 8 requested workers. Every case has one warm-up and five measured repetitions (75 measured runs per working set; 300 across the sweep).

## Cache metadata correction

The existing runner used /sys/devices/system/cpu/cpu0/cache/index3/size as an L3 hint. That is not a safe identification rule: Linux exposes cache level and type as separate attributes, and cache index numbering is not guaranteed to map index3 to level 3. The revised runner enumerates cache index directories for every CPU, deduplicates repeated views only when shared_cpu_list and cache metadata agree, and accepts a capacity only when exactly one level-3 Unified instance is identified. If there are multiple L3 instances (for example, per-socket caches) or no unambiguous entry, the L3 ratio is recorded as unknown rather than summing capacities.

The ratio is nominal working-set bytes divided by reported L3 capacity. It does not establish actual cache residency, cache misses, DRAM traffic or NUMA placement.

## REPRODUCED RESULT status

No new result is claimed until the exact-head workflow artifact exists and:
- every embedded 15-case report passes the existing strict validator;
- report hashes, C-source SHA-256, runner SHA-256 and tested head SHA match;
- medians, effective input throughput and correctness counts reproduce from raw samples;
- host-context changes are recorded rather than silently pooled.

## Limitations

- The cancellation fixture is synthetic and adversarial, not representative application data.
- A working set larger than reported L3 does not prove every access reaches DRAM.
- No memory-controller counters, cache-miss counters, NUMA placement trace or independent physical-host replication are included.
- Effective input throughput includes arithmetic, allocation, OpenMP runtime and scheduling overhead; it is not hardware DRAM bandwidth.
- Process peak RSS is whole-process and cannot be attributed to an individual method.
- Eight requested workers may be oversubscribed when the runner quota/affinity is below eight.
- No performance gain is assumed and no production algorithm recommendation follows from this sweep alone.

## Next step

Run the exact-head four-size sweep on the hosted runner, archive its artifact digest and report SHA-256, then repeat on independently administered physical x86-64 and ARM64 hosts with memory-controller counters where available.
