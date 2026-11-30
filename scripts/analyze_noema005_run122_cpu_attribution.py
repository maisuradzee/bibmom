#!/usr/bin/env python3
"""Independently recompute Run122 timing summaries from the frozen per-run samples."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

BASELINES = {
    "openmp_naive_partials": "serial_naive",
    "openmp_long_double": "serial_long_double",
    "openmp_neumaier_state": "serial_neumaier",
}
PARALLEL_METHODS = tuple(BASELINES)
EXPECTED_WORKERS = (1, 2, 4, 8)
EXPECTED_LABELS = ("24MiB", "96MiB", "384MiB", "768MiB")
CAPACITY_MARGIN = 0.05
FROZEN_RUN122_SOURCE = ROOT / "data/noema-005/frozen-sources/run122/noema005_memory_bandwidth_counterbalanced.c"
ANALYSIS_SCHEMA = ROOT / "data/noema-005/run122-cpu-attribution-audit-2026-11-30.schema.json"
FROZEN_AUDIT = ROOT / "data/noema-005/run122-cpu-attribution-audit-2026-11-30.json"


def _close(actual: float, expected: float, *, rel: float = 1e-9, abs_: float = 1e-9) -> bool:
    return math.isclose(float(actual), float(expected), rel_tol=rel, abs_tol=abs_)


def analyze(report: dict[str, Any], manifest: dict[str, Any], source_text: str | None = None) -> dict[str, Any]:
    """Validate sample-level arithmetic and summarize clock attribution.

    This is a derived audit of an existing frozen artifact, not a new benchmark.
    """
    if report.get("experiment_id") != "NOEMA-2026-005-MEMORY-004":
        raise ValueError("unexpected experiment_id")
    if report.get("host_context_consistent") is not True:
        raise ValueError("host context is not consistent within the frozen sweep")
    working_sets = report.get("working_sets")
    if not isinstance(working_sets, list) or len(working_sets) != 4:
        raise ValueError("expected exactly four working sets")
    if tuple(item.get("label") for item in working_sets) != EXPECTED_LABELS:
        raise ValueError("working-set labels or order differ from the preregistered set")

    first_provenance = working_sets[0]["report"].get("provenance", {})
    original_source_path = first_provenance.get("source_path")
    source_sha256 = first_provenance.get("source_sha256")
    source_path = "data/noema-005/frozen-sources/run122/noema005_memory_bandwidth_counterbalanced.c"
    if not isinstance(original_source_path, str) or not isinstance(source_sha256, str):
        raise ValueError("frozen report must identify the exact C source path and SHA-256")
    for ws in working_sets:
        provenance = ws["report"].get("provenance", {})
        if provenance.get("source_path") != original_source_path or provenance.get("source_sha256") != source_sha256:
            raise ValueError("source path or SHA-256 changed across working sets")
    if source_text is None:
        source_bytes = FROZEN_RUN122_SOURCE.read_bytes()
        source_text = source_bytes.decode("utf-8")
    else:
        source_bytes = source_text.encode("utf-8")
    if hashlib.sha256(source_bytes).hexdigest() != source_sha256:
        raise ValueError("C source SHA-256 does not match the frozen Run122 provenance")

    def source_line(fragment: str) -> int:
        matches = [index + 1 for index, line in enumerate(source_text.splitlines()) if fragment in line]
        if len(matches) != 1:
            raise ValueError(f"expected exactly one source line containing {fragment!r}")
        return matches[0]

    process_start_line = source_line("double cpu_start = now_ns(CLOCK_PROCESS_CPUTIME_ID);")
    wall_start_line = source_line("double wall_start = now_ns(CLOCK_MONOTONIC);")
    wall_end_line = source_line("double wall = now_ns(CLOCK_MONOTONIC) - wall_start;")
    process_end_line = source_line("double cpu = now_ns(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;")
    if not process_start_line < wall_start_line < wall_end_line < process_end_line:
        raise ValueError("Run122 process CPU clock window is no longer outside the wall-clock window")

    capacity = manifest["runner_context"]["visible_cgroup_cpu_capacity_upper_bound"]
    if not isinstance(capacity, (int, float)) or capacity <= 0:
        raise ValueError("visible cgroup CPU capacity must be positive")

    sample_count = 0
    speedup_checks = 0
    worker_checks = 0
    process_over_capacity = []
    worker_ratios_by_team: dict[int, list[float]] = defaultdict(list)
    process_ratios_by_team: dict[int, list[float]] = defaultdict(list)
    speedups: dict[tuple[str, int], list[float]] = defaultdict(list)
    eight_vs_four = []

    for ws in working_sets:
        label = ws["label"]
        embedded = ws["report"]
        cases = embedded.get("cases")
        if not isinstance(cases, list) or len(cases) != 15:
            raise ValueError(f"{label}: expected 15 cases")
        by_key: dict[tuple[str, int], dict[str, Any]] = {}
        for case in cases:
            key = (case.get("method"), case.get("requested_workers"))
            if key in by_key:
                raise ValueError(f"{label}: duplicate case {key}")
            by_key[key] = case
        expected_keys = {
            ("serial_naive", 1),
            ("serial_long_double", 1),
            ("serial_neumaier", 1),
            *((method, workers) for method in PARALLEL_METHODS for workers in EXPECTED_WORKERS),
        }
        if set(by_key) != expected_keys:
            raise ValueError(f"{label}: case matrix differs from the preregistered 15 cases")

        for (method, workers), case in by_key.items():
            wall = case.get("wall_samples_ns")
            process = case.get("process_cpu_samples_ns")
            worker_sum = case.get("worker_cpu_sum_samples_ns")
            worker_min = case.get("worker_cpu_min_samples_ns")
            worker_max = case.get("worker_cpu_max_samples_ns")
            if not all(isinstance(values, list) and len(values) == 5
                       for values in (wall, process, worker_sum, worker_min, worker_max)):
                raise ValueError(f"{label}/{method}@{workers}: every sample array must contain five values")
            if case.get("runs") != 5:
                raise ValueError(f"{label}/{method}@{workers}: runs must equal five")
            if case.get("worker_cpu_clock") != "CLOCK_THREAD_CPUTIME_ID" or case.get("worker_cpu_clock_available") is not True:
                raise ValueError(f"{label}/{method}@{workers}: worker CPU clock unavailable")
            scope = case.get("worker_cpu_scope", "")
            if not all(token in scope for token in ("team creation", "end barrier", "serial merge")):
                raise ValueError(f"{label}/{method}@{workers}: worker clock scope is not explicit")
            if case.get("actual_threads_min") != workers or case.get("actual_threads_max") != workers:
                raise ValueError(f"{label}/{method}@{workers}: actual team size differs from request")

            med_wall = statistics.median(wall)
            med_process = statistics.median(process)
            if not _close(case.get("median_wall_ns"), med_wall):
                raise ValueError(f"{label}/{method}@{workers}: median_wall_ns does not match raw samples")
            if not _close(case.get("median_process_cpu_ns"), med_process):
                raise ValueError(f"{label}/{method}@{workers}: median_process_cpu_ns does not match raw samples")
            expected_throughput = case["bytes_read_per_run"] / med_wall
            if not _close(case.get("effective_read_gb_s"), expected_throughput):
                raise ValueError(f"{label}/{method}@{workers}: effective throughput does not match raw samples")

            if method in BASELINES:
                baseline = by_key[(BASELINES[method], 1)]
                expected_speedup = statistics.median(baseline["wall_samples_ns"]) / med_wall
                if not _close(case.get("speedup_vs_matching_serial"), expected_speedup):
                    raise ValueError(f"{label}/{method}@{workers}: speedup does not match matching serial median")
                speedup_checks += 1
                if workers in (4, 8):
                    speedups[(method, workers)].append(float(case["speedup_vs_matching_serial"]))

            for index, (w, p, s, lo, hi) in enumerate(zip(wall, process, worker_sum, worker_min, worker_max)):
                values = (w, p, s, lo, hi)
                if any(not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 for v in values):
                    raise ValueError(f"{label}/{method}@{workers} sample {index}: non-finite or negative timing")
                if w <= 0 or lo > hi or s < hi or lo > s:
                    raise ValueError(f"{label}/{method}@{workers} sample {index}: invalid worker clock bounds")
                worker_ratio = s / w
                process_ratio = p / w
                if worker_ratio > capacity * (1 + CAPACITY_MARGIN):
                    raise ValueError(f"{label}/{method}@{workers} sample {index}: worker CPU sum exceeds visible capacity bound")
                worker_ratios_by_team[workers].append(worker_ratio)
                process_ratios_by_team[workers].append(process_ratio)
                if process_ratio > capacity + CAPACITY_MARGIN:
                    process_over_capacity.append({
                        "working_set": label,
                        "method": method,
                        "requested_workers": workers,
                        "sample_index": index,
                        "process_cpu_to_wall_ratio": round(process_ratio, 9),
                        "worker_cpu_sum_to_wall_ratio": round(worker_ratio, 9),
                    })
                sample_count += 1
                worker_checks += 1

        for method in ("openmp_long_double", "openmp_neumaier_state"):
            s4 = by_key[(method, 4)]["speedup_vs_matching_serial"]
            s8 = by_key[(method, 8)]["speedup_vs_matching_serial"]
            eight_vs_four.append({
                "working_set": label,
                "method": method,
                "four_worker_speedup": s4,
                "eight_worker_speedup": s8,
                "eight_worker_faster": bool(s8 > s4),
            })

    if sample_count != 300 or worker_checks != 300 or speedup_checks != 48:
        raise ValueError("unexpected number of validated samples or speedup recomputations")

    worker_summary = {}
    process_summary = {}
    for workers in EXPECTED_WORKERS:
        wr = worker_ratios_by_team[workers]
        pr = process_ratios_by_team[workers]
        worker_summary[str(workers)] = {
            "samples": len(wr),
            "median_worker_cpu_sum_to_wall": round(statistics.median(wr), 6),
            "min_worker_cpu_sum_to_wall": round(min(wr), 6),
            "max_worker_cpu_sum_to_wall": round(max(wr), 6),
        }
        process_summary[str(workers)] = {
            "samples": len(pr),
            "median_process_cpu_to_wall": round(statistics.median(pr), 6),
            "max_process_cpu_to_wall": round(max(pr), 6),
        }

    speedup_summary = {}
    for method in ("openmp_long_double", "openmp_neumaier_state"):
        for workers in (4, 8):
            vals = speedups[(method, workers)]
            speedup_summary[f"{method}@{workers}"] = {
                "working_sets": len(vals),
                "min": round(min(vals), 6),
                "max": round(max(vals), 6),
            }

    return {
        "schema_version": 1,
        "analysis_id": "NOEMA-2026-005-MEMORY-004-RUN122-CPU-ATTRIBUTION",
        "evidence_status": "REPRODUCED_RESULT",
        "source_result_sha256": manifest["raw_json_sha256"],
        "source_tested_head_sha": manifest["tested_head_sha"],
        "visible_cgroup_cpu_capacity_upper_bound": capacity,
        "validated_working_sets": len(working_sets),
        "validated_cases": 60,
        "validated_measurement_samples": sample_count,
        "recomputed_speedup_values": speedup_checks,
        "worker_clock_sample_checks": worker_checks,
        "source_timing_window_audit": {
            "source_path": source_path,
            "original_source_path": original_source_path,
            "source_sha256": source_sha256,
            "process_cpu_start_line": process_start_line,
            "wall_start_line": wall_start_line,
            "wall_end_line": wall_end_line,
            "process_cpu_end_line": process_end_line,
            "process_cpu_window_relation": "extends_outside_wall_window",
        },
        "worker_cpu_sum_to_wall_by_requested_team": worker_summary,
        "process_cpu_to_wall_by_requested_team": process_summary,
        "process_cpu_capacity_diagnostic": {
            "threshold": round(capacity + CAPACITY_MARGIN, 6),
            "samples_over_threshold": len(process_over_capacity),
            "total_samples": sample_count,
            "all_over_threshold_in_24MiB": bool(process_over_capacity) and all(x["working_set"] == "24MiB" for x in process_over_capacity),
            "maximum_ratio": round(max((x["process_cpu_to_wall_ratio"] for x in process_over_capacity), default=0.0), 6),
            "outliers": process_over_capacity,
        },
        "eight_worker_comparison": {
            "comparisons": len(eight_vs_four),
            "eight_worker_faster_count": sum(x["eight_worker_faster"] for x in eight_vs_four),
            "all_eight_worker_medians_below_four_worker_medians": all(not x["eight_worker_faster"] for x in eight_vs_four),
            "details": eight_vs_four,
        },
        "limitations": [
            "This script re-analyses frozen samples; it does not run a new benchmark.",
            "The artifact is from one Azure-hosted x86-64 runner and one synthetic reduction workload.",
            "The visible cgroup-v2 capacity bound may omit outer ancestors.",
            "Process CPU time is process-wide and includes work outside the worker loop; outliers are not attributed to a specific thread or runtime cause.",
            "Five repetitions per case provide limited uncertainty resolution; no portable speedup or DRAM-bandwidth claim follows.",
            "No independently administered physical-host or full four-size ARM64 replication is included.",
            "The frozen Run122 C source starts CLOCK_PROCESS_CPUTIME_ID before CLOCK_MONOTONIC and ends the process clock after the wall clock; the process CPU interval therefore extends outside the wall interval. This measurement-window mismatch is a confounder for process-CPU/wall ratios and may contribute to the seven outliers, but it does not identify their full cause."
        ],
    }


ANALYSIS_SCHEMA = ROOT / "data/noema-005/run122-cpu-attribution-audit-2026-11-30.schema.json"
FROZEN_AUDIT = ROOT / "data/noema-005/run122-cpu-attribution-audit-2026-11-30.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--output", type=Path)
    group.add_argument("--check", action="store_true", help="compare the recomputed result with the committed frozen derived JSON")
    args = parser.parse_args()
    from scripts.reproduce_noema005_run122_counterbalanced_sweep import load_frozen_report
    report, manifest = load_frozen_report()
    result = analyze(report, manifest)
    schema = json.loads(ANALYSIS_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(result)
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.check:
        expected = json.loads(FROZEN_AUDIT.read_text(encoding="utf-8"))
        if expected != result:
            raise SystemExit("FAIL: derived Run122 CPU attribution JSON differs from recomputed samples")
        print("PASS: Run122 sample-level CPU attribution audit reproduced")
    elif args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
