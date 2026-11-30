# NOEMA-2026-088 — OpenMP wait policy and process CPU-clock attribution

**Status:** Preliminary  
**Version:** 1.0  
**Date:** 2026-11-30  
**Research stream:** NOEMA-005 — numerical accuracy and parallel reductions

## Research question

Can persistent OpenMP worker activity after a parallel region contaminate a process-wide CPU-time measurement taken around a later serial case, and does explicitly requesting the OpenMP PASSIVE wait policy reduce that contamination on the tested runtime?

## Human and scientific benefit

A benchmark can report misleading per-algorithm CPU utilization or speedup when background worker threads consume CPU outside the measured algorithm loop. Correct attribution matters when comparing compensated reductions, choosing thread counts, estimating compute cost, and deciding whether an algorithm is suitable for constrained scientific or public-service infrastructure.

## Evidence and method

### Run125 full counterbalanced sweep

The Run125 workflow completed the preregistered MEMORY-004 four-size sweep on one Azure-hosted x86-64 GitHub Actions runner:

- 24, 96, 384 and 768 MiB working sets;
- 15 cases per working set;
- five measured repetitions per case;
- 300 measured runs total;
- counterbalanced round offsets [0, 4, 8, 12, 1];
- protocol revision 2 with the process CPU interval nested inside the wall-clock interval.

The exact tested head was `648e268d51d47e0221c7ed5afc17bf29d8a5f63e`; workflow run 46420925247; artifact 15379630715. The raw result is frozen and SHA-256 verified by `scripts/reproduce_noema005_run125_counterbalanced_sweep.py`. The three manifest-listed benchmark sources are also frozen under `data/noema-005/frozen-sources/run125/`; the reproducer verifies each file's SHA-256 against the exact tested-head manifest before analyzing the result.

Sample-level re-analysis found:

- 36 of 60 serial samples had process CPU time more than 1.05 times the calling-thread CPU time;
- the median serial process/thread CPU ratio was approximately 1.295, with a maximum approximately 3.696;
- 8 of 300 process-CPU/wall ratios exceeded the 4.05 diagnostic threshold, with a maximum approximately 7.053;
- no worker-loop CPU-sum/wall sample exceeded 4.05; the maximum was approximately 3.989.

The nested timing-window correction therefore fixed the earlier start/end ordering defect, but did not make process-wide CPU time a clean per-case measure. The process clock counts every thread in the process, while worker-local clocks cover only the reduction loop body. The Run125 workflow and runner did not explicitly set or record `OMP_WAIT_POLICY`; its effective runtime value is unknown.

The 4-worker speedups are descriptive single-runner values only: long-double approximately 4.167–4.278× and Neumaier-state approximately 2.246–2.383× across the four working sets. They are not used as portable recommendations because serial wall-time cases may be affected by background worker activity.

### Local ACTIVE/PASSIVE probe

A separate diagnostic C program created an actual four-thread OpenMP team, then measured a serial loop with three clocks: CLOCK_MONOTONIC, CLOCK_PROCESS_CPUTIME_ID and CLOCK_THREAD_CPUTIME_ID. Ten alternating pairs were run, first with OMP_WAIT_POLICY=ACTIVE and then PASSIVE in a fresh child process.

Environment: x86-64 container, GCC 14.2.0, GNU libgomp, OpenMP macro 201511, visible cpuset count 5 and CPU quota equivalent to four cores. Physical-host identity was not independently verified.

Observed frozen result:

| Requested policy | Process CPU / wall median | Range | Main-thread CPU / wall median |
|---|---:|---:|---:|
| ACTIVE | 3.689× | 3.264–3.941× | 1.000× |
| PASSIVE | 1.000× | 0.992–1.001× | 1.000× |

All 20 child runs created four actual OpenMP threads and produced the same checksum. The raw samples and source hash are stored in `data/noema-005/openmp-wait-policy-probe-local-2026-11-30.json`.

## Evidence classification

