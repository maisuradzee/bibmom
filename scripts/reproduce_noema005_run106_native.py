#!/usr/bin/env python3
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from noema_core.noema005_native_range_bound import verify_source_binding

SUMMARY_PATH = ROOT / "data/noema-005/run106-native-summary-2026-11-30.json"
RANGE_SNAPSHOT_PATH = ROOT / "data/noema-005/native-accumulator-range-proof-2026-11-30.json"
SOURCE_PATH = ROOT / "scripts/noema005_native_accumulator_benchmark.c"


def _load_report(artifact: dict) -> dict:
    path = ROOT / artifact["raw_report_path"]
    raw = gzip.decompress(path.read_bytes())
    digest = hashlib.sha256(raw).hexdigest()
    if digest != artifact["raw_report_sha256"]:
        raise ValueError(f"raw report SHA-256 mismatch for {path.name}")
    return json.loads(raw.decode("utf-8"))


def _close(actual: float, expected: float, *, tolerance: float = 0.00051) -> bool:
    return math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance)


def _reproduce_workflow(workflow: dict, runner_summary: dict, accuracy_summary: dict,
                        timing_summary: dict, configuration: dict, source_sha256: str) -> dict:
    derived_accuracy: dict[str, dict] = {}
    derived_timing: dict[str, list] = {}
    derived_runners: dict[str, dict] = {}

    for artifact in workflow["artifacts"]:
        report = _load_report(artifact)
        arch = artifact["architecture"].replace("-", "_")
        provenance = report["provenance"]
        forbidden = {"captured_at_utc", "compile_command", "run_command", "platform"}
        if forbidden.intersection(provenance):
            raise ValueError(f"{arch} public raw report contains disallowed host/path metadata")
        if provenance["source_sha256"] != source_sha256:
            raise ValueError(f"{arch} report was not produced from the pinned C source")
        if report["repeat_count"] != configuration["repeat_count"]:
            raise ValueError(f"{arch} repeat_count differs from the frozen configuration")
        if report["values_per_repeat"] != configuration["values_per_repeat"]:
            raise ValueError(f"{arch} values_per_repeat differs from the frozen configuration")
        if report["cases_expected"] != configuration["cases_per_architecture"]:
            raise ValueError(f"{arch} cases_expected mismatch")
        if len(report["cases"]) != configuration["cases_per_architecture"]:
            raise ValueError(f"{arch} raw case count mismatch")
        if report["repetitions"] != configuration["repetitions"]:
            raise ValueError(f"{arch} repetition count mismatch")
        if report["warmups"] != configuration["warmups"]:
            raise ValueError(f"{arch} warm-up count mismatch")
        if report["workers"] != configuration["workers"]:
            raise ValueError(f"{arch} worker list mismatch")
        if report["cpu_count"] != configuration["reported_cpu_count_per_architecture"]:
            raise ValueError(f"{arch} reported CPU count mismatch")
        if not report["exact_accumulator_self_test_passed"]:
            raise ValueError(f"{arch} exact accumulator self-test did not pass")

        derived_runners[arch] = {
            "architecture": provenance["architecture"],
            "runner_image": provenance["runner_image"],
            "os": provenance["os"],
            "compiler_family": provenance["compiler_family"],
            "compiler_version": provenance["compiler_version"],
            "python_implementation": provenance["python_implementation"],
            "python_version": provenance["python_version"],
            "cpu_count": report["cpu_count"],
            "openmp_version": report["openmp_version"],
            "long_double_mant_dig": report["long_double_mant_dig"],
            "sizeof_long_double": report["sizeof_long_double"],
            "process_peak_rss": report["process_peak_rss"],
            "process_peak_rss_unit": report["process_peak_rss_unit"],
        }

        methods: dict[str, dict[str, int]] = {}
        for case in report["cases"]:
            method = case["method"]
            counts = methods.setdefault(method, {"correct": 0, "total": 0})
            counts["correct"] += case["correct_runs"]
            counts["total"] += case["repetitions"]
            if case["actual_threads_min"] != case["requested_workers"]:
                raise ValueError(f"{arch} actual minimum thread count differs from request")
            if case["actual_threads_max"] != case["requested_workers"]:
                raise ValueError(f"{arch} actual maximum thread count differs from request")
        derived_accuracy[arch] = methods

        exact_cases = [
            case for case in report["cases"]
            if case["method"] == "openmp_exact_superaccumulator"
        ]
        exact_cases.sort(key=lambda case: (
            0 if case["layout"] == "triplet_order" else 1,
            case["requested_workers"],
        ))
        derived_timing[arch] = [
            {
                "layout": case["layout"],
                "workers": case["requested_workers"],
                "median_wall_ms": round(case["median_wall_ns"] / 1_000_000, 3),
                "speedup_vs_matching_serial": round(case["speedup_vs_matching_serial"], 3),
                "median_cpu_wall_ratio": round(case["median_cpu_wall_ratio"], 2),
            }
            for case in exact_cases
        ]

    aggregate_accuracy = {}
    method_names = sorted(set().union(*(set(methods) for methods in derived_accuracy.values())))
    for method in method_names:
        x86 = derived_accuracy["linux_x86_64"][method]
        arm = derived_accuracy["linux_arm64"][method]
        aggregate_accuracy[method] = {
            "linux_x86_64": x86,
            "linux_arm64": arm,
            "aggregate": {
                "correct": x86["correct"] + arm["correct"],
                "total": x86["total"] + arm["total"],
            },
        }

    if aggregate_accuracy != accuracy_summary:
        raise ValueError(f"per-method accuracy differs from frozen summary for run {workflow['run_id']}")
    for arch in ("linux_x86_64", "linux_arm64"):
        expected = timing_summary[arch]
        actual = derived_timing[arch]
        if len(actual) != len(expected):
            raise ValueError(f"{arch} exact timing case count mismatch")
        for got, want in zip(actual, expected, strict=True):
            if got["layout"] != want["layout"] or got["workers"] != want["workers"]:
                raise ValueError(f"{arch} exact timing case identity mismatch")
            for key in ("median_wall_ms", "speedup_vs_matching_serial", "median_cpu_wall_ratio"):
                tolerance = 0.0051 if key == "median_cpu_wall_ratio" else 0.00051
                if not _close(got[key], want[key], tolerance=tolerance):
                    raise ValueError(f"{arch} {key} mismatch: {got[key]} != {want[key]}")
    if derived_runners != runner_summary:
        raise ValueError(f"sanitized runner metadata differs from frozen summary for run {workflow['run_id']}")

    return {
        "run_id": workflow["run_id"],
        "head_sha": workflow["experiment_head_sha"],
        "accuracy_by_method": aggregate_accuracy,
        "exact_openmp_timing": derived_timing,
        "runners": derived_runners,
    }


