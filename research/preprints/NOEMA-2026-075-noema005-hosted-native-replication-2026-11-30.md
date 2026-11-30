# NOEMA-2026-075 — Hosted x86-64/ARM64 replication of the native exact accumulator

- **Date:** 2026-11-30
- **Status:** Preliminary; hosted-runner experiment, not independent physical-host replication
- **Research stream:** NOEMA-2026-005
- **Pillars:** RESEARCH / INNOVATION
- **Workflow:** [Run 46327602977](https://github.com/maisuradzee/bibmom/actions/runs/46327602977)

## Research question

How do the existing C/OpenMP exact 40-limb accumulator, Neumaier compensation-state merge, long double, naive partial sums and pairwise reduction compare on two hosted CPU architectures for a fixed cancellation workload, and does the result remain consistent across requested thread counts?

## Method

The experiment used the exact C source from commit `e73f7f180cd426027892a788bbd90f8d5d8e7d23`, Git blob `50f3ef40ee5c28d56c643c0e9fe79992faf8c8a1`, SHA-256 `87891f16a425f5d79eb779fb8e2593c7f116da0cf550afd28f69044c4d6a6023`.

GitHub Actions ran the same source on:
- `ubuntu-24.04` / Linux x86-64;
- `ubuntu-24.04-arm` / Linux ARM64.

Each architecture ran two synthetic layouts, five methods, requested teams of 1/2/4/8, one warm-up and five measured repetitions. This yields 50 configurations and 250 measured reductions per architecture, 500 total. Each repeat contains three values and the exact expected sum is known.

Both jobs compiled with GCC 13.3.0. Both installed MPFR/GMP development libraries, verified MPFR 4.2.1, and passed the MPFR rounding and integer/Decimal oracle test suites. The C exact-accumulator self-test passed on both architectures.

The raw JSON reports are preserved as gzip files after public-boundary sanitization (raw timing and correctness samples are unchanged):
- `data/noema-005/run106-native-linux-x86_64.json.gz`
- `data/noema-005/run106-native-linux-arm64.json.gz`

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

Across serial and OpenMP configurations, exact superaccumulator and Neumaier-state methods matched the expected result in 100/100 runs each. Long double matched in 75/100 runs; naive and pairwise methods matched in 0/100 each.

These counts are specific to the two frozen cancellation layouts and their known expected sum. They are not a universal accuracy ranking.

## REPRODUCED RESULT — exact OpenMP timing

Speedup is the measured median wall time of the matching serial exact method divided by the OpenMP exact method median. Five samples were used for each configuration.

| Architecture | Layout | Workers | Median wall ms | Speedup |
|---|---|---:|---:|---:|
| x86-64 | triplet | 1 | 50.573 | 1.007 |
| x86-64 | triplet | 2 | 87.029 | 0.585 |
| x86-64 | triplet | 4 | 55.011 | 0.926 |
| x86-64 | triplet | 8 | 33.273 | 1.531 |
| x86-64 | grouped | 1 | 50.732 | 0.998 |
| x86-64 | grouped | 2 | 86.729 | 0.584 |
| x86-64 | grouped | 4 | 58.626 | 0.864 |
| x86-64 | grouped | 8 | 29.532 | 1.715 |
| ARM64 | triplet | 1 | 41.303 | 1.019 |
| ARM64 | triplet | 2 | 23.025 | 1.828 |
| ARM64 | triplet | 4 | 11.788 | 3.570 |
| ARM64 | triplet | 8 | 13.659 | 3.081 |
| ARM64 | grouped | 1 | 40.860 | 0.997 |
| ARM64 | grouped | 2 | 25.016 | 1.628 |
| ARM64 | grouped | 4 | 15.265 | 2.668 |
| ARM64 | grouped | 8 | 11.801 | 3.451 |

The x86-64 and ARM64 timing profiles differ. Requested 8-thread teams exceeded each runner's reported CPU count of four. Shared hosted runners and only five timing samples make the speedups exploratory; no universal speedup claim is made.

## INFERENCE

The difference between the reported long-double mantissa widths (64 versus 113 bits) is consistent with the observed difference in long-double accuracy on this cancellation fixture. This two-run experiment does not establish a universal causal rule for all compilers or CPUs.

The exact accumulator and Neumaier-state method both preserved the known result across all 100 tested configurations, but the exact accumulator's wall-time cost and scaling varied by architecture and worker count.

## HYPOTHESIS

On larger representative arrays, the relative runtime and memory costs of the exact accumulator and compensated-state reduction will depend strongly on the memory hierarchy, partitioning and merge overhead.

## UNTESTED IDEA

Add a deterministic Python/C differential harness over binary64 bit patterns, subnormals, ties-to-even, overflow boundaries and randomized partition/merge trees, then repeat on independently administered bare-metal x86-64 and ARM64 hosts.

## Limitations

- One GitHub-hosted virtual runner per architecture; no bare-metal or independently administered host replication.
- Synthetic cancellation fixtures only; no representative scientific application workload.
- Five timing repetitions per configuration are insufficient for broad performance generalization or strong confidence intervals.
- Eight requested workers exceeded the four-CPU count reported by each runner; oversubscription and shared-runner noise affect timing.
- Peak RSS is whole-process and cannot be attributed to an individual algorithm.
- The correctness result applies only to the two frozen layouts and known expected sum.
- No independent peer review has been completed. The record remains Preliminary.

## Sources

1. NOEMA native benchmark C source, pinned Git blob `50f3ef40ee5c28d56c643c0e9fe79992faf8c8a1`: https://github.com/maisuradzee/bibmom/blob/main/scripts/noema005_native_accumulator_benchmark.c
2. GitHub Actions native replication workflow, run 46327602977: https://github.com/maisuradzee/bibmom/actions/runs/46327602977
3. GNU MPFR 4.2.1 manual, rounding modes and correctly rounded results: https://mpfr.org/mpfr-4.2.1/mpfr.html
4. N. J. Higham, “The Accuracy of Floating Point Summation,” SIAM Journal on Scientific Computing 14(4), 783–799 (1993), DOI: https://doi.org/10.1137/0914050

## Publication decision

Preliminary only. The hosted runs and raw samples are reproducible and both MPFR/oracle suites passed, but physical-host replication, representative workloads, per-method memory measurements and independent peer review remain outstanding.
