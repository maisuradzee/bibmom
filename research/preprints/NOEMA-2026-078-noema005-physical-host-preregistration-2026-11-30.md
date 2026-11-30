# NOEMA-2026-078 — Preregistered independent physical-host benchmark for parallel summation

- **Date:** 2026-11-30 · **Version:** 1.1
- **Status:** Preliminary; preregistered protocol only, not executed or independently peer-reviewed
- **Research stream:** NOEMA-2026-005
- **Pillars:** RESEARCH / INNOVATION
- **Protocol:** data/noema-005/physical-host-benchmark-preregistration-2026-11-30.json

## Research question

How do the repository's exact 40-limb, Neumaier, pairwise, long-double and naive OpenMP reductions compare for correctness, reproducibility, runtime and memory on independently administered bare-metal x86-64 and ARM64 hosts?

## Human benefit

A defensible comparison can prevent numerical results from depending silently on thread count, reduction tree or machine-specific extended precision. This matters for reproducible scientific and engineering computations. No application-level health, safety or economic benefit is claimed from this benchmark alone.

## FACT — peer-reviewed algorithm literature

1. **Higham (1993), “The Accuracy of Floating Point Summation,” SIAM Journal on Scientific Computing 14(4), 783–799, DOI 10.1137/0914050.** The paper analyses rounding error in floating-point summation and provides the numerical-analysis basis for separating conditioning from algorithmic error.
2. **Demmel and Hida (2003), “Accurate and Efficient Floating Point Summation,” SIAM Journal on Scientific Computing 25(4), 1214–1248, DOI 10.1137/S1064827502407627.** The paper studies wider-accumulator approaches and their accuracy under stated assumptions, including gradual underflow, no overflow and round-to-nearest.
3. **Rump (2009), “Ultimately Fast Accurate Summation,” SIAM Journal on Scientific Computing, DOI 10.1137/080738490.** FastAccSum targets faithful rounding; FastPrecSum targets a result as if computed in K-fold precision. Faithful rounding is not the same claim as always returning the correctly rounded exact sum.
4. **Collange, Defour, Graillat and Iakymchuk (2015), “Numerical Reproducibility for the Parallel Reduction on Multi- and Many-Core Architectures,” Parallel Computing 49, 83–97, DOI 10.1016/j.parco.2015.09.001.** Their multi-level approach combines vectorized filtering with a high-radix carry-save superaccumulator to target correctly rounded parallel sums.
5. **Ahrens, Demmel and Nguyen (2020), “Algorithms for Efficient Reproducible Floating Point Summation,” ACM Transactions on Mathematical Software 46(3), DOI 10.1145/3389360.** The paper describes a binned reproducible accumulator and parallel reduction designed to make results independent of summation order. Reproducibility alone must not be conflated with a proof of correct rounding.
6. **Dmitruk and Stpiczyński (2023), “Improving Accuracy of Summation Using Parallel Vectorized Kahan's and Gill-Møller Algorithms,” Concurrency and Computation: Practice and Experience 35(23), e7763, DOI 10.1002/cpe.7763.** Their study reports AVX-512/OpenMP vectorized compensated methods, improved accuracy over ordinary summation, and method-dependent performance/precision trade-offs.

## INFERENCE — compare guarantees separately

The literature describes different targets: conventional error reduction, compensated summation, faithful rounding, order-independent reproducibility, and correctly rounded exact summation. These are not interchangeable. The benchmark therefore records exactness, reproducibility, runtime and memory as separate dimensions. A compensated result is not labelled correctly rounded without a proof; a reproducible result is not assumed to be exact.

## REPRODUCED RESULT — protocol validator

The public protocol and closed JSON Schema define:
- five algorithms already present in the pinned native benchmark;
- four literature comparators not yet implemented in that native matrix;
- four correctness fixture classes and three performance workloads;
- two input sizes, four requested thread counts and two OpenMP schedules;
- two independently administered bare-metal hosts per architecture (x86-64 and ARM64);
- five warm-ups and twenty measured repetitions per configuration;
- exact Python Fraction and MPFR 4.2.1 oracles;
- recorded compiler, flags, FMA support, rounding mode, actual OpenMP team size, affinity, NUMA and long-double properties.

Version 1.0 originally counted 160 correctness plus 240 performance configurations (400 per host). The Run111 source-contract audit found that the third workload, `resident_array`, was not implemented by the pinned C executable. Those original counts are superseded by protocol revision 2: 160 correctness plus 160 source-backed performance configurations (320 per host), 25,600 measured runs and 6,400 warm-ups across the minimum four hosts. The revised validator also checks the exact source Git blob and SHA-256, workload names, and the prohibition on unsupported memory-bandwidth claims.

Reproduce:

```bash
python scripts/validate_noema005_physical_host_preregistration.py
python -m unittest discover -s tests -p 'test_noema005_physical_host_preregistration.py' -v
```

