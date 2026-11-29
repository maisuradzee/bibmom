from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import zipfile
from pathlib import Path
from typing import Any

METHOD_TO_SERIAL = {
    "threaded_naive_scalar": "serial_naive",
    "threaded_neumaier_scalar": "serial_neumaier",
    "threaded_neumaier_state": "serial_neumaier",
    "threaded_fsum_partials": "serial_math_fsum",
}
METHODS = tuple(METHOD_TO_SERIAL)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def summarize_report(report: dict[str, Any], runner_os: str) -> dict[str, Any]:
    if report.get("experiment_id") != "NOEMA-2026-005-REAL-THREADS-002":
        raise ValueError("unexpected experiment_id")
    env = report.get("environment", {})
    if env.get("machine") != "arm64" or env.get("python_implementation") != "CPython":
        raise ValueError("report is not CPython ARM64")
    if report.get("protocol", {}).get("repetitions") != 30:
        raise ValueError("unexpected repetition count")
    mode = "gil_enabled" if env.get("gil_enabled") else "free_threaded"
    if runner_os not in {"ubuntu", "macos"}:
        raise ValueError("unexpected runner OS")
    if report.get("privacy_sanitization", {}).get("raw_native_thread_ids_removed") is not True:
        raise ValueError("raw native thread IDs were not confirmed removed")

    cases = report.get("threaded_cases", [])
    serial = report.get("serial_baselines", [])
    if len(cases) != 64 or len(serial) != 6:
        raise ValueError("incomplete threaded/serial matrix")

    serial_by_key = {(row["layout"], row["method"]): row for row in serial}
    accuracy = {method: [0, 0] for method in METHODS}
    for case in cases:
        method = case["method"]
        if method not in METHOD_TO_SERIAL:
            raise ValueError(f"unknown method: {method}")
        if case.get("runs") != 30:
            raise ValueError("every threaded case must have 30 repetitions")
        if len(case.get("wall_samples_ns", [])) != 30:
            raise ValueError("threaded wall sample count mismatch")
        if len(case.get("process_cpu_samples_ns", [])) != 30:
            raise ValueError("threaded process CPU sample count mismatch")
        if case.get("native_thread_identity_validated") is not True:
            raise ValueError("native thread identity was not validated")
        counts = case.get("native_thread_counts", [])
        if len(counts) != 30 or any(value != case["worker_count"] for value in counts):
            raise ValueError("native thread count does not match requested workers")
        if "native_thread_ids" in case:
            raise ValueError("raw native thread IDs must not be published")
        baseline = serial_by_key[(case["layout"], METHOD_TO_SERIAL[method])]
        expected_speedup = baseline["median_wall_ns"] / case["median_wall_ns"]
        if abs(expected_speedup - case["speedup_vs_matching_serial_baseline"]) > 1e-7:
            raise ValueError("reported speedup does not reproduce from medians")
        accuracy[method][0] += case["correctly_rounded_runs"]
        accuracy[method][1] += case["runs"]

    for row in serial:
        if row.get("runs") != 30:
            raise ValueError("every serial baseline must have 30 repetitions")
        if len(row.get("wall_samples_ns", [])) != 30:
            raise ValueError("serial wall sample count mismatch")
        if len(row.get("process_cpu_samples_ns", [])) != 30:
            raise ValueError("serial process CPU sample count mismatch")

    neumaier = [case for case in cases if case["method"] == "threaded_neumaier_state"]
    if len(neumaier) != 16:
        raise ValueError("expected 16 Neumaier state configurations")
    cpu_flags = sum(sum(case["cpu_parallelism_ratio_above_1_05"]) for case in neumaier)
    cpu_samples = sum(len(case["cpu_parallelism_ratio_above_1_05"]) for case in neumaier)

    return {
        "runner_os": runner_os,
        "runtime_mode": mode,
        "python_version": env["python_version"],
        "process_cpu_count": env["cpu_count_process"],
        "threaded_configurations": len(cases),
        "threaded_measurements": sum(case["runs"] for case in cases),
        "serial_baseline_measurements": sum(row["runs"] for row in serial),
        "accuracy_by_method": {
            method: {"correct": accuracy[method][0], "total": accuracy[method][1]}
            for method in METHODS
        },
        "neumaier_state": {
            "exact_runs": sum(case["correctly_rounded_runs"] for case in neumaier),
            "total_runs": sum(case["runs"] for case in neumaier),
            "median_speedup": round(
                statistics.median(case["speedup_vs_matching_serial_baseline"] for case in neumaier), 6
            ),
            "configuration_medians_above_1": sum(
                case["speedup_vs_matching_serial_baseline"] > 1 for case in neumaier
            ),
            "cpu_wall_ratio_gt_1_05_runs": cpu_flags,
            "cpu_wall_ratio_samples": cpu_samples,
            "median_tracemalloc_peak_bytes": round(
                statistics.median(case["peak_traced_python_bytes"] for case in neumaier)
            ),
        },
    }


