# NOEMA-2026-005 — Run112 hosted memory-backed OpenMP reports (two-run reconciliation)

- **ID:** NOEMA-2026-005
- **თარიღი:** 2026-11-30
- **სტატუსი:** Preliminary — not independently peer reviewed
- **Scope:** numerical analysis · floating-point summation · OpenMP · cache context · reproducibility

## საკვლევი კითხვა

What do two GitHub-hosted x86-64 executions show when serial and OpenMP naive, long-double and Neumaier reductions process the same 96 MiB binary64 cancellation fixture, and do runner cache metadata justify a DRAM-bandwidth interpretation?

## მეთოდი ან ექსპერიმენტის გეგმა

Both reports use the same pinned C source SHA-256 `dd62d21e579c8baf6e1e13587362b48ef9e015d259ae8d90c6264200d56f34ac`, a 64-byte-aligned 96 MiB array, 12,582,912 binary64 values and 4,194,304 repetitions of the adversarial `[2^53, 1, -2^53]` triplet. Each report has 15 cases: three serial baselines plus three OpenMP methods at 1, 2, 4 and 8 workers. Each case has one warm-up and five measured repetitions.

- Run A: workflow `46352233519`, tested head `c726aadf0364a0172fca455a632c3886b411d3f4`.
- Run B: workflow `46353660683`, tested head `b416bc2bfd7c7b3323e25555c72a99e55e129896`.
- Both report an effective cpuset of `0-3` (four CPUs); eight OpenMP workers are oversubscribed.

## Correctness results

| Method | Run A | Run B |
|---|---:|---:|
| Serial naive | 0/5 | 0/5 |
| Serial long double | 5/5 | 5/5 |
| Serial Neumaier | 5/5 | 5/5 |
| OpenMP naive partials, four worker counts | 0/20 | 0/20 |
| OpenMP long double, four worker counts | 20/20 | 20/20 |
| OpenMP Neumaier-state, four worker counts | 20/20 | 20/20 |

These counts describe this synthetic cancellation fixture only. They are not a claim about representative scientific workloads or all floating-point inputs.

## Cache context and timing

| Metric | Run A (AWS x86-64) | Run B (Azure x86-64) |
|---|---:|---:|
| Runner-reported L3 | 480 MiB | 260 MiB |
| Input / reported L3 | 0.200 | 0.369 |
| 4-worker Neumaier median speedup vs serial | 6.068× | 2.147× |
| 4-worker effective input throughput | 17.230 GB/s | 18.655 GB/s |
| 8-worker Neumaier median speedup | 4.696× | 2.239× |
| 8-worker effective input throughput | 13.335 GB/s | 19.456 GB/s |

The 96 MiB input is smaller than the runner-reported L3 in both runs. Cache-resident execution is possible, not proven. The effective input-throughput metric includes algorithm/runtime overhead and is **not DRAM bandwidth**. No memory-controller counters were collected. The different runner families and different serial baselines make cross-run speedups descriptive, not portable performance claims.

## Reproduction correction

The second-run cache-context reproducer initially retained a hard-coded 480 MiB statement and a 0.2 ratio assertion from Run A. The raw Run B report reports 266240K (260 MiB), giving a 96 MiB / L3 ratio of approximately 0.36923. PR #514 changed the limitation text to derive the cache label from the report, made the ratio assertion derive from the input and parsed cache bytes, and removed the stale constant. The frozen second-run JSON and schema already contained the 260 MiB metadata.

## Evidence classification

- **FACT:** the two raw reports record the above runner metadata, cases and measured outcomes.
- **REPRODUCED RESULT:** report validators and the cache-context reproducer match the frozen JSON; PR #514 Quality CI and native x86-64/ARM64 checks passed.
- **INFERENCE:** the working set could be cache-resident; this is not a measured cache-hit rate.
- **HYPOTHESIS:** a controlled working-set sweep around L2/LLC/DRAM boundaries may explain the runner-to-run timing variation.
- **UNTESTED IDEA:** isolate each method in a separate process and repeat on at least two independently administered physical x86-64 and two ARM64 hosts with hardware counters where available.

## Limitations

- GitHub-hosted virtualized x86-64 runners only; no independent physical-host replication.
- One adversarial synthetic cancellation fixture.
- Five measured repetitions per case are exploratory, not a confidence interval.
- L3 capacity is runner-provided metadata, not an independent cache-capacity test.
- No memory-controller counters; no DRAM-bandwidth result.
- Whole-process peak RSS is not attributable to an individual algorithm.
- Eight workers exceed the four-CPU effective cpuset.
- Long-double precision is ABI/compiler dependent.

## წყაროები

- Run A report: `data/noema-005/run112-memory-report-2026-11-30.json`.
- Run B report: `data/noema-005/run112-memory-report-2026-11-30-b.json`.
- Run A cache context: `data/noema-005/run112-memory-cache-context-2026-11-30.json`.
- Run B cache context: `data/noema-005/run112-memory-cache-context-2026-11-30-b.json`.
- Reproducer: `scripts/reproduce_noema005_memory_cache_context_run512.py`.
- Literature: Higham (1993), https://doi.org/10.1137/0914050; Demmel & Hida (2003), https://doi.org/10.1137/S1064827502407627; Collange et al. (2015), https://doi.org/10.1016/j.parco.2015.09.001.

## შემდეგი ნაბიჯები

1. Add per-method process isolation and a working-set sweep below, near and above LLC size.
2. Record per-method RSS and runtime separately.
3. Execute the preregistered benchmark on independent physical x86-64 and ARM64 hosts.
4. Make a DRAM-bandwidth claim only with direct memory-controller or equivalent hardware evidence.


## შემოწმების სტატუსი

- Run A და Run B raw JSON report-ები და cache-context JSON-ები შენახულია.
- PR #514-ზე Quality CI, native x86-64/ARM64 და WRP reproduction წარმატებით შესრულდა.
- Frozen-result reproduction შემოწმებულია.
- დამოუკიდებელი ფიზიკური x86-64/ARM64 გამეორება ჯერ არ ჩატარებულა.
- კვლევა რჩება Preliminary; დამოუკიდებელი რეცენზია არ ჩატარებულა.