- **FACT:** Linux CLOCK_PROCESS_CPUTIME_ID accounts for CPU time consumed by all process threads; CLOCK_THREAD_CPUTIME_ID measures the calling thread. See the Linux man-pages reference below. The current OpenMP 6.1 primary specification is also listed in the portfolio source metadata: https://www.openmp.org/spec-html/6.1/openmpsu20.html.
- **FACT:** The current OpenMP 6.1 specification (November 2026), §4.3.3, defines OMP_WAIT_POLICY as a hint that a compliant implementation may or may not follow. ACTIVE waiting native threads may consume processor cycles; PASSIVE threads should mostly not consume them; the details remain implementation-defined. OpenMP 5.2 §21.2.3 documented the same core limitation.
- **REPRODUCED RESULT:** Run125's frozen 300-sample result contains 36/60 serial process/thread-clock excesses and 8/300 process-CPU/wall threshold exceedances despite the corrected nested timing window.
- **REPRODUCED RESULT:** On one GCC/libgomp container, ten alternating ACTIVE/PASSIVE pairs yielded a 3.689× versus 1.000× median process-CPU/wall ratio while the main-thread clock remained near 1.000×.
- **INFERENCE:** Persistent OpenMP workers spinning or otherwise consuming CPU after a parallel region are a plausible explanation for the Run125 serial-case process-clock excess. The exact GitHub runner wait policy was not recorded, so this cause is not proven for Run125.
- **HYPOTHESIS:** Explicitly requesting and recording OMP_WAIT_POLICY=PASSIVE may reduce process-wide CPU contamination on runtimes that honor the hint. It may also alter parallel-case latency and must be measured rather than assumed.
- **UNTESTED IDEA:** Run the full four-size sweep under an explicitly recorded PASSIVE policy, add per-case process/thread-clock diagnostics, and repeat on independently administered physical x86-64 and ARM64 hosts.

## Engineering recommendation

Protocol revision 3 should:

1. pass OMP_WAIT_POLICY=PASSIVE explicitly to each benchmark child process;
2. record the requested policy in every result and provenance block;
3. record the observed process-CPU/main-thread-CPU ratio for serial cases;
4. treat PASSIVE as a request, not a guarantee;
5. retain worker-local clocks as the loop-only CPU measure;
6. reject per-algorithm process-CPU claims if serial-case contamination remains;
7. rerun the full sweep and keep physical-host replication separate from hosted CI.

A separate-process-per-case design remains an alternative if passive waiting is ignored or produces unstable behavior.

## Limitations

- The local probe is one container and one GCC/libgomp runtime, not independent physical-host replication.
- The local serial loop is synthetic and does not establish external validity for production scientific workloads.
- OMP_WAIT_POLICY is a hint; other runtimes may ignore it or behave differently.
- Run125 used one hosted x86-64 runner; ARM64 ran only a small correctness/order smoke test, not the full performance sweep.
- Five repetitions per case are insufficient for strong uncertainty estimates.
- No memory-controller counters, cache-miss counters, NUMA placement or isolated per-method RSS were collected.
- No hardware DRAM-bandwidth or cache-residency claim is supported.
- No causal claim is made about the precise GitHub runner behavior because its effective wait policy was not recorded.

## Reproduction

- Frozen Run125 sweep: `python scripts/reproduce_noema005_run125_counterbalanced_sweep.py --check`
- Frozen local probe: `python scripts/reproduce_noema005_openmp_wait_policy_local.py --check`
- New probe on another host: `python scripts/run_noema005_openmp_wait_policy_probe.py --pairs 10`

## Sources

1. OpenMP Architecture Review Board, [OpenMP API Specification 5.2, OMP_WAIT_POLICY](https://www.openmp.org/spec-html/5.2/openmpsu285.html), §21.2.3.
2. Linux man-pages project, [clock_gettime(2)](https://man7.org/linux/man-pages/man2/clock_gettime.2.html), process and thread CPU clock semantics.
3. GNU Project, [GCC 15.2 libgomp OMP_WAIT_POLICY](https://gcc.gnu.org/onlinedocs/gcc-15.2.0/libgomp/OMP_005fWAIT_005fPOLICY.html).
4. [Run125 exact-head workflow artifact](https://github.com/maisuradzee/bibmom/actions/runs/46420925247), raw JSON SHA-256 recorded in the frozen manifest.
5. Georges, A., Buytaert, D. and Eeckhout, L., [Statistically Rigorous Java Performance Evaluation](https://doi.org/10.1145/1297027.1297033), OOPSLA 2007.
6. Kalibera, T. and Jones, R., [Rigorous Benchmarking in Reasonable Time](https://doi.org/10.1145/2464157.2464160), ISMM 2013.

**Publication decision:** Preliminary only. Independent review and physical-host replication are still required.