def reproduce(artifact_dir: Path, manifest_path: Path, summary_path: Path) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    expected_artifact_count = len(summary.get("runs", {})) * 4
    if len(manifest.get("artifacts", [])) != expected_artifact_count:
        raise ValueError(f"expected {expected_artifact_count} artifact records")

    per_run_cells: dict[str, list[dict[str, Any]]] = {key: [] for key in summary["runs"]}
    aggregate_accuracy = {method: [0, 0] for method in METHODS}
    aggregate_threaded = 0
    aggregate_serial = 0
    aggregate_configurations = 0
    aggregate_speedups_above_one = 0
    aggregate_cpu = {"gil_enabled": [0, 0], "free_threaded": [0, 0]}
    aggregate_memory = {"gil_enabled": [], "free_threaded": []}

    for artifact in manifest["artifacts"]:
        run_key = str(artifact["run_number"])
        run_meta = summary["runs"][run_key]
        if artifact["workflow_run_id"] != run_meta["workflow_run_id"]:
            raise ValueError("workflow run ID mismatch")
        if artifact["workflow_head_sha"] != run_meta["head_sha"]:
            raise ValueError("workflow head SHA mismatch")
        if artifact["quality_ci_on_that_head"] != run_meta["quality_ci"]:
            raise ValueError("Quality CI metadata mismatch")

        zip_path = artifact_dir / f'{artifact["run_number"]}-{artifact["artifact_name"]}.zip'
        zip_bytes = zip_path.read_bytes()
        if len(zip_bytes) != artifact["artifact_zip_bytes"]:
            raise ValueError(f"artifact ZIP byte count mismatch: {zip_path.name}")
        if _sha256(zip_bytes) != artifact["artifact_zip_sha256"]:
            raise ValueError(f"artifact ZIP SHA-256 mismatch: {zip_path.name}")

        with zipfile.ZipFile(zip_path) as archive:
            names = [name for name in archive.namelist() if name.endswith(".json")]
            if names != [artifact["report_filename"]]:
                raise ValueError(f"unexpected report files in {zip_path.name}")
            report_bytes = archive.read(names[0])
        if len(report_bytes) != artifact["report_bytes"]:
            raise ValueError(f"report byte count mismatch: {zip_path.name}")
        if _sha256(report_bytes) != artifact["report_sha256"]:
            raise ValueError(f"report SHA-256 mismatch: {zip_path.name}")

        report = json.loads(report_bytes)
        runner_os = "ubuntu" if "ubuntu" in artifact["artifact_name"] else "macos"
        cell = summarize_report(report, runner_os)
        expected = next(
            item for item in run_meta["cells"]
            if item["runner_os"] == cell["runner_os"] and item["runtime_mode"] == cell["runtime_mode"]
        )
        for key in (
            "python_version", "process_cpu_count", "threaded_configurations",
            "threaded_measurements", "serial_baseline_measurements", "neumaier_state"
        ):
            if cell[key] != expected[key]:
                raise ValueError(f"frozen cell mismatch for run {run_key}: {key}")
        per_run_cells[run_key].append(cell)
        aggregate_threaded += cell["threaded_measurements"]
        aggregate_serial += cell["serial_baseline_measurements"]
        aggregate_configurations += cell["threaded_configurations"]
        aggregate_speedups_above_one += cell["neumaier_state"]["configuration_medians_above_1"]
        mode = cell["runtime_mode"]
        aggregate_cpu[mode][0] += cell["neumaier_state"]["cpu_wall_ratio_gt_1_05_runs"]
        aggregate_cpu[mode][1] += cell["neumaier_state"]["cpu_wall_ratio_samples"]
        aggregate_memory[mode].append(cell["neumaier_state"]["median_tracemalloc_peak_bytes"])
        for method, counts in cell["accuracy_by_method"].items():
            aggregate_accuracy[method][0] += counts["correct"]
            aggregate_accuracy[method][1] += counts["total"]

    for run_key, cells in per_run_cells.items():
        if len(cells) != 4:
            raise ValueError(f"run {run_key} does not contain four cells")

    computed = {
        "threaded_measurements": aggregate_threaded,
        "serial_baseline_measurements": aggregate_serial,
        "threaded_configurations": aggregate_configurations,
        "accuracy_by_method": {
            method: {"correct": counts[0], "total": counts[1]}
            for method, counts in aggregate_accuracy.items()
        },
        "neumaier_state_configuration_medians_above_1": aggregate_speedups_above_one,
        "neumaier_state_configuration_medians_total": len(summary["runs"]) * 4 * 16,
        "cpu_wall_ratio_gt_1_05": {
            mode: {"runs": counts[0], "total": counts[1]}
            for mode, counts in aggregate_cpu.items()
        },
        "median_tracemalloc_peak_bytes": {
            "gil_enabled": round(statistics.median(aggregate_memory["gil_enabled"])),
            "free_threaded": round(statistics.median(aggregate_memory["free_threaded"])),
            "free_to_gil_ratio": round(
                statistics.median(aggregate_memory["free_threaded"])
                / statistics.median(aggregate_memory["gil_enabled"]), 3
            ),
        },
    }
    if computed != summary["aggregate"]:
        raise ValueError("reproduced aggregate differs from frozen summary")
    return computed


def main() -> None:
    parser = argparse.ArgumentParser(description="Reproduce NOEMA-005 ARM64 30-repeat frozen results.")
    parser.add_argument("--artifact-dir", type=Path, required=True,
                        help="Directory containing <run-number>-<artifact-name>.zip files.")
    parser.add_argument("--manifest", type=Path,
                        default=Path("data/noema-005/arm64-30-repeat-artifact-manifest-2026-11-29.json"))
    parser.add_argument("--summary", type=Path,
                        default=Path("data/noema-005/arm64-30-repeat-aggregate-2026-11-29.json"))
    args = parser.parse_args()
    result = reproduce(args.artifact_dir, args.manifest, args.summary)
    print(json.dumps(result, indent=2, sort_keys=True))
    print("NOEMA-005 ARM64 30-repeat frozen reproduction: PASS")


if __name__ == "__main__":
    main()
