# NOEMA-2026-035 — Second KVM-guest reproduction of native OpenMP reduction algorithms

- **Status:** Preliminary
- **Portfolio stream:** NOEMA-2026-005
- **Date:** 2026-11-29
- **Evidence labels:** FACT / REPRODUCED RESULT / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

Does the exact Run 73 C/OpenMP reduction source reproduce its numerical-accuracy pattern on a second managed KVM guest reporting a different Intel Xeon model, and do 8 workers improve median wall time over 4 workers under a four-CPU-equivalent quota?

## Human benefit

Numerical pipelines must not silently change answers when work is partitioned across CPU threads. A second guest run can test whether the observed algorithm behaviour is tied only to one reported virtual CPU model. It does not establish production suitability.

## Method

- Reused the exact \`scripts/noema005_run73.c\` source; SHA-256 \`276582451f916bf5aa0aa04d7ec880c6e695611280508aca9224e8ed039fb941\`.
- GCC 14.2.0; \`-O3 -std=c11 -Wall -Wextra -Werror -fopenmp -ffp-contract=off -fno-fast-math\`.
- 4,194,304 binary64 values (32 MiB); deterministic interleaved and grouped cancellation layouts.
- Naive, Kahan, Neumaier full-state merge, platform \`long double\`, and recursive pairwise algorithms.
- Requested and verified actual OpenMP team sizes 1, 2, 4 and 8; 2 warmups and 20 timed reductions per configuration.
- 40 configurations and 800 timed reductions. Timing used \`CLOCK_MONOTONIC_RAW\` and includes OpenMP team creation/join.
- Environment reported Linux x86-64, KVM, Intel Xeon Platinum 8573C, five visible logical CPUs, one NUMA node, four CPU-equivalents cgroup quota and 4 GiB memory limit. CPU affinity was 0–4. Eight workers were oversubscribed relative to the quota.

## Results

| Algorithm | Exact results | Total | Exact rate |
|---|---:|---:|---:|
| Naive | 0 | 160 | 0% |
| Kahan | 40 | 160 | 25% |
| Neumaier full state | 160 | 160 | 100% |
| \`long double\` | 120 | 160 | 75% |
| Recursive pairwise | 0 | 160 | 0% |

The exact-count matrix matches Run 73's frozen result on a different guest-reported CPU model. This is a second KVM-guest reproduction; it is not proof that the physical host is independent.

Neumaier 8-worker / 4-worker median wall-time ratios were 0.953832 for interleaved input and 1.014561 for grouped input. Thus 8 workers were about 4.6% faster in one fixture and about 1.5% slower in the other. The other algorithms also showed mixed ratios. These are descriptive medians from 20 repetitions, not confidence intervals. The four-CPU quota makes 8-worker results an oversubscription diagnostic, not a recommendation.

Process maximum RSS was 96,396 KiB for each run. This is process high-water RSS, not per-thread memory or DRAM bandwidth. No hardware DRAM counters were available.

## Evidence classification

- **FACT:** 40 configurations and 800 timed reductions ran; every requested OpenMP team size matched the actual team size.
- **REPRODUCED RESULT:** The exact-count matrix (0/160 naive, 40/160 Kahan, 160/160 Neumaier, 120/160 \`long double\`, 0/160 pairwise) matches Run 73.
- **INFERENCE:** On these two deterministic cancellation layouts, carrying each worker's Neumaier compensation into a compensated merge was robust across the two guest-reported CPU models tested.
- **HYPOTHESIS:** The accuracy advantage will persist across a broader family of cancellation-heavy arrays and real scientific workloads.
- **UNTESTED IDEA:** Add binned and exact/superaccumulator methods; run on bare-metal x86-64 and physical ARM64; add CPU pinning, repeated process-level batches, confidence intervals and hardware DRAM counters.

## Frozen artifacts and verification

- C source: \`scripts/noema005_run73.c\`
- Runner: \`scripts/run_noema005_run75.py\`
- Raw gzip payload (base64 text wrapper): \`data/noema-005/raw/run75-independent-kvm-openmp-raw-2026-11-29.json.gz.base64\`
- Derived gzip payload (base64 text wrapper): \`data/noema-005/run75-independent-kvm-openmp-derived-2026-11-29.json.gz.base64\`
- Manifest: \`data/noema-005/run75-independent-kvm-openmp-manifest-2026-11-29.json\`
- Schemas: \`data/noema-005/run75-independent-kvm-openmp-{raw,derived,manifest}.schema.json\`
- Reproduction command: \`python scripts/run_noema005_run75.py --check\`

Key hashes:

- Source SHA-256: \`276582451f916bf5aa0aa04d7ec880c6e695611280508aca9224e8ed039fb941\`
- Runner SHA-256: \`df903374c24c2ba6f5135bb41a4cb382491288c9794a15b247ed6978d3701a66\`
- Binary SHA-256: \`9e7777ab1f6d0d9793e75e0dc4f00d124e8097b7a06ddd089f9dee920ab07dea\`
- Raw gzip SHA-256: \`28d7b0f515dd55c774c7bf67a979c9ff258406b1862b8c29d44b78fc1d410675\`
- Raw uncompressed SHA-256: \`f2731d4f9cd3f0515aed310b65ef15da9fb3c03e5e04abe36eeca2aa1581b133\`
- Derived gzip SHA-256: \`e8ab5e0dc9a021cc691d56ca37242877164a8b0c75e7c7dfb6f49b1fe6838bf9\`
- Derived uncompressed SHA-256: \`6e2ab4a7d56c9eff461655fd5445f1ed7f61344dc292a58326c21ec408178489\`

## Sources

1. Higham, N. J. (1993). The Accuracy of Floating Point Summation. *SIAM Journal on Scientific Computing*, 14(4), 783–799. https://doi.org/10.1137/0914050
2. Ogita, T., Rump, S. M., & Oishi, S. (2005). Accurate Sum and Dot Product. *SIAM Journal on Scientific Computing*, 26(6), 1955–1988. https://doi.org/10.1137/030601818
3. OpenMP Architecture Review Board. (2015). *OpenMP API Specification 4.5*. https://www.openmp.org/wp-content/uploads/openmp-4.5.pdf
4. NOEMA-2026-033 Run 73 frozen experiment, reproduced on a second guest-reported CPU model. https://github.com/maisuradzee/bibmom/blob/main/research/preprints/NOEMA-2026-033-noema005-openmp-algorithm-comparison-2026-11-29.md

## Limitations

This remains a synthetic, virtualized experiment. The guest CPU model is reported by the hypervisor and does not prove a distinct physical host. There is no bare-metal x86-64 or physical ARM64 result, no production dataset, no binned/exact accumulator, no CPU pinning/frequency locking, no NUMA variation, no hardware DRAM counter and no independent external review. Timing is descriptive and includes team startup. \`long double\` is ABI-dependent. No production algorithm was changed. This record remains Preliminary.
