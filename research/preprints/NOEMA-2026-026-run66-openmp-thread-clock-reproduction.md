# NOEMA-2026-026 — Run 66 native OpenMP compensated-reduction and thread-clock reproduction

- **ID:** NOEMA-2026-026
- **Status:** preliminary
- **Evidence status:** REPRODUCED RESULT for the exact synthetic fixture and recorded virtualized environment
- **Date / last updated:** 2026-11-28
- **Scope:** numerical summation; synthetic binary64 cancellation fixtures; one managed Linux x86-64 container
- **Author / preparation:** NOEMA research engineering record

## საკვლევი კითხვა

Does merging each OpenMP worker's complete Neumaier accumulator state preserve the exact sum on two deterministic cancellation fixtures across 1, 2 and 4 actual worker threads, and what runtime/memory evidence is available in the current constrained environment?

## ადამიანური სარგებელი და პრიორიტეტი

- **ვის ეხმარება:** scientific-computing teams whose climate, water, engineering or other numerical analyses depend on stable reductions.
- **სავარაუდო მასშტაბი:** potentially broad across parallel numerical software, but this run does not estimate the number of affected applications or users.
- **გადაუდებლობა:** medium, foundational reliability work; no immediate operational hazard or deployment decision is implied.
- **ზიანის/სარგებლის მექანიზმი:** loss of low-order information during parallel reduction can change numerical outputs; preserving compensated state can reduce this failure mode on suitable workloads.
- **წარმატების საზომი:** exact-reference agreement on predefined cancellation fixtures; observed worker counts; reproducible raw timing and memory provenance; later replication on physical x86-64 and ARM64.

## მოკლე შეჯამება

Run 66 measured 16 configurations and 320 repetitions. OpenMP Neumaier state merging returned the exact integer reference in 120/120 OpenMP runs; naive scalar partial sums returned it in 0/120. The experiment used one virtualized four-CPU-quota container and is not a general performance or accuracy proof.

## მტკიცებულების ეტიკეტები

- **FACT:** the fixture uses binary64 with a 53-bit significand; the integer reference 250,000 is exactly representable.
- **REPRODUCED RESULT:** the frozen raw result records 16 cases, 320 measured runs, exact Neumaier agreement 120/120, naive partial agreement 0/120, and requested 1/2/4 workers observed in every case. Raw samples and provenance are SHA-256 checked by the verifier.
- **INFERENCE:** the correction term must be retained when worker states are merged; summing only scalar partial sums loses information on these cancellation fixtures. This inference is limited to the tested input patterns.
- **HYPOTHESIS:** carrying the complete compensated state will remain more accurate than scalar partial merging on broader application distributions. It has not been tested here.
- **UNTESTED IDEA:** compare Pairwise, Binned and exact/superaccumulator reductions under the same native-thread, input-hash and timing protocol.

## არსებული ცოდნა და წყაროები

1. Higham (1993) analyses the accuracy of floating-point summation and the dependence of error on summation order and method. It supports the numerical-method context, not this implementation's benchmark result.
2. Ogita, Rump and Oishi (2005) analyse accurate summation and dot-product algorithms. It supports the use of compensated/error-free transformations as a research direction, not a claim that Run 66 is equivalent to every algorithm in that paper.

Both are peer-reviewed papers. Full citations and DOI links are listed below.

## მონაცემთა წარმოშობა და საჭიროებები

- **Data source / owner:** synthetic inputs generated deterministically by the committed C/OpenMP harness; no external or personal dataset.
- **Version / period / coverage:** Run 66, 2026-11-28; two fixed input layouts; 750,000 binary64 values per layout.
- **Acquisition / licence:** generated locally by original NOEMA code; no third-party dataset licence applies.
- **SHA-256 / manifest:** raw JSON SHA-256, gzip SHA-256, base64 artifact SHA-256, source SHA-256, runner SHA-256 and generated-input hashes are recorded in the Run 66 manifest.
- **Units / QA:** nanoseconds for timing samples; KiB for process peak RSS; exact integer reference 250,000; no detection limits or missing-data handling apply.
- **Transformations:** values are generated on the fly; triplet layout repeats [+2^53, +1, -2^53], grouped layout stores 250,000 positive 2^53 values, then 250,000 ones, then 250,000 negative 2^53 values. No observations were excluded.
- **Privacy:** no host name, CPU model, exact CPU IDs, process/thread IDs, personal data or credentials are persisted.
- **Still needed:** physical x86-64 and ARM64 devices, CPU affinity/NUMA control, hardware DRAM counters, resident-array workloads and independent numerical-method review.

## ჰიპოთეზა და კონკურენტი ახსნები

**Hypothesis:** preserving both the sum and correction from each worker will reduce cancellation error compared with merging scalar partial sums.

**Alternative explanations:** the observed difference may depend on the deliberately adversarial input order, this particular compiler/runtime, the fixed partitioning and the exact binary64 reference. A different workload, compiler, processor or merge tree may change both accuracy and runtime. A decisive follow-up compares Pairwise, Binned and exact accumulators over additional deterministic and application-derived distributions on independent architectures.

## შემოწმების მეთოდი

