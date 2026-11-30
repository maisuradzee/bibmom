# NOEMA-2026-078 — Preregistered independent physical-host benchmark for parallel summation

- **Date:** 2026-11-30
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

The deterministic matrix contains 160 correctness configurations and 240 performance configurations per host: 400 per host. Across the minimum four hosts, the preregistration requires at least 32,000 measured configuration-runs, plus 8,000 warm-ups. The validator reproduces these counts and rejects a record that claims execution, treats a VM as bare metal, silently enables fast-math, or marks literature-only algorithms as implemented.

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
- Process peak RSS is not per-algorithm memory. Per-thread accumulator bytes and isolated process measurements are required.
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
