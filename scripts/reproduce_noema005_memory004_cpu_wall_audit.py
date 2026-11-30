#!/usr/bin/env python3
"""Reproduce the process-CPU/wall attribution audit from frozen MEMORY-004 bytes."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005"
MANIFEST = DATA / "memory-working-set-counterbalanced-sweep-run118-2026-11-30.manifest.json"
MANIFEST_SCHEMA = DATA / "memory-working-set-counterbalanced-sweep-run118-2026-11-30.manifest.schema.json"
PAYLOAD = DATA / "raw/memory-working-set-counterbalanced-sweep-run118-2026-11-30.json.gz.b64"
EXPECTED = DATA / "memory004-process-cpu-wall-audit-run118-2026-11-30.json"
EXPECTED_SCHEMA = DATA / "memory004-process-cpu-wall-audit-run118-2026-11-30.schema.json"

try:
    from scripts import reproduce_noema005_counterbalanced_sweep_run118 as frozen_sweep
except ModuleNotFoundError:
    import reproduce_noema005_counterbalanced_sweep_run118 as frozen_sweep

decode_payload = frozen_sweep.decode_payload
validate_frozen_report = frozen_sweep.validate_frozen_report
reproduce_sweep = frozen_sweep.reproduce

SOURCE_PINS = {
    "scripts/noema005_memory_bandwidth_benchmark.c": "8cd072540f8c2ef7ba388055a75e0439660d3cbc",
    "scripts/noema005_memory_bandwidth_counterbalanced.c": "82fd3b1c1d40db76bd81e6ae2296144f1472249e",
    "scripts/run_noema005_memory_bandwidth_counterbalanced.py": "b686b01f44884434d3b5f012bd35e926340a2a9e",
    "scripts/reproduce_noema005_counterbalanced_sweep_run118.py": "d8f0e32c80ea2b2fc27dac5fc4e363950cbcaa06",
}
MANIFEST_BLOB_SHA1 = "1c12a652e0c25338feac4c54417b5b5eb7c4bebf"
FROZEN_SOURCE_PATHS = {
    "scripts/noema005_memory_bandwidth_benchmark.c": "data/noema-005/frozen-sources/run118/noema005_memory_bandwidth_benchmark.c",
    "scripts/noema005_memory_bandwidth_counterbalanced.c": "data/noema-005/frozen-sources/run118/noema005_memory_bandwidth_counterbalanced.c",
    "scripts/run_noema005_memory_bandwidth_counterbalanced.py": "data/noema-005/frozen-sources/run118/run_noema005_memory_bandwidth_counterbalanced.py",
    "scripts/reproduce_noema005_counterbalanced_sweep_run118.py": "data/noema-005/frozen-sources/run118/reproduce_noema005_counterbalanced_sweep_run118.py",
}
REPORTED_CPU_TOLERANCE = 0.05


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def summarize_report(report: dict[str, Any], manifest: dict[str, Any]) -> dict[str, Any]:
    host = report.get("provenance", {})
    cpu_count = host.get("cpu_count")
    if type(cpu_count) is not int or cpu_count < 1:
        raise ValueError("reported cpu_count is required for the explicitly labelled diagnostic comparison")
    working_sets = report.get("working_sets")
    if not isinstance(working_sets, list) or len(working_sets) != 4:
        raise ValueError("MEMORY-004 must contain exactly four working sets")

    rows: list[dict[str, Any]] = []
    per_working_set: list[dict[str, Any]] = []
    threshold = cpu_count + REPORTED_CPU_TOLERANCE
    for item in working_sets:
        native = item.get("report", {})
        cases = native.get("cases")
        if not isinstance(cases, list) or len(cases) != 15:
            raise ValueError("each working set must contain exactly 15 cases")
        local: list[dict[str, Any]] = []
        for case in cases:
            wall = case.get("wall_samples_ns")
            cpu = case.get("process_cpu_samples_ns")
            if not isinstance(wall, list) or not isinstance(cpu, list) or len(wall) != 5 or len(cpu) != 5:
                raise ValueError("each case must contain five paired wall/process-CPU samples")
            if any(type(value) not in (int, float) or not math.isfinite(value) or value <= 0 for value in wall + cpu):
                raise ValueError("timing samples must be finite positive numbers")
            for round_number, (wall_ns, cpu_ns) in enumerate(zip(wall, cpu), start=1):
                row = {
                    "size": item["label"], "method": case["method"],
                    "workers": case["requested_workers"], "round": round_number,
                    "wall_ns": wall_ns, "cpu_ns": cpu_ns, "ratio": cpu_ns / wall_ns,
                }
                rows.append(row)
                local.append(row)
        per_working_set.append({
            "working_set": item["label"],
            "sample_pairs": len(local),
            "process_cpu_gt_wall_count": sum(row["cpu_ns"] > row["wall_ns"] for row in local),
            "ratio_above_reported_cpu_count_plus_0_05": sum(row["ratio"] > threshold for row in local),
            "max_process_cpu_to_wall_ratio": round(max(row["ratio"] for row in local), 6),
        })

    if len(rows) != 300:
        raise ValueError("expected exactly 300 paired timing samples")
    serial = [row for row in rows if row["method"].startswith("serial_")]
    flagged = [row for row in rows if row["ratio"] > threshold]
    maximum = max(rows, key=lambda row: row["ratio"])
    return {
        "schema_version": 1,
        "audit_id": "NOEMA-2026-005-MEMORY-004-CPU-WALL-AUDIT",
        "study_id": "NOEMA-2026-005",
        "experiment_id": "NOEMA-2026-005-MEMORY-004",
        "audited_at": "2026-11-30",
        "repository_main_sha": "f35e858db9c517b43d2d21720ce7a086c8160648",
        "evidence_status": "REPRODUCED_RESULT",
        "source": {
            "workflow_run_id": manifest["run_id"],
            "workflow_run_url": manifest["run_url"],
            "artifact_id": manifest["artifact_id"],
            "artifact_zip_sha256": manifest["artifact_zip_sha256"],
            "raw_report_sha256": manifest["raw_report_sha256"],
            "manifest_git_blob_sha1": MANIFEST_BLOB_SHA1,
            "tested_head_sha": manifest["tested_head_sha"],
            "benchmark_source_git_blob_sha1": SOURCE_PINS["scripts/noema005_memory_bandwidth_benchmark.c"],
            "counterbalanced_source_git_blob_sha1": SOURCE_PINS["scripts/noema005_memory_bandwidth_counterbalanced.c"],
            "runner_script_git_blob_sha1": SOURCE_PINS["scripts/run_noema005_memory_bandwidth_counterbalanced.py"],
            "frozen_reproducer_git_blob_sha1": SOURCE_PINS["scripts/reproduce_noema005_counterbalanced_sweep_run118.py"],
        },
        "host": {
            "machine": host["machine"],
            "platform_family": "GitHub-hosted AWS Linux x86-64",
            "reported_cpu_count": cpu_count,
            "effective_cpuset_recorded": False,
            "cgroup_cpu_quota_recorded": False,
            "per_thread_cpu_samples_recorded": False,
            "process_cpu_clock": "CLOCK_PROCESS_CPUTIME_ID",
            "wall_clock": "CLOCK_MONOTONIC",
        },
        "methodology": {
            "sample_pairs": len(rows),
            "working_set_count": len(working_sets),
            "cases_per_working_set": 15,
            "repetitions_per_case": 5,
            "diagnostic_ratio_threshold": round(threshold, 2),
            "threshold_basis": "reported cpu_count + 0.05; not an effective cpuset, CPU quota or statistical confidence bound",
            "aggregation": "Recomputed from paired raw process_cpu_samples_ns and wall_samples_ns; no ratio-of-medians calculation.",
        },
        "results": {
            "process_cpu_gt_wall_count": sum(row["cpu_ns"] > row["wall_ns"] for row in rows),
            "ratio_above_reported_cpu_count_plus_0_05_count": len(flagged),
            "serial_sample_pairs": len(serial),
            "serial_process_cpu_gt_wall_count": sum(row["cpu_ns"] > row["wall_ns"] for row in serial),
            "serial_ratio_above_reported_cpu_count_plus_0_05_count": sum(row["ratio"] > threshold for row in serial),
            "max_process_cpu_to_wall_ratio": round(maximum["ratio"], 6),
            "max_ratio_working_set": maximum["size"],
            "max_ratio_case": f'{maximum["method"]}@{maximum["workers"]}',
            "max_ratio_round": maximum["round"],
            "flagged_working_sets": sorted({row["size"] for row in flagged}),
            "per_working_set": per_working_set,
        },
        "interpretation": (
            "The archived report contains 300 paired process-CPU/wall samples. Nineteen ratios exceed "
            "the reported four-CPU count plus a 0.05 diagnostic margin; all 19 are in the 24 MiB "
            "working-set group. Five flagged samples belong to serial_naive@1. The report does not "
            "record effective CPU affinity/cpuset, cgroup quota or per-thread CPU samples, so this is "
            "a measurement/provenance warning rather than proof of a host or code defect. "
            "CLOCK_PROCESS_CPUTIME_ID is process-wide and must not be presented as CPU time attributable "
            "solely to the named reduction kernel. Preserve wall-time samples as descriptive one-host "
            "data only; no general speedup ranking is justified."
        ),
        "limitations": [
            "The result is a deterministic re-analysis of one frozen hosted x86-64 artifact, not a new benchmark execution.",
            "The runner reports four CPUs, but the report does not include sched_getaffinity, effective cpuset, cgroup cpu.max ancestry or per-thread cgroup membership.",
            "CLOCK_PROCESS_CPUTIME_ID aggregates CPU time across process threads; no worker-local CLOCK_THREAD_CPUTIME_ID samples were recorded in this MEMORY-004 report.",
            "The 0.05 margin is a diagnostic tolerance, not a confidence interval or a validated effective-capacity bound.",
            "Five repetitions per case on one hosted runner do not support general algorithm rankings or physical-host performance claims.",
            "The finding does not invalidate the separately reproduced numerical-correctness counts.",
        ],
        "privacy": {
            "raw_host_instance_id_included": False,
            "process_or_thread_ids_included": False,
            "exact_affinity_or_cgroup_paths_included": False,
            "personal_data_included": False,
            "raw_timing_samples_duplicated": False,
        },
    }


def reproduce() -> dict[str, Any]:
    # The existing reproducer validates manifest, compressed/raw digests, schemas,
    # protocol bytes, schedule bytes and the tested experiment head. Historical source
    # bytes are read from immutable snapshots so current benchmark edits do not rewrite
    # Run118 provenance.
    reproduce_sweep()
    manifest_bytes = MANIFEST.read_bytes()
    if git_blob_sha1(manifest_bytes) != MANIFEST_BLOB_SHA1:
        raise ValueError("Run118 manifest Git blob SHA-1 differs from the audit pin")
    for original_path, expected_sha in SOURCE_PINS.items():
        snapshot_path = FROZEN_SOURCE_PATHS[original_path]
        actual = git_blob_sha1((ROOT / snapshot_path).read_bytes())
        if actual != expected_sha:
            raise ValueError(f"frozen source snapshot drift: {snapshot_path}")
    manifest = json.loads(manifest_bytes)
    raw = decode_payload(PAYLOAD.read_text(encoding="ascii"), manifest)
    validate_frozen_report(raw, manifest)
    result = summarize_report(json.loads(raw), manifest)
    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
    if result != expected:
        raise ValueError("recomputed CPU/wall audit differs from the frozen derived snapshot")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the frozen audit (default action)")
    parser.parse_args()
    result = reproduce()
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    print("PASS: MEMORY-004 CPU/wall attribution audit reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
