#!/usr/bin/env python3
"""Reproduce the frozen NOEMA-005 ARM64 Run89 aggregate from downloaded GitHub artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import zipfile
from pathlib import Path
from typing import Any

METHODS = ("threaded_naive_scalar", "threaded_neumaier_scalar", "threaded_neumaier_state", "threaded_fsum_partials")
LAYOUTS = ("triplet_order", "grouped_cancellation")
PARTITIONS = ("contiguous", "round_robin")
WORKERS = (1, 2, 4, 8)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def reproduce(summary: dict[str, Any], artifact_dir: Path) -> dict[str, Any]:
    all_cases: dict[tuple[str, str], list[dict[str, Any]]] = {}
    observed_hashes: dict[str, set[str]] = {layout: set() for layout in LAYOUTS}
    per_runner_results: dict[tuple[str, str], dict[str, Any]] = {}

    for runner in summary["runners"]:
        artifact = runner["artifact"]
        archive_path = artifact_dir / artifact["downloaded_zip_filename"]
        archive_bytes = archive_path.read_bytes()
        _require(sha256(archive_bytes) == artifact["zip_digest"].removeprefix("sha256:"), f"ZIP digest mismatch: {archive_path.name}")

        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            _require(names == [artifact["report_filename"]], f"unexpected ZIP contents: {names}")
            raw = archive.read(names[0])
        _require(len(raw) == artifact["raw_report_bytes"], f"raw report byte-count mismatch: {names[0]}")
        _require(sha256(raw) == artifact["raw_report_sha256"], f"raw report SHA-256 mismatch: {names[0]}")
        report = json.loads(raw.decode("utf-8"))

        env = report["environment"]
        free = runner["runtime_mode"] == "free-threaded"
        _require(report["study_id"] == summary["study_id"], "study ID mismatch")
        _require(report["experiment_id"] == summary["experiment_id"], "experiment ID mismatch")
        _require(env["machine"] == "arm64" and env["runner_family"] == "github-hosted", "not a hosted ARM64 report")
        _require(env["python_implementation"] == "CPython" and env["python_version"] == "3.14.10", "unexpected interpreter")
        _require(env["gil_enabled"] is (not free), "GIL mode mismatch")
        _require(env["free_threaded_build"] is free, "free-threaded build flag mismatch")
        _require(env["py_gil_disabled_config"] == (1 if free else 0), "Py_GIL_DISABLED mismatch")
        _require(env["native_thread_identity_validated"] is True, "native thread identity was not validated")
        _require(env["cpu_count_process"] == runner["environment"]["cpu_count_process"], "CPU count mismatch")
        _require(report["protocol"]["methods"] == list(METHODS), "method matrix mismatch")
        _require(report["protocol"]["workers"] == list(WORKERS), "worker matrix mismatch")
        _require(report["protocol"]["partitions"] == list(PARTITIONS), "partition matrix mismatch")
        _require(report["protocol"]["repetitions"] == 3 and report["protocol"]["warmups"] == 1, "repetition protocol mismatch")
        _require(len(report["inputs"]) == 2 and len(report["serial_baselines"]) == 6, "input/baseline count mismatch")
        for item in report["inputs"]:
            observed_hashes[item["layout"]].add(item["canonical_binary64_big_endian_sha256"])
            _require(item["canonical_binary64_big_endian_sha256"] == summary["input_sha256"][item["layout"]], "input hash mismatch")

        cases = report["threaded_cases"]
        expected_keys = {(layout, worker, partition, method) for layout in LAYOUTS for worker in WORKERS for partition in PARTITIONS for method in METHODS}
        _require(len(cases) == 64, "expected exactly 64 threaded configurations")
        actual_keys: set[tuple[Any, ...]] = set()
        by_method: dict[str, list[dict[str, Any]]] = {method: [] for method in METHODS}
        for case in cases:
            key = (case["layout"], case["worker_count"], case["partition"], case["method"])
            _require(key in expected_keys and key not in actual_keys, f"unexpected or duplicate configuration: {key}")
            actual_keys.add(key)
            _require(case["runs"] == 3, f"wrong repetition count: {key}")
            _require(case["native_thread_identity_validated"] is True, f"thread identity not validated: {key}")
            _require(case["native_thread_counts"] == [case["worker_count"]] * 3, f"native thread count mismatch: {key}")
            _require("native_thread_ids_by_run" not in case, "raw native thread IDs must not be published")
            _require(len(case["cpu_parallelism_ratio_above_1_05"]) == 3, f"CPU/wall sample count mismatch: {key}")
            _require(all(type(value) is bool for value in case["cpu_parallelism_ratio_above_1_05"]), f"non-boolean CPU/wall flags: {key}")
            _require(type(case["correctly_rounded_runs"]) is int and 0 <= case["correctly_rounded_runs"] <= 3, f"invalid accuracy count: {key}")
            _require(math.isfinite(case["speedup_vs_matching_serial_baseline"]) and case["speedup_vs_matching_serial_baseline"] > 0, f"invalid speedup: {key}")
            by_method[case["method"]].append(case)
        _require(actual_keys == expected_keys, "incomplete configuration matrix")

        sanitization = report["privacy_sanitization"]
        _require(sanitization["raw_native_thread_ids_removed"] is True, "raw thread IDs were not sanitized")
        _require(sanitization["detailed_host_build_strings_removed"] is True, "host details were not sanitized")
        _require(sanitization["runner_identity_coarsened"] is True, "runner identity was not coarsened")

        accuracy: dict[str, dict[str, int]] = {}
        cpu_counts: dict[str, dict[str, int]] = {}
        speedups: dict[str, float] = {}
        for method, rows in by_method.items():
            accuracy[method.removeprefix("threaded_").replace("threaded_", "")] = {
                "correct": sum(row["correctly_rounded_runs"] for row in rows),
                "total": sum(row["runs"] for row in rows),
            }
            cpu_counts[method.removeprefix("threaded_")] = {
                "count": sum(sum(row["cpu_parallelism_ratio_above_1_05"]) for row in rows),
                "total": sum(len(row["cpu_parallelism_ratio_above_1_05"]) for row in rows),
            }
            speedups[method.removeprefix("threaded_")] = statistics.median(
                row["speedup_vs_matching_serial_baseline"] for row in rows
            )

        expected_accuracy = runner["accuracy"]
        for key in ("naive_scalar", "neumaier_scalar", "neumaier_state", "fsum_partials"):
            _require(accuracy[key] == expected_accuracy[key], f"accuracy aggregate mismatch for {runner['runner']} / {runner['runtime_mode']} / {key}")
            _require(cpu_counts[key] == runner["cpu_wall_samples_above_1_05_by_method"][key], f"CPU/wall aggregate mismatch for {key}")
            _require(math.isclose(speedups[key], runner["median_speedup_by_method"][key], rel_tol=0, abs_tol=1e-12), f"median speedup mismatch for {key}")
        cell_medians_below_1 = all(value < 1.0 for value in speedups.values())
        _require(cell_medians_below_1 is summary["aggregate"]["all_runner_runtime_cell_medians_below_1"] if len(summary["runners"]) == 4 else True, "runner/runtime median-speedup flag mismatch")

        mode = "free_threaded" if free else "gil_enabled"
        for method, rows in by_method.items():
            all_cases.setdefault((mode, method), []).extend(rows)
        per_runner_results[(runner["runner"], runner["runtime_mode"])] = {"accuracy": accuracy, "cpu": cpu_counts, "speedups": speedups}

    _require(all(len(values) == 1 for values in observed_hashes.values()), "input hashes differ across runner/runtime cells")
    aggregate_accuracy = {}
    aggregate_cpu_all = {"gil_enabled": {"count": 0, "total": 0}, "free_threaded": {"count": 0, "total": 0}}
    aggregate_cpu_state = {"gil_enabled": {"count": 0, "total": 0}, "free_threaded": {"count": 0, "total": 0}}
    aggregate_speedups = {}
    for method in METHODS:
        rows = [row for mode in ("gil_enabled", "free_threaded") for row in all_cases[(mode, method)]]
        aggregate_accuracy[method.removeprefix("threaded_")] = {
            "correct": sum(row["correctly_rounded_runs"] for row in rows),
            "total": sum(row["runs"] for row in rows),
        }
        aggregate_speedups[method.removeprefix("threaded_")] = statistics.median(
            row["speedup_vs_matching_serial_baseline"] for row in rows
        )
        for mode in ("gil_enabled", "free_threaded"):
            mode_rows = all_cases[(mode, method)]
            aggregate_cpu_all[mode]["count"] += sum(sum(row["cpu_parallelism_ratio_above_1_05"]) for row in mode_rows)
            aggregate_cpu_all[mode]["total"] += sum(len(row["cpu_parallelism_ratio_above_1_05"]) for row in mode_rows)
            if method == "threaded_neumaier_state":
                aggregate_cpu_state[mode] = {
                    "count": sum(sum(row["cpu_parallelism_ratio_above_1_05"]) for row in mode_rows),
                    "total": sum(len(row["cpu_parallelism_ratio_above_1_05"]) for row in mode_rows),
                }

    expected = summary["aggregate"]
    _require(aggregate_accuracy == expected["accuracy"], "overall accuracy aggregate mismatch")
    _require(aggregate_cpu_all == expected["cpu_wall_samples_above_1_05_all_methods"], "overall CPU/wall aggregate mismatch")
    _require(aggregate_cpu_state == expected["neumaier_state_cpu_wall_samples_above_1_05"], "Neumaier-state CPU/wall aggregate mismatch")
    for key, value in aggregate_speedups.items():
        _require(math.isclose(value, expected["median_speedup_by_method"][key], rel_tol=0, abs_tol=1e-12), f"overall median speedup mismatch: {key}")
    _require(all(len(values) == 1 for values in observed_hashes.values()), "input hashes are not identical")
    return {"runner_cells": len(per_runner_results), "configurations": 256, "measured_runs": 768, "accuracy": aggregate_accuracy, "cpu_wall": aggregate_cpu_state, "median_speedups": aggregate_speedups}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    args = parser.parse_args()
    summary = json.loads(args.summary.read_text(encoding="utf-8"))
    result = reproduce(summary, args.artifact_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    print("PASS: ZIP digests, report hashes, four ARM64 cells and frozen aggregates reproduced")


if __name__ == "__main__":
    main()