This is a reproduction of the preregistration contract and configuration arithmetic, not a benchmark execution.

## HYPOTHESIS

The exact 40-limb method should provide the strongest correctness guarantee in the primary matrix but may incur different per-thread state and merge costs from compensated or binned methods. The relative runtime and memory trade-offs are expected to vary with input size, exponent distribution, architecture and OpenMP schedule. These expectations remain untested.

## UNTESTED IDEA

Implement a binned reproducible accumulator and add Kahan/Gill-Møller as separately reviewed comparators, then run the preregistered physical-host protocol. No candidate algorithm is represented as implemented by this record.

## Protocol and limitations

- Baseline C source is pinned by Git blob and SHA-256 in the JSON record.
- The host matrix excludes virtual machines and containers from bare-metal replication.
- Each architecture requires two independently administered physical hosts with distinct CPU models.
- Requested team sizes above physical-core capacity are marked not applicable, not silently oversubscribed.
- Report host-specific medians and IQR; do not pool hosts. Any cross-host interval must predeclare its bootstrap method and resample hosts as the unit.
- The current executable emits one whole-process peak RSS after all cases; it cannot compare per-algorithm memory. A dedicated per-method process and method-specific allocation measurement are required.
- No physical-host run was executed in this run. Existing GitHub-hosted CI runs remain hosted-runner evidence only.
- Candidate Kahan, Gill-Møller, binned and FastAccSum implementations remain outside the current native primary matrix.
- The protocol is not independently peer-reviewed.

## Sources

- Higham 1993: https://doi.org/10.1137/0914050
- Demmel and Hida 2003: https://doi.org/10.1137/S1064827502407627
- Rump 2009: https://doi.org/10.1137/080738490
- Collange et al. 2015: https://doi.org/10.1016/j.parco.2015.09.001
- Ahrens et al. 2020: https://doi.org/10.1145/3389360
- Dmitruk and Stpiczyński 2023: https://doi.org/10.1002/cpe.7763

## Publication decision

Preliminary only. Independent physical-host execution, candidate algorithm implementations, per-method memory measurements and independent peer review remain outstanding.


## Run111 source-contract audit and protocol revision 2 — 2026-11-30

A direct inspection of the exact C source blob pinned by the preregistration found a mismatch between the original protocol and the executable:

- The C benchmark implements two layouts: `triplet_order` and `grouped_cancellation`.
- Each value is generated on demand by `value_at()`; the benchmark does not allocate or scan a resident input array.
- `pairwise_array()` merges the small per-worker partial-sum array; it is not a memory-backed input workload.
- The executable reports one `getrusage(RUSAGE_SELF)` peak RSS after all cases. It does not isolate each algorithm in its own process and cannot support per-algorithm peak-RSS comparisons.
- Consequently, the previous `resident_array` workload and `effective_memory_bandwidth_bytes_per_s` metric were not supported by the pinned source.

The protocol is corrected rather than treating those capabilities as implemented. The active performance matrix now contains only the two source-backed layouts, with repeat counts mapped exactly to 1,048,575 and 16,777,215 generated elements. The revised deterministic matrix is 160 correctness plus 160 performance configurations per host: **320 configurations per host**, **25,600 measured runs** and **6,400 warm-ups** across the minimum four physical hosts.

The protocol now reports generated-input throughput and whole-process peak RSS only. It explicitly prohibits DRAM-bandwidth claims and per-algorithm memory comparisons. Cache hierarchy and LLC metadata are collected for context, not as proof of memory traffic. A true resident-array/DRAM experiment is deferred until an input-array kernel, per-method process isolation, memory accounting and source-bound tests are implemented.

The new source-contract validator checks the C layout names and `VALUES_PER_REPEAT` constant against the preregistration. The frozen summary and tests reproduce the revised configuration arithmetic. **No physical-host benchmark was executed in this run.**

Reproduce:

```bash
python scripts/validate_noema005_physical_host_preregistration.py
python -m unittest discover -s tests -p 'test_noema005_physical_host_preregistration.py' -v
```

### Evidence classification

- **FACT:** the pinned C source contains two layouts and computes samples through `value_at()`; its single peak-RSS output is emitted after the full case matrix.
- **REPRODUCED RESULT:** the source-contract validator and frozen count summary reproduce the corrected 320-case/host matrix and reject resident-array or memory-bandwidth overclaims.
- **INFERENCE:** runtime results from this executable describe its generated-input reduction workload, not a DRAM streaming benchmark.
- **HYPOTHESIS:** exact accumulation may have different runtime and state costs across architectures and layouts; this remains untested on independent physical hosts.
- **UNTESTED IDEA:** implement a dedicated resident-array benchmark with per-algorithm process isolation and validated memory-traffic measurement before reporting DRAM bandwidth.

**Status remains Preliminary and preregistered-not-executed.** Independent physical hosts and independent peer review remain outstanding.
