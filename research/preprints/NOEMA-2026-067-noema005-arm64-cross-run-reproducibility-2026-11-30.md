# NOEMA-2026-067 — Cross-run reproducibility audit of hosted ARM64 threaded reduction

**Revision:** 1.1 — 2026-11-30

- **Date:** 2026-11-30
- **Status:** preliminary
- **Stream:** NOEMA-2026-005
- **Evidence type:** deterministic reproduction of three frozen experiment summaries; not a new benchmark run.

## Research question

Do the existing hosted ARM64 Run52, Run58 and Run89 batches reproduce the numerical-accuracy ranking and the absence of a robust wall-time speedup for four Python threaded summation methods?

## FACT

The three source summaries each report four ARM64 runner/runtime cells, 768 measured runs, 65,536 repeats per fixture, worker counts 1/2/4/8, two deterministic cancellation layouts, contiguous and round-robin partitions, and the same four methods. Their workflow runs are recorded as successful.

The protocol uses exact rational sums of the input binary64 values rounded once to binary64 as the reference. CPU activity is reported as `time.process_time_ns / time.perf_counter_ns`; memory is `tracemalloc` peak delta, not RSS or total native allocation.

## REPRODUCED RESULT

A new standard-library-only aggregator reads the three frozen summaries and recomputes the cross-run totals:

| Method | Exact matches | Total | Cross-run median of run medians |
|---|---:|---:|---:|
| Naive scalar | 0 | 576 | 0.4348× |
| Neumaier scalar | 504 | 576 | 0.7577× |
| Neumaier state merge | 576 | 576 | 0.7626× |
| Worker-local `math.fsum` partials | 504 | 576 | 0.1074× |

All four methods' overall run-level median speedups were below 1.0 in each batch. Run52 did contain some runner-cell medians above 1.0; this did not recur in Run58 or Run89.

For Neumaier-state, the recorded process-CPU/wall ratio exceeded 1.05 in:
- GIL-enabled cells: **0/288** samples;
- free-threaded cells: **211/288** samples.

This supports the limited statement that CPU time accumulated across native threads in many free-threaded samples. It does **not** show a useful wall-time speedup: the overall median threaded-to-serial speedup remained below 1.0.

## Provenance hardening — revision 1.1

The three source-summary JSON files are now pinned by Git blob SHA-1, computed from the exact committed file bytes using the Git blob object header. The frozen result records:

| Batch | Git blob SHA-1 |
|---|---|
| Run52 | `0212eaaed8cd98bb5fb06073730a3304efb4b5fd` |
| Run58 | `34e7ed5ed8bf5e0f3aaa310a7ed81ba69bb224a7` |
| Run89 | `df53cc94bea423196453b04ae0c3f783599209eb` |

The reproducer now validates the exact four runner/runtime cells, GIL-mode metadata, per-cell accuracy denominators, CPU/wall sample totals, aggregate-to-cell reconciliation, artifact digests and the runner-cell median flag. Mutation tests reject duplicate/missing cells and aggregate count drift. This is stronger input provenance and validation, not a new benchmark execution.

## INFERENCE

Across these three frozen hosted batches, Neumaier state merging shows repeatable exactness on the constructed fixtures. The observed CPU concurrency in free-threaded cells did not translate into a robust wall-time gain. This suggests that the current Python-level task granularity, synchronization or per-element overhead dominates these workloads; that explanation remains a hypothesis until profiled.

## HYPOTHESIS

Larger independent chunks, lower synchronization frequency or a native reduction kernel may improve wall time while preserving the Neumaier state merge. This has not yet been tested in this cross-run audit.

## LIMITATIONS

- This is a deterministic aggregation of existing summaries, not a fresh CPU execution or raw-sample re-analysis.
- GitHub-hosted ARM64 runner family only; bare-metal identity and physical host configuration are not verified.
- Run52's above-1.0 cell medians were not reproduced in the next two batches.
- `tracemalloc` is not RSS and does not capture every native allocation.
- No NUMA pinning, hardware counters, production workload or independent external laboratory replication is available.
- Only three batches are included; external numerical review remains pending.

## Reproduction

Revision 1.1 also verifies each source summary's Git blob SHA-1 and re-computes the per-cell accounting before aggregating the frozen summaries.

```bash
python scripts/reproduce_noema005_arm64_cross_run.py --check
python -m unittest discover -s tests -p 'test_noema005_arm64_cross_run_repro.py' -v
```

Frozen summary: `data/noema-005/arm64-cross-run-reproducibility-2026-11-30.json`.

## Next step

Run a separately pinned native C/OpenMP and/or coarser-chunk free-threaded implementation on independently provisioned ARM64 and x86-64 hosts. Record CPU affinity, topology, compiler/runtime, raw wall and process CPU times, RSS, NUMA context and hardware counters. Do not claim speedup until independent runs reproduce it.
