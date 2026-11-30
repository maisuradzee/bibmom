# NOEMA-2026-075 — Hosted x86-64/ARM64 replication of the native exact accumulator

- **Date:** 2026-11-30
- **Status:** Preliminary; hosted-runner experiment, not independent physical-host replication
- **Research stream:** NOEMA-2026-005
- **Pillars:** RESEARCH / INNOVATION
- **Workflow:** [Run 46327602977](https://github.com/maisuradzee/bibmom/actions/runs/46327602977)

## Research question

How do the existing C/OpenMP exact 40-limb accumulator, Neumaier compensation-state merge, long double, naive partial sums and pairwise reduction compare on two hosted CPU architectures for a fixed cancellation workload, and does the result remain consistent across requested thread counts?

## Method

The experiment used the exact C source from commit `e73f7f180cd426027892a788bbd90f8d5d8e7d23`, Git blob `50f3ef40ee5c28d56c643c0e9fe79992faf8c8a1`, SHA-256 `87891f16a425f5d79eb779fb8e2593c7f116da0cf550afd28f69044c4d6a6023`. A second hosted repeat (workflow run `46328581751`, branch head `1fc4cb7ba703b66a336fac52cf3676759bd0443b`) used the same exact source blob and SHA-256.

GitHub Actions ran the same source on:
- `ubuntu-24.04` / Linux x86-64;
- `ubuntu-24.04-arm` / Linux ARM64.

Each architecture ran two synthetic layouts, five methods, requested teams of 1/2/4/8, one warm-up and five measured repetitions. Each workflow run yields 50 configurations and 250 measured reductions per architecture, 500 total. The same matrix was repeated in a second workflow run, giving 1,000 measured reductions across both runs. Each repeat contains three values and the exact expected sum is known.

Both jobs compiled with GCC 13.3.0. Both installed MPFR/GMP development libraries, verified MPFR 4.2.1, and passed the MPFR rounding and integer/Decimal oracle test suites. The C exact-accumulator self-test passed on both architectures.

The four raw JSON reports are preserved as gzip files after public-boundary sanitization (raw timing and correctness samples are unchanged):
- `data/noema-005/run106-native-linux-x86_64.json.gz`
- `data/noema-005/run106-native-linux-arm64.json.gz`
- `data/noema-005/run106-repeat-linux-x86_64.json.gz`
- `data/noema-005/run106-repeat-linux-arm64.json.gz`

The machine-readable summary is `data/noema-005/run106-native-summary-2026-11-30.json`; reproduce it with:

```bash
python scripts/reproduce_noema005_run106_native.py --check
python -m unittest discover -s tests -p 'test_noema005_run106_native_replication.py' -v
```

## FACT — runner metadata

| Field | Linux x86-64 | Linux ARM64 |
|---|---:|---:|
| Runner image | ubuntu-24.04 | ubuntu-24.04-arm |
| Reported CPU count | 4 | 4 |
| OpenMP version macro | 201511 | 201511 |
| `LDBL_MANT_DIG` | 64 | 113 |
| `sizeof(long double)` | 16 | 16 |
| Whole-process peak RSS | 17,356 KiB | 16,628 KiB |

The public raw reports retain coarse runner/architecture/compiler/runtime metadata and all timing/correctness samples, but omit ephemeral paths and detailed kernel/cloud-provider build strings. The process RSS is one whole-process peak after all methods; it is not a per-method memory measurement.

## REPRODUCED RESULT — accuracy on this fixture

| Method | x86-64 | ARM64 | Aggregate |
|---|---:|---:|---:|
| Serial naive | 0/10 | 0/10 | 0/20 |
| Serial long double | 5/10 | 10/10 | 15/20 |
| Serial pairwise | 0/10 | 0/10 | 0/20 |
| Serial Neumaier | 10/10 | 10/10 | 20/20 |
| Serial exact superaccumulator | 10/10 | 10/10 | 20/20 |
| OpenMP naive partials | 0/40 | 0/40 | 0/80 |
| OpenMP long double | 20/40 | 40/40 | 60/80 |
| OpenMP pairwise tree | 0/40 | 0/40 | 0/80 |
| OpenMP Neumaier state | 40/40 | 40/40 | 80/80 |
| OpenMP exact superaccumulator | 40/40 | 40/40 | 80/80 |

Across both hosted workflow runs, exact superaccumulator and Neumaier-state methods matched the expected result in 200/200 runs each. Long double matched in 150/200 runs; naive and pairwise methods matched in 0/200 each. Accuracy counts were identical between the two runs.

These counts are specific to the two frozen cancellation layouts and their known expected sum. They are not a universal accuracy ranking.

## REPRODUCED RESULT — exact OpenMP timing and repeatability

Speedup is the matching serial exact-method median wall time divided by the OpenMP exact-method median. Each value below is based on five timing samples per workflow run.

| Architecture | Layout | Workers | Run 1 speedup | Run 2 speedup |
|---|---|---:|---:|---:|
| x86-64 | triplet | 1 | 1.007 | 0.942 |
| x86-64 | triplet | 2 | 0.585 | 1.552 |
| x86-64 | triplet | 4 | 0.926 | 2.261 |
| x86-64 | triplet | 8 | 1.531 | 2.177 |
| x86-64 | grouped | 1 | 0.998 | 0.980 |
| x86-64 | grouped | 2 | 0.584 | 1.538 |
| x86-64 | grouped | 4 | 0.864 | 1.841 |
| x86-64 | grouped | 8 | 1.715 | 2.091 |
| ARM64 | triplet | 1 | 1.019 | 0.998 |
| ARM64 | triplet | 2 | 1.828 | 1.883 |
| ARM64 | triplet | 4 | 3.570 | 3.504 |
| ARM64 | triplet | 8 | 3.081 | 3.535 |
| ARM64 | grouped | 1 | 0.997 | 0.999 |
| ARM64 | grouped | 2 | 1.628 | 1.582 |
| ARM64 | grouped | 4 | 2.668 | 2.774 |
| ARM64 | grouped | 8 | 3.451 | 3.187 |

Across the two hosted runs, the maximum ratio between matching worker/layout speedups was 2.653× on x86-64 and 1.147× on ARM64; median absolute speedup differences were 0.961 and 0.086 respectively. The x86-64 timings therefore varied substantially between hosted runs, while the ARM64 timings were more stable in this small sample. The cause was not measured. Shared-runner contention, CPU frequency and scheduling are plausible confounders, not established explanations.

Requested 8-thread teams exceeded the four-CPU count reported by each runner. These hosted timing results are exploratory and do not support a universal speedup claim.

## INFERENCE

The difference between the reported long-double mantissa widths (64 versus 113 bits) is consistent with the observed difference in long-double accuracy on this cancellation fixture. Accuracy was stable across the two runs. The timing repeat shows that hosted-runner performance can vary materially, especially on x86-64; the experiment does not identify the cause or establish a universal platform rule.

The exact accumulator and Neumaier-state method both preserved the known result across all 100 tested configurations, but the exact accumulator's wall-time cost and scaling varied by architecture and worker count.

## HYPOTHESIS

On larger representative arrays, the relative runtime and memory costs of the exact accumulator and compensated-state reduction will depend strongly on the memory hierarchy, partitioning and merge overhead.

## UNTESTED IDEA

Add a deterministic Python/C differential harness over binary64 bit patterns, subnormals, ties-to-even, overflow boundaries and randomized partition/merge trees, then repeat on independently administered bare-metal x86-64 and ARM64 hosts.

## Limitations

- Two GitHub-hosted virtual runs per architecture from the same provider; no bare-metal or independently administered host replication.
- Synthetic cancellation fixtures only; no representative scientific application workload.
- Five timing repetitions per configuration per run (ten across two runs) are insufficient for broad performance generalization or strong confidence intervals.
- Eight requested workers exceeded the four-CPU count reported by each runner; oversubscription and shared-runner noise affect timing.
- Peak RSS is whole-process and cannot be attributed to an individual algorithm.
- The correctness result applies only to the two frozen layouts and known expected sum.
- Run-to-run speedup variation was substantial on x86-64; shared-host contention, CPU frequency and scheduling are plausible confounders but were not measured.
- No independent peer review has been completed. The record remains Preliminary.

## Sources

1. NOEMA native benchmark C source, pinned Git blob `50f3ef40ee5c28d56c643c0e9fe79992faf8c8a1`: https://github.com/maisuradzee/bibmom/blob/main/scripts/noema005_native_accumulator_benchmark.c
2. GitHub Actions native replication workflow, run 46327602977: https://github.com/maisuradzee/bibmom/actions/runs/46327602977
3. Second hosted repeat, run 46328581751: https://github.com/maisuradzee/bibmom/actions/runs/46328581751
4. GNU MPFR 4.2.1 manual, rounding modes and correctly rounded results: https://mpfr.org/mpfr-4.2.1/mpfr.html
5. N. J. Higham, “The Accuracy of Floating Point Summation,” SIAM Journal on Scientific Computing 14(4), 783–799 (1993), DOI: https://doi.org/10.1137/0914050

## Publication decision

Preliminary only. The hosted runs and raw samples are reproducible and both MPFR/oracle suites passed, but physical-host replication, representative workloads, per-method memory measurements and independent peer review remain outstanding.


## Run108 — deterministic C/Python accumulation differential result

**REPRODUCED RESULT:** a new C harness includes the pinned native accumulator implementation and compares its signed 2,560-bit accumulator state with a Python exact-rational reference built from Fraction. The same deterministic suite ran on GitHub-hosted Linux x86-64 and ARM64 in native workflow run [46333862252](https://github.com/maisuradzee/bibmom/actions/runs/46333862252); both jobs passed.

- 74 deterministic input vectors: 10 explicit fixtures (cancellation, minimum subnormal, signed zero, ties-to-even, finite cancellation and overflow) plus 64 seeded random finite-binary64 vectors.
- Four partition counts per vector: 1, 2, 4 and 8 shards, giving 296 vector/partition configurations per architecture.
- Each configuration compared the serial accumulator and forward, reverse and balanced shard-merge states against the exact Fraction sum in 2^-1074 integer units, then compared all four rounded binary64 bit patterns.
- Non-finite input rejection was checked separately.
- The existing MPFR 4.2.1 full-width converter oracle also passed on both hosted architectures in the same workflow.

The new harness tests deterministic partition/merge-tree correctness in a serial test process; it does not itself create OpenMP threads. Actual OpenMP team-size/timing measurements remain in the Run106 native benchmark. Both workflow jobs are GitHub-hosted runners from the same provider, not independent physical machines.

**Exact tested head:** f8cc00a94bdd67f7b36a718ae8cd820a34068a2f.


## Run109 — actual OpenMP partition execution with exact Python reference

**REPRODUCED RESULT:** the differential harness was extended to execute real OpenMP parallel regions rather than constructing shards serially. Each thread accumulates into a private 2,560-bit exact state. Two OpenMP schedules are exercised: `schedule(static)` and `schedule(static, 1)`. The harness records the runtime-reported team size and requires at least one multi-thread team on each hosted architecture.

- 74 deterministic finite-binary64 vectors: 10 explicit edge fixtures plus 64 seeded random vectors.
- Requested team sizes: 1, 2, 4 and 8.
- Two schedules per requested team size: contiguous static and cyclic static-chunk-1.
- 592 schedule/team/vector cases per architecture (74 × 4 × 2), on hosted Linux x86-64 and ARM64.
- For every case, each thread updates its own exact accumulator concurrently. After the parallel region, serial, forward, reverse and balanced merges are compared with the exact Python `Fraction` sum in 2^-1074 integer units; all four final binary64 bit patterns must match.
- The test rejects non-finite inputs and verifies that the OpenMP runtime actually created a team larger than one thread on each architecture.
- Native workflow [46339498599](https://github.com/maisuradzee/bibmom/actions/runs/46339498599) passed on both hosted architectures. The new OpenMP differential test passed on both; the quality workflow [46339498602](https://github.com/maisuradzee/bibmom/actions/runs/46339498602) and WRP reproduction [46339498814](https://github.com/maisuradzee/bibmom/actions/runs/46339498814) also passed.

This is a real concurrent OpenMP correctness test, not a new performance benchmark. The merge permutations occur after the parallel accumulation region. The exact thread counts are runtime-reported and are not frozen as a portability invariant; only a multi-thread team and `actual <= requested` are required. Hosted runners are supplied by the same CI provider, not independently administered physical machines.

## Run109 limitations and next experiment

The new test still uses synthetic finite-binary64 vectors, not representative scientific or water-quality workloads. It does not measure per-thread memory, NUMA locality, cache traffic, CPU affinity, or algorithm-specific runtime. The next experiment should compare exact, Neumaier and pairwise reductions on independently provisioned physical x86-64 and ARM64 systems, pin CPU affinity, report actual team size and NUMA topology, measure per-method memory, and include a direct MPFR-based result oracle for boundary-focused vectors.

**Exact tested head:** `18b006f698c6e2b7c1ca0a3aac0822e2bfca20cb`.


## Run109 exact-head repeat — observed OpenMP team sizes

The final code head `7abb9cd869f2fefefc3cb3217f735d75aaed54aa` was revalidated after adding CI log output for runtime-reported team sizes. On both hosted Linux x86-64 and ARM64, the native workflow observed exactly 1, 2, 4 and 8 actual threads for each of `schedule(static)` and `schedule(static, 1)`. All 592 schedule/team/vector cases per architecture passed; Quality CI (1,572 tests, one optional skip) and the AquaSignal WRP reproduction also passed at this exact head. Sources: [native workflow 46339833690](https://github.com/maisuradzee/bibmom/actions/runs/46339833690), [Quality CI 46339833599](https://github.com/maisuradzee/bibmom/actions/runs/46339833599), [WRP reproduction 46339833563](https://github.com/maisuradzee/bibmom/actions/runs/46339833563).

This remains a hosted correctness result, not a performance benchmark or independent bare-metal replication. Merge operations are serial after the parallel accumulation region.
