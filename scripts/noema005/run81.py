from __future__ import annotations

import array
import csv
import gzip
import hashlib
import json
import os
import platform
import statistics
import subprocess
import tempfile
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "noema-005"
GROUPS = 4_194_304
REPETITIONS = 4
WORKERS = [1, 2, 4]
SCHEDULES = ["static", "dynamic"]
CHUNKS = [4096, 65536]
LAYOUTS = ["interleaved", "grouped"]
LIMITATIONS = [
    "One managed KVM x86-64 guest only; this is not bare-metal or independent-host replication.",
    "Five CPUs were visible but the cgroup quota was four CPU-equivalents; no worker count above four was used.",
    "Inputs are deterministic synthetic cancellation fixtures, not representative production workloads.",
    "Four measured repetitions per cell are descriptive; no confidence interval or general speedup claim is made.",
    "ru_maxrss is process high-water RSS, not per-algorithm incremental memory or DRAM traffic.",
    "No physical ARM64, NUMA scaling, hardware performance counters or DRAM-bandwidth measurements were available.",
    "Dynamic scheduling results depend on this fixture, runtime, chunk sizes and guest resource quota."
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def make_input(layout: str, path: Path) -> dict:
    chunk_groups = 65_536
    with path.open("wb") as output:
        if layout == "interleaved":
            values = array.array("d", [1.0e16, 1.0, -1.0e16] * chunk_groups)
            for _ in range(GROUPS // chunk_groups):
                values.tofile(output)
        else:
            for value in (1.0e16, 1.0, -1.0e16):
                values = array.array("d", [value] * chunk_groups)
                for _ in range(GROUPS // chunk_groups):
                    values.tofile(output)
    return {
        "layout": layout,
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
        "groups": GROUPS,
        "elements": 3 * GROUPS,
        "expected_exact_sum": GROUPS,
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).with_name("run81_openmp.c")
    executable = DATA_DIR / "run81_openmp"
    compiler = subprocess.run(["gcc", "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]
    macro_output = subprocess.run(
        ["gcc", "-dM", "-E", "-fopenmp", "-"], input="", capture_output=True, text=True, check=True
    ).stdout
    openmp_macro = next((line.split()[2] for line in macro_output.splitlines() if line.startswith("#define _OPENMP ")), None)
    compile_flags = ["-O3", "-fopenmp", "-std=c11", "-march=native", "-fno-fast-math", "-ffp-contract=off"]
    subprocess.run(["gcc", *compile_flags, str(source), "-o", str(executable)], check=True)

    environment = os.environ.copy()
    environment.update({"OMP_DYNAMIC": "FALSE", "OMP_PROC_BIND": "close", "OMP_PLACES": "cores", "OMP_WAIT_POLICY": "PASSIVE"})
    rows = []
    inputs = []
    with tempfile.TemporaryDirectory(prefix="noema-run81-") as temporary:
        temporary_path = Path(temporary)
        for layout in LAYOUTS:
            input_path = temporary_path / f"{layout}.bin"
            inputs.append(make_input(layout, input_path))
            for schedule in SCHEDULES:
                for chunk in CHUNKS:
                    for workers in WORKERS:
                        output = subprocess.run(
                            [str(executable), str(input_path), str(GROUPS), str(workers), schedule, str(chunk), str(REPETITIONS)],
                            capture_output=True, text=True, check=True, env=environment
                        ).stdout.splitlines()
                        for row in csv.DictReader(output):
                            row["layout"] = layout
                            for key in ("chunk", "requested_workers", "actual_workers", "repetition", "peak_rss_kib"):
                                row[key] = int(row[key])
                            for key in ("wall_seconds", "process_cpu_seconds", "result"):
                                row[key] = float(row[key])
                            row["exact_match"] = row["exact_match"] == "1"
                            rows.append(row)

    cpuinfo = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace")
    environment_meta = {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_model_guest_reported": next((line.split(":", 1)[1].strip() for line in cpuinfo.splitlines() if line.lower().startswith("model name")), None),
        "visible_cpu_count": os.cpu_count(),
        "virtualization": "KVM" if "hypervisor" in cpuinfo else "not detected",
        "cgroup_cpu_max": Path("/sys/fs/cgroup/cpu.max").read_text().strip() if Path("/sys/fs/cgroup/cpu.max").exists() else None,
        "cgroup_memory_max": Path("/sys/fs/cgroup/memory.max").read_text().strip() if Path("/sys/fs/cgroup/memory.max").exists() else None,
        "numa_nodes": Path("/sys/devices/system/node/online").read_text().strip() if Path("/sys/devices/system/node/online").exists() else None,
        "compiler": compiler,
        "compile_flags": compile_flags,
        "openmp_macro": openmp_macro,
    }

    raw = {
        "schema_version": 1,
        "experiment_id": "NOEMA-2026-005-RUN81-SCHEDULE-TREE-001",
        "run_date_utc": time.strftime("%Y-%m-%d", time.gmtime()),
        "evidence_status": "REPRODUCED_RESULT",
        "environment": environment_meta,
        "protocol": {
            "groups_per_layout": GROUPS,
            "elements_per_layout": 3 * GROUPS,
            "bytes_per_layout": inputs[0]["bytes"],
            "layouts": LAYOUTS,
            "algorithms": ["serial_state_merge", "pairwise_tree_state_merge"],
            "schedules": SCHEDULES,
            "chunk_sizes": CHUNKS,
            "requested_workers": WORKERS,
            "repetitions_per_cell": REPETITIONS,
            "warmup_runs_per_cell": 1,
            "timing": "CLOCK_MONOTONIC_RAW wall; CLOCK_PROCESS_CPUTIME_ID process CPU; ru_maxrss process high-water",
        },
        "inputs": inputs,
        "observed_actual_worker_counts": sorted({row["actual_workers"] for row in rows}),
        "rows": rows,
        "limitations": LIMITATIONS,
    }
    raw_path = DATA_DIR / "run81-openmp-raw.json"
    raw_path.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (DATA_DIR / "run81-openmp-raw.json.gz").write_bytes(gzip.compress(raw_path.read_bytes(), compresslevel=9, mtime=0))

    measured = [row for row in rows if row["phase"] == "measured"]
    cells = defaultdict(list)
    for row in measured:
        key = (row["layout"], row["schedule"], row["chunk"], row["requested_workers"], row["algorithm"])
        cells[key].append(row)

    cell_summaries = []
    for key, values in sorted(cells.items()):
        cell_summaries.append({
            "layout": key[0], "schedule": key[1], "chunk": key[2], "workers": key[3], "algorithm": key[4],
            "measured_runs": len(values), "exact_matches": sum(value["exact_match"] for value in values),
            "median_wall_seconds": round(statistics.median(value["wall_seconds"] for value in values), 9),
            "median_process_cpu_seconds": round(statistics.median(value["process_cpu_seconds"] for value in values), 9),
            "median_cpu_wall_ratio": round(statistics.median(value["process_cpu_seconds"] / value["wall_seconds"] for value in values if value["wall_seconds"] > 0), 6),
            "peak_rss_kib_max": max(value["peak_rss_kib"] for value in values),
        })

    def median_for(layout: str, schedule: str, chunk: int, workers: int, algorithm: str) -> float:
        return statistics.median(row["wall_seconds"] for row in cells[(layout, schedule, chunk, workers, algorithm)])

    speedups = []
    tree_serial = []
    dynamic_static = []
    for layout in LAYOUTS:
        for schedule in SCHEDULES:
            for chunk in CHECKS:
                for algorithm in ("pairwise_tree_state_merge", "serial_state_merge"):
                    speedups.append(median_for(layout, schedule, chunk, 1, algorithm) / median_for(layout, schedule, chunk, 4, algorithm))
        for schedule in SCHEDULES: 
            for chunk in CHECKS:
                for workers in WORKERS:
                    tree_serial.append(median_for(layout, schedule, chunk, workers, "pairwise_tree_state_merge") / median_for(layout, schedule, chunk, workers, "serial_state_merge"))
        for chunk in CHECKS:
            for algorithm in ("pairwise_tree_state_merge", "serial_state_merge"):
                dynamic_static.append(median_for(layout, "dynamic", chunk, 4, algorithm) / median_for(layout, "static", chunk, 4, algorithm))

    summary = {
        "experiment_id": raw["experiment_id"],
        "environment": environment_meta,
        "input_sha256": {item["layout"]: item["sha256"] for item in inputs},
        "measured_rows": len(measured),
        "warmup_rows": len(rows) - len(measured),
        "exact_matches": sum(row["exact_match"] for row in measured),
        "observed_actual_worker_counts": raw["observed_actual_worker_counts"],
        "analysis": {
            "four_vs_one_speedup": {"comparisons": len(speedups), "median": round(statistics.median(speedups), 6), "minimum": round(min(speedups), 6), "maximum": round(max(speedups), 6)},
            "dynamic_vs_static_wall_ratio_at_four_workers": {"comparisons": len(dynamic_statik), "dynamic_faster_comparisons": sum(value < 1 for value in dynamic_static), "median": round(statistics.median(dynamic_static), 6), "minimum": round(min(dynamic_static), 6), "maximum": round(max(dynamic_static), 6)},
            "pairwise_tree_vs_serial_wall_ratio": {"comparisons": len(tree_serial), "median": round(statistics.median(tree_serial), 6), "minimum": round(min(tree_serial), 6), "maximum": round(max(tree_serial), 6)},
            "peak_rss_kib_max": max(row["peak_rss_kib"] for row in measured),
        },
        "cells": cell_summaries,
    }
    summary_bytes = (json.dumps(summary, indent=2, sort_keys=True) + "\n").encode("utf-8")
    (DATA_DIR / "run81-openmp-summary.json.gz").write_bytes(gzip.compress(summary_bytes, compresslevel=9, mtime=0))
    print(json.dumps(summary["analysis"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
