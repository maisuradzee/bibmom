#!/usr/bin/env python3
"""Reproduce the frozen Run125 NOEMA-005 counterbalanced sweep and CPU attribution audit."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import lzma
import math
import sys
import tempfile
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_noema005_memory_working_set_counterbalanced_sweep import validate_counterbalanced_sweep

ARCHIVE = ROOT / "data/noema-005/frozen-results/NOEMA-2026-005-MEMORY-004-run125-2026-11-30.json.xz.b64"
MANIFEST = ROOT / "data/noema-005/frozen-results/NOEMA-2026-005-MEMORY-004-run125-2026-11-30.manifest.json"
MANIFEST_SCHEMA = ROOT / "data/noema-005/frozen-results/NOEMA-2026-005-MEMORY-004-run125-2026-11-30.manifest.schema.json"
PROTOCOL = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-protocol-2026-11-30.json"
PROTOCOL_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-protocol-2026-11-30.schema.json"
RESULT_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-result.schema.json"
SOURCE_PATHS = {
    "counterbalanced_c": ROOT / "data/noema-005/frozen-sources/run125/noema005_memory_bandwidth_counterbalanced.c",
    "algorithm_c": ROOT / "data/noema-005/frozen-sources/run125/noema005_memory_bandwidth_benchmark.c",
    "python_runner": ROOT / "data/noema-005/frozen-sources/run125/run_noema005_memory_bandwidth_counterbalanced.py",
}


def verify_frozen_sources(manifest: dict[str, Any]) -> dict[str, str]:
    if manifest["source_commit_sha"] != manifest["tested_head_sha"]:
        raise ValueError("source snapshot commit does not match the tested head")
    observed = {}
    for name, path in SOURCE_PATHS.items():
        if manifest["source_paths"].get(name) != str(path.relative_to(ROOT)).replace("\\\\", "/"):
            raise ValueError(f"source path differs for {name}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != manifest["source_hashes"][name]:
            raise ValueError(f"frozen source SHA-256 mismatch for {name}")
        observed[name] = digest
    if set(manifest["source_paths"]) != set(manifest["source_hashes"]):
        raise ValueError("source path/hash keys differ")
    return observed


def _close(actual: float, expected: float, tolerance: float = 1e-12) -> bool:
    return math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance)


def load_frozen_report() -> tuple[dict[str, Any], dict[str, Any]]:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    schema = json.loads(MANIFEST_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(manifest)
    verify_frozen_sources(manifest)

    encoded = ARCHIVE.read_text(encoding="ascii").strip()
    compressed = base64.b64decode(encoded, validate=True)
    if len(encoded) != manifest["base64_characters"]:
        raise ValueError("base64 character count mismatch")
    if len(compressed) != manifest["compressed_bytes"]:
        raise ValueError("frozen xz archive byte length mismatch")
    if hashlib.sha256(compressed).hexdigest() != manifest["compressed_sha256"]:
        raise ValueError("frozen xz archive SHA-256 mismatch")

    raw = lzma.decompress(compressed)
    if len(raw) != manifest["raw_json_bytes"]:
        raise ValueError("decompressed JSON byte length mismatch")
    if hashlib.sha256(raw).hexdigest() != manifest["raw_json_sha256"]:
        raise ValueError("decompressed JSON SHA-256 mismatch")
    return json.loads(raw), manifest


def reproduce() -> dict[str, Any]:
    report, manifest = load_frozen_report()
    with tempfile.TemporaryDirectory(prefix="noema005-run125-") as directory:
        report_path = Path(directory) / "sweep.json"
        report_path.write_bytes(json.dumps(report, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        summary = validate_counterbalanced_sweep(report_path, PROTOCOL, PROTOCOL_SCHEMA, RESULT_SCHEMA)

    if summary["tested_head_sha"] != manifest["tested_head_sha"]:
        raise ValueError("frozen result tested-head SHA mismatch")
    if summary["working_sets"] != 4 or summary["total_measured_runs"] != 300:
        raise ValueError("frozen result working-set or measurement count mismatch")
    if summary["host_context_consistent"] is not True:
        raise ValueError("frozen result host context is not consistent")
    if summary["counterbalanced_schedule_sha256"] != manifest["schedule_sha256"]:
        raise ValueError("frozen counterbalanced schedule SHA-256 mismatch")
    if report["protocol_sha256"] != manifest["protocol_sha256"]:
        raise ValueError("frozen protocol SHA-256 mismatch")

    all_samples = []
    serial_process_to_thread = []
    speedup_values = {"openmp_long_double": {"4": [], "8": []}, "openmp_neumaier_state": {"4": [], "8": []}}
    for working_set in report["working_sets"]:
        report_item = working_set["report"]
        if report_item["process_cpu_window_relation"] != "nested_inside_wall_window":
            raise ValueError("Run125 timing window is not nested")
        cases = {(case["method"], case["requested_workers"]): case for case in report_item["cases"]}
        for case in report_item["cases"]:
            for wall, process_cpu, worker_cpu in zip(
                case["wall_samples_ns"], case["process_cpu_samples_ns"], case["worker_cpu_sum_samples_ns"]
            ):
                all_samples.append((case["method"], case["requested_workers"], wall, process_cpu, worker_cpu))
                if case["method"].startswith("serial_") and case["requested_workers"] == 1:
                    serial_process_to_thread.append(process_cpu / worker_cpu)
        for method in speedup_values:
            for team in ("4", "8"):
                speedup_values[method][team].append(cases[(method, int(team))]["speedup_vs_matching_serial"])

    serial_excess = sum(value > 1.05 for value in serial_process_to_thread)
    process_excess = sum(process_cpu / wall > 4.05 for _, _, wall, process_cpu, _ in all_samples)
    worker_excess = sum(worker_cpu / wall > 4.05 for _, _, wall, _, worker_cpu in all_samples)
    observed = {
        "all_samples": len(all_samples),
        "serial_samples": len(serial_process_to_thread),
        "serial_process_to_thread_cpu_ratio_exceedances": serial_excess,
        "median_serial_process_to_thread_cpu_ratio": math.nan,
        "max_serial_process_to_thread_cpu_ratio": max(serial_process_to_thread),
        "process_cpu_to_wall_exceedances": process_excess,
        "max_process_cpu_to_wall_ratio": max(process_cpu / wall for _, _, wall, process_cpu, _ in all_samples),
        "worker_cpu_sum_to_wall_exceedances": worker_excess,
        "max_worker_cpu_sum_to_wall_ratio": max(worker_cpu / wall for _, _, wall, _, worker_cpu in all_samples),
    }
    import statistics
    observed["median_serial_process_to_thread_cpu_ratio"] = statistics.median(serial_process_to_thread)
    expected = manifest["cpu_attribution"]
    for key, value in observed.items():
        if isinstance(value, float):
            if not _close(value, expected[key]):
                raise ValueError(f"CPU attribution metric differs: {key}")
        elif value != expected[key]:
            raise ValueError(f"CPU attribution count differs: {key}")

    for method, teams in speedup_values.items():
        for team, values in teams.items():
            expected_values = [
                item["four_worker_speedup" if team == "4" else "eight_worker_speedup"][
                    "long_double" if method == "openmp_long_double" else "neumaier_state"
                ]
                for item in manifest["working_sets"]
            ]
            if any(not _close(a, b) for a, b in zip(values, expected_values)):
                raise ValueError(f"speedup values differ for {method} team {team}")

    return {
        **summary,
        "raw_json_sha256": manifest["raw_json_sha256"],
        "compressed_sha256": manifest["compressed_sha256"],
        "workflow_run_id": manifest["workflow_run_id"],
        "workflow_artifact_id": manifest["workflow_artifact_id"],
        "source_snapshot_status": "verified",
        "cpu_attribution": observed,
        "evidence_status": manifest["evidence_status"],
        "result": "PASS: Run125 frozen sweep, timing-window checks and CPU-attribution diagnostics reproduced",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.parse_args()
    result = reproduce()
    if result["result"].startswith("PASS:"):
        print(result["result"])
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