- **Protocol / measures:** two warmups and 20 measured repetitions per case; two layouts; serial naive, serial Neumaier, OpenMP naive scalar partials and OpenMP Neumaier state merge; 1/2/4 requested workers.
- **Code / command / base:** C source scripts/noema005_run66_openmp.c; runner scripts/run_noema005_run66_openmp.sh; base Main SHA aaa0c2ee716d803681e737167039fd24f569a63f (the exact base SHA recorded by PR #345). Reproduce with the runner's default arguments.
- **Environment:** GCC 14.2.0, -std=c11 -O2 -fopenmp -Wall -Wextra -Werror; x86-64 managed Linux container; five CPUs visible, four-core cgroup quota, hypervisor flag present; bare metal not verified.
- **Seed / repetitions / controls:** no random seed (deterministic generator); 2 warmups and 20 measured repetitions per case; serial naive and serial Neumaier are matching baselines.
- **Baseline / comparator:** OpenMP methods are compared with the matching serial algorithm for the same layout.
- **Timing:** CLOCK_MONOTONIC wall time and CLOCK_PROCESS_CPUTIME_ID process time are recorded for all cases. OpenMP cases additionally sum CLOCK_THREAD_CPUTIME_ID across workers for the parallel region. **Serial cases populate the field named `thread_cpu_sum_samples_ns` from process CPU elapsed time as a single-process proxy; they do not directly sample CLOCK_THREAD_CPUTIME_ID.** Do not compare serial proxy values with OpenMP per-worker thread-clock sums. Process CPU also includes allocation, thread setup and serial state merge.
- **Memory:** C getrusage process-wide high-water mark cross-checked with GNU time; input array is not resident.
- **Tolerance:** exact equality with the integer reference; no floating tolerance is used for the pass/fail result.
- **Exclusions / failed runs:** all 20 raw repetitions are retained; two serial process-clock samples and one OpenMP process-clock sample exceeded the four-core quota plus 0.25 outlier threshold. No sample was silently removed.
- **Provenance correction (Run 66 audit):** PR #345 records `aaa0c2ee716d803681e737167039fd24f569a63f` as its exact Main base; the original manifest value `4bb10babdb7f828db839bac7a8565f6d0dca85b3` was a stale pre-PR-344 baseline and is corrected here. The raw benchmark artifact, source file and measured values are unchanged.

## შედეგები და ინტერპრეტაცია

| Layout | Workers | Neumaier exact runs | Median wall speedup vs serial Neumaier |
|---|---:|---:|---:|
| Triplet order | 1 | 20/20 | 0.989x |
| Triplet order | 2 | 20/20 | 1.014x |
| Triplet order | 4 | 20/20 | 2.018x |
| Grouped cancellation | 1 | 20/20 | 0.874x |
| Grouped cancellation | 2 | 20/20 | 0.899x |
| Grouped cancellation | 4 | 20/20 | 1.689x |

Naive OpenMP scalar partial sums returned the exact result in 0/120 runs. The full Neumaier state returned it in 120/120 runs. The four-worker per-thread CPU/wall median ratio was about 3.99, consistent with the four-core cgroup quota. Process-wide peak RSS was 896 KiB and matched GNU time.

These results are descriptive for two synthetic fixtures in one virtualized environment. The speedup medians do not establish portable performance. The raw samples and timing outliers remain available in the frozen bundle.

## კონკურენტი ახსნები და დამოუკიდებელი გამეორება

- The exactness difference may be fixture-specific and may not generalise to other data distributions or merge trees.
- The speedup is affected by scheduling, quota, frequency and virtualisation; no CPU pinning or hardware counters were available.
- A second physical architecture has not independently repeated this result. Repeated samples within one process are not independent hardware replication.
- Physical x86-64 and ARM64 replication remains outstanding.

## ინოვაცია / პრაქტიკული გადაწყვეტა

- **Prototype:** OpenMP worker-local Neumaier (sum, correction) states, merged by adding both components into a final Neumaier accumulator.
- **Human benefit:** a potential numerical-reliability improvement for parallel scientific workloads.
- **Feasibility:** small C11/OpenMP prototype with deterministic fixtures and a raw-result verifier; integration into a production numerical library is not yet justified.
- **Safety / failure modes:** inaccurate reduction can propagate into scientific or engineering decisions. Do not replace production algorithms on this result alone; require independent reference calculations, application-specific tolerance analysis and review.
- **Rollback:** retain the existing reduction implementation and keep this prototype isolated until cross-platform evidence exists.
- **Next test:** physical x86-64 and ARM64 comparison of Neumaier, Pairwise, Binned and exact/superaccumulator methods, including native memory and DRAM counters.

## შეზღუდვები და გაურკვევლობები

- One managed Linux x86-64 virtualized container only; no bare-metal x86-64 or physical ARM64 replication.
- No CPU pinning, NUMA control, frequency control, hardware DRAM counters or representative application dataset.
- Only naive and Neumaier methods were measured; Pairwise, long double, Binned and exact/superaccumulator algorithms remain untested in this run.
- Peak RSS is a process-wide high-water mark, not per-method memory use. The generated-on-the-fly fixture has no resident input array.
- The synthetic cancellation patterns are deliberately adversarial and do not represent a general scientific workload.
- Raw timing outliers remain in the frozen data; no performance claim should be generalized from these medians.
- Independent numerical-method review and physical-device replication remain outstanding.

## დასკვნა

We reproduced an accuracy advantage for complete Neumaier state merging on two deterministic cancellation fixtures and verified the requested OpenMP worker counts. We did not establish general accuracy, portable speedup, bare-metal performance or production readiness. Pairwise, Binned, exact accumulators and independent physical-device replication remain open work.

## წყაროები

1. Nicholas J. Higham, “The Accuracy of Floating Point Summation,” SIAM Journal on Scientific Computing, 14(4), 783–799 (1993), https://doi.org/10.1137/0914050.
2. Takeshi Ogita, Siegfried M. Rump and Shin'ichi Oishi, “Accurate Sum and Dot Product,” SIAM Journal on Scientific Computing, 26(6), 1955–1988 (2005), https://doi.org/10.1137/030601818.

## ცვლილებების ისტორია

- 2026-11-28: Run 66 native OpenMP thread-clock experiment, frozen raw artifact, SHA-256 manifest, verifier and nine dedicated tests added; status remains Preliminary.
