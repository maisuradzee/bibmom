#!/usr/bin/env python3
"""Reproduce the deterministic cross-run summary for NOEMA-2026-067."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = (
    ("run52", "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run52.json"),
    ("run58", "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run58.json"),
    ("run89", "data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.json"),
)
FROZEN = ROOT / "data/noema-005/arm64-cross-run-reproducibility-2026-11-30.json"
METHODS = ("naive_scalar", "neumaier_scalar", "neumaier_state", "fsum_partials")
PROTOCOL_KEYS = (
    "repeat_count", "value_count_per_layout", "workers", "layouts", "partitions",
    "methods", "warmups", "repetitions", "runner_runtime_cells",
    "configurations_per_cell", "measured_runs_per_cell", "random_seed",
    "randomness", "reference", "cpu_metric", "memory_metric", "thread_identity",
)


def _load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

def git_blob_sha(path: str) -> str:
    """Return the SHA-1 Git blob object ID for the exact committed file bytes."""
    raw = (ROOT / path).read_bytes()
    header = f"blob {len(raw)}\0".encode("ascii")
    return hashlib.sha1(header + raw).hexdigest()

def _valid_sha256(value: str) -> bool:
    return len(value) == 64 and all(char in "0123456789abcdef" for char in value)

def validate_source_summary(label: str, item: dict) -> bool:
    """Fail closed on duplicate cells or aggregate/per-cell accounting drift."""
    protocol = item["protocol"]
    aggregate = item["aggregate"]
    if protocol["runner_runtime_cells"] != 4:
        raise ValueError(f"{label}: protocol must declare four runner/runtime cells")
    if protocol["configurations_per_cell"] != 64 or protocol["measured_runs_per_cell"] != 192:
        raise ValueError(f"{label}: unexpected per-cell configuration/run counts")
    if aggregate["arm64_runner_runtime_cells"] != 4:
        raise ValueError(f"{label}: aggregate runner/runtime cell count differs")
    if aggregate["threaded_configurations"] != 256 or aggregate["measured_runs"] != 768:
        raise ValueError(f"{label}: aggregate configuration/run count differs")
    if len(item["runners"]) != 4:
        raise ValueError(f"{label}: expected four runner/runtime cells")
    expected_cells = {
        ("ubuntu-24.04-arm", "gil-enabled"),
        ("ubuntu-24.04-arm", "free-threaded"),
        ("macos-15-arm64", "gil-enabled"),
        ("macos-15-arm64", "free-threaded"),
    }
    cells = [(runner["runner"], runner["runtime_mode"]) for runner in item["runners"]]
    if len(set(cells)) != 4 or set(cells) != expected_cells:
        raise ValueError(f"{label}: runner/runtime cell set is duplicate or incomplete")
    for runner in item["runners"]:
        env = runner["environment"]
        mode = runner["runtime_mode"]
        if env["machine"] != "arm64" or env["runner_family"] != "github-hosted":
            raise ValueError(f"{label}: runner is not a hosted ARM64 cell")
        if not env["native_thread_identity_validated"]:
            raise ValueError(f"{label}: native thread identity was not validated")
        expected_gil = mode == "gil-enabled"
        if (env["gil_enabled"] is not expected_gil or env["free_threaded_build"] is expected_gil
                or env["py_gil_disabled_config"] != (0 if expected_gil else 1)):
            raise ValueError(f"{label}: runtime mode conflicts with GIL environment metadata")
        for method in METHODS:
            accuracy = runner["accuracy"][method]
            if accuracy["total"] != 48 or not 0 <= accuracy["correct"] <= 48:
                raise ValueError(f"{label}: invalid per-cell accuracy total for {method}")
            cpu = runner["cpu_wall_samples_above_1_05_by_method"][method]
            if cpu["total"] != 48 or not 0 <= cpu["count"] <= 48:
                raise ValueError(f"{label}: invalid per-cell CPU/wall sample total for {method}")
            speedup = runner["median_speedup_by_method"][method]
            if not isinstance(speedup, (int, float)) or not math.isfinite(speedup) or speedup <= 0:
                raise ValueError(f"{label}: invalid per-cell median speedup for {method}")
        artifact = runner["artifact"]
        if not _valid_sha256(artifact["zip_digest"].removeprefix("sha256:")):
            raise ValueError(f"{label}: invalid artifact ZIP digest")
        if not _valid_sha256(artifact["raw_report_sha256"]):
            raise ValueError(f"{label}: invalid raw report digest")
        if artifact["raw_report_bytes"] <= 0:
            raise ValueError(f"{label}: invalid raw report byte length")
    for method in METHODS:
        correct = sum(runner["accuracy"][method]["correct"] for runner in item["runners"])
        total = sum(runner["accuracy"][method]["total"] for runner in item["runners"])
        if aggregate["accuracy"][method] != {"correct": correct, "total": total} or total != 192:
            raise ValueError(f"{label}: aggregate accuracy does not reconcile for {method}")
    for mode, key in (("gil-enabled", "gil_enabled"), ("free-threaded", "free_threaded")):
        mode_runners = [runner for runner in item["runners"] if runner["runtime_mode"] == mode]
        if len(mode_runners) != 2:
            raise ValueError(f"{label}: expected two runner cells for {mode}")
        for method in METHODS:
            total = sum(r["cpu_wall_samples_above_1_05_by_method"][method]["total"] for r in mode_runners)
            if total != 96:
                raise ValueError(f"{label}: per-mode CPU/wall denominator differs for {mode}")
        state_count = sum(r["cpu_wall_samples_above_1_05_by_method"]["neumaier_state"]["count"] for r in mode_runners)
        state_reported = aggregate["neumaier_state_cpu_wall_samples_above_1_05"][key]
        if state_reported != {"count": state_count, "total": 96}:
            raise ValueError(f"{label}: Neumaier-state CPU/wall count does not reconcile for {mode}")
        all_count = sum(r["cpu_wall_samples_above_1_05_by_method"][method]["count"] for r in mode_runners for method in METHODS)
        all_total = sum(r["cpu_wall_samples_above_1_05_by_method"][method]["total"] for r in mode_runners for method in METHODS)
        if aggregate["cpu_wall_samples_above_1_05_all_methods"][key] != {"count": all_count, "total": all_total} or all_total != 384:
            raise ValueError(f"{label}: all-method CPU/wall count does not reconcile for {mode}")
    cell_flag = all(all(r["median_speedup_by_method"][method] < 1.0 for method in METHODS) for r in item["runners"])
    if aggregate["all_runner_runtime_cell_medians_below_1"] is not cell_flag:
        raise ValueError(f"{label}: runner-cell median summary flag does not match runner data")
    for method in METHODS:
        value = aggregate["median_speedup_by_method"][method]
        if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{label}: invalid aggregate median speedup for {method}")
    return cell_flag

def build_summary() -> dict:
    runs = [(label, path, _load(path)) for label, path in INPUTS]
    first_protocol = runs[0][2]["protocol"]
    protocol = {key: first_protocol[key] for key in PROTOCOL_KEYS}

    cell_flags = {}
    for label, _, item in runs:
        if {key: item["protocol"][key] for key in PROTOCOL_KEYS} != protocol:
            raise ValueError(f"{label}: benchmark protocol differs from other batches")
        if item["workflow_run"]["conclusion"] != "success":
            raise ValueError(f"{label}: source workflow did not succeed")
        if item["aggregate"]["measured_runs"] != 768:
            raise ValueError(f"{label}: unexpected measured-run count")
        cell_flags[label] = validate_source_summary(label, item)

    accuracy = {}
    for method in METHODS:
        accuracy[method] = {
            "correct": sum(item["aggregate"]["accuracy"][method]["correct"] for _, _, item in runs),
            "total": sum(item["aggregate"]["accuracy"][method]["total"] for _, _, item in runs),
        }

    speedup = {}
    for method in METHODS:
        values = [item["aggregate"]["median_speedup_by_method"][method] for _, _, item in runs]
        speedup[method] = {
            "min": min(values),
            "median": statistics.median(values),
            "max": max(values),
            "all_run_level_medians_below_1": all(value < 1.0 for value in values),
        }

    gil_count = sum(item["aggregate"]["neumaier_state_cpu_wall_samples_above_1_05"]["gil_enabled"]["count"] for _, _, item in runs)
    gil_total = sum(item["aggregate"]["neumaier_state_cpu_wall_samples_above_1_05"]["gil_enabled"]["total"] for _, _, item in runs)
    free_count = sum(item["aggregate"]["neumaier_state_cpu_wall_samples_above_1_05"]["free_threaded"]["count"] for _, _, item in runs)
    free_total = sum(item["aggregate"]["neumaier_state_cpu_wall_samples_above_1_05"]["free_threaded"]["total"] for _, _, item in runs)

    return {
        "schema_version": 1,
        "research_id": "NOEMA-2026-067",
        "snapshot_date": "2026-11-30",
        "evidence_status": "reproduced_result",
        "source_protocol_consistent": True,
        "source_runs": [
            {
                "label": label,
                "summary_path": path,
                "summary_git_blob_sha": git_blob_sha(path),
                "source_commit": item["base_commit"],
                "pull_request": item["pull_request"],
                "benchmark_run_head_sha": item["benchmark_run_head_sha"],
                "workflow_run_id": item["workflow_run"]["id"],
                "workflow_run_conclusion": item["workflow_run"]["conclusion"],
                "measured_runs": item["aggregate"]["measured_runs"],
                "runner_runtime_cells": item["aggregate"]["arm64_runner_runtime_cells"],
            }
            for label, path, item in runs
        ],
        "protocol": protocol,
        "total_measured_runs": sum(item["aggregate"]["measured_runs"] for _, _, item in runs),
        "accuracy_totals": accuracy,
        "median_speedup_by_method": speedup,
        "neumaier_state_cpu_wall_ratio_above_1_05": {
            "gil_enabled": {"count": gil_count, "total": gil_total},
            "free_threaded": {"count": free_count, "total": free_total},
        },
        "runner_cell_median_consistency": {
            "per_run": [
                {"label": label, "all_runner_runtime_cell_medians_below_1": cell_flags[label]}
                for label, _, item in runs
            ],
            "all_batches_cell_medians_below_1": all(cell_flags.values()),
            "all_overall_method_medians_below_1": all(
                item["aggregate"]["median_speedup_by_method"][method] < 1.0
                for _, _, item in runs for method in METHODS
            ),
        },
        "interpretation": (
            "Across three frozen hosted-ARM64 batches (2,304 measured runs), Neumaier "
            "compensation-state merging matched the exact binary64 reference in 576/576 "
            "runs. Scalar Neumaier and worker-local math.fsum partials each matched in "
            "504/576; naive scalar partials matched in 0/576. Every run-level overall "
            "median threaded-to-serial speedup was below 1.0 for every method. Run52 "
            "contained some runner-cell medians above 1.0, but this was not reproduced "
            "in Run58 or Run89. For Neumaier-state, process CPU time / wall time exceeded "
            "1.05 in 211/288 free-threaded samples and 0/288 GIL-enabled samples. This is "
            "consistent with CPU work occurring concurrently in free-threaded cells, but "
            "it does not establish useful wall-time speedup."
        ),
        "limitations": [
            "This is a deterministic aggregation of three frozen run summaries, not a new execution of the benchmark or a re-analysis of raw timing samples.",
            "All three batches used GitHub-hosted ARM64 runner cells; physical host identity and bare-metal status are not verified.",
            "Run52 had some runner-cell median speedups above 1.0; this was not reproduced in Run58 and Run89, so per-cell wall-time gains are not stable.",
            "Every run-level overall method median speedup was below 1.0; no robust wall-time speedup is established.",
            "process_time_ns/perf_counter_ns above 1.05 indicates CPU time accumulation across threads, not necessarily useful throughput improvement.",
            "tracemalloc measures Python allocations only; it is not RSS and does not capture all native allocations. No NUMA controls or hardware counters are available.",
            "Inputs are deterministic constructed cancellation fixtures, not representative production workloads.",
            "Only three hosted batches are included; independent external laboratory replication and peer review remain pending.",
        ],
    }


def main() -> int:
    summary = build_summary()
    if "--check" in sys.argv:
        frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
        if summary != frozen:
            print("NOEMA-2026-067 frozen cross-run summary mismatch", file=sys.stderr)
            return 1
        print("NOEMA-2026-067 frozen cross-run summary reproduced")
        return 0
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