def reproduce() -> dict:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    if not summary["sanitization"]["applied"]:
        raise ValueError("public report sanitization flag is not set")

    source_bytes = SOURCE_PATH.read_bytes()
    range_snapshot = json.loads(RANGE_SNAPSHOT_PATH.read_text(encoding="utf-8"))
    source_binding = verify_source_binding(range_snapshot, SOURCE_PATH)
    if source_binding["git_blob_sha1"] != summary["source_code"]["git_blob_sha1"]:
        raise ValueError("native C Git blob SHA-1 differs from frozen Run106 source")
    if hashlib.sha256(source_bytes).hexdigest() != summary["source_code"]["sha256"]:
        raise ValueError("native C SHA-256 differs from frozen Run106 source")

    primary = _reproduce_workflow(
        summary["workflow"], summary["runners"], summary["accuracy_by_method"],
        summary["exact_openmp_timing"], summary["configuration"], summary["source_code"]["sha256"]
    )
    repeat = _reproduce_workflow(
        summary["repeat_workflow"], summary["repeat_runners"], summary["repeat_accuracy_by_method"],
        summary["repeat_exact_openmp_timing"], summary["configuration"], summary["source_code"]["sha256"]
    )
    if primary["accuracy_by_method"] != repeat["accuracy_by_method"]:
        raise ValueError("accuracy results differ between the two hosted runs")

    repeatability = {}
    for arch in ("linux_x86_64", "linux_arm64"):
        first = {
            (row["layout"], row["workers"]): row["speedup_vs_matching_serial"]
            for row in primary["exact_openmp_timing"][arch] if row["workers"] > 1
        }
        second = {
            (row["layout"], row["workers"]): row["speedup_vs_matching_serial"]
            for row in repeat["exact_openmp_timing"][arch] if row["workers"] > 1
        }
        ratios = [max(first[key], second[key]) / min(first[key], second[key]) for key in first]
        deltas = [abs(first[key] - second[key]) for key in first]
        repeatability[arch] = {
            "max_worker_speedup_ratio_across_runs": round(max(ratios), 3),
            "median_absolute_speedup_delta": round(statistics.median(deltas), 3),
        }
        expected = summary["timing_repeatability"][arch]
        if repeatability[arch] != {
            "max_worker_speedup_ratio_across_runs": expected["max_worker_speedup_ratio_across_runs"],
            "median_absolute_speedup_delta": expected["median_absolute_speedup_delta"],
        }:
            raise ValueError(f"{arch} timing repeatability differs from frozen summary")

    return {
        "study_id": summary["study_id"],
        "source_git_blob_sha1": summary["source_code"]["git_blob_sha1"],
        "primary_run": primary,
        "repeat_run": repeat,
        "timing_repeatability": repeatability,
        "public_report_sanitization_verified": True,
        "reproduced": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce the frozen NOEMA-005 Run106 native reports.")
    parser.add_argument("--check", action="store_true", help="verify all raw reports and frozen summary")
    parser.parse_args()
    result = reproduce()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
