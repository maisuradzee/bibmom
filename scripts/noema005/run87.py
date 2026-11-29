from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "run87_openmp.c"
PATTERN = (1.0e16, 1.0, -1.0e16, 1.0)
DEFAULT_N = 33_554_432
DEFAULT_REPETITIONS = 5


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def input_sha256(n: int) -> str:
    import struct
    if sys.byteorder != "little":
        raise RuntimeError("Run87 frozen input is defined for little-endian hosts only")
    block = struct.pack("<4d", *PATTERN) * 65_536
    digest = hashlib.sha256()
    groups = n // 4
    while groups >= 65_536:
        digest.update(block)
        groups -= 65_536
    if groups:
        digest.update(struct.pack("<4d", *PATTERN) * groups)
    return digest.hexdigest()


def read_text(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def cgroup_snapshot() -> dict:
    return {
        key: read_text(path)
        for key, path in (
            ("cpu_max", "/sys/fs/cgroup/cpu.max"),
            ("cpuset", "/sys/fs/cgroup/cpuset.cpus.effective"),
            ("memory_max", "/sys/fs/cgroup/memory.max"),
            ("cpu_stat", "/sys/fs/cgroup/cpu.stat"),
        )
        if read_text(path) is not None
    }


def quota_equivalents(value: str | None) -> float | None:
    if not value:
        return None
    parts = value.split()
    if len(parts) != 2 or parts[1] == "max":
        return None
    try:
        return int(parts[0]) / int(parts[1])
    except (ValueError, ZeroDivisionError):
        return None


def counter(snapshot: dict, name: str) -> int | None:
    text = snapshot.get("cpu_stat") or ""
    match = re.search(rf"^{re.escape(name)} (\d+)$", text, re.M)
    return int(match.group(1)) if match else None


def environment() -> dict:
    lscpu = subprocess.run(["lscpu"], capture_output=True, text=True, check=False).stdout

    def match(pattern: str) -> str | None:
        found = re.search(pattern, lscpu, re.M)
        return found.group(1).strip() if found else None

    cgroup = cgroup_snapshot()
    cpuinfo = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace")
    compiler = subprocess.run(["gcc", "--version"], capture_output=True, text=True, check=False)
    return {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "byteorder": sys.byteorder,
        "cpu_model_guest_reported": match(r"^Model name:\s*(.+)$"),
        "numa_nodes": int(match(r"^NUMA node\(s\):\s*(\d+)$")) if match(r"^NUMA node\(s\):\s*(\d+)$") else None,
        "visible_cpus": os.cpu_count(),
        "virtualization": "KVM" if "hypervisor" in cpuinfo.lower() else "unknown",
        "cgroup": cgroup,
        "cpu_quota_equivalents": quota_equivalents(cgroup.get("cpu_max")),
        "memory_limit_bytes": int(cgroup["memory_max"]) if cgroup.get("memory_max", "").isdigit() else None,
        "compiler": compiler.stdout.splitlines()[0] if compiler.stdout else None,
        "openmp": "enabled via -fopenmp",
        "omp_environment": {key: os.environ.get(key) for key in ("OMP_DYNAMIC", "OMP_PROC_BIND", "OMP_PLACES")},
        "hardware_dram_counters": "not available",
        "physical_host_replication": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=DEFAULT_N)
    parser.add_argument("--repetitions", type=int, default=DEFAULT_REPETITIONS)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.n <= 0 or args.n % 4 or args.repetitions < 1:
        parser.error("--n must be positive and divisible by 4; --repetitions must be positive")
    compiler = shutil.which("gcc")
    if not compiler:
        raise SystemExit("GCC is required for the native OpenMP reproduction")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    binary = args.output_dir / "run87-openmp"
    flags = ["-std=c11", "-O3", "-fopenmp", "-march=native", "-fno-fast-math", "-ffp-contract=off", "-Wall", "-Wextra", "-Werror"]
    compile_command = [compiler, *flags, str(SOURCE), "-lm", "-o", str(binary)]
    subprocess.run(compile_command, check=True, capture_output=True, text=True)
    os.environ.update({"OMP_DYNAMIC": "FALSE", "OMP_PROC_BIND": "close", "OMP_PLACES": "cores"})
    env = os.environ.copy()
    before = cgroup_snapshot()
    process = subprocess.run([str(binary), str(args.n), str(args.repetitions)], check=True, capture_output=True, text=True, env=env)
    after = cgroup_snapshot()
    raw_path = args.output_dir / "run87-openmp-raw.csv"
    raw_path.write_text(process.stdout, encoding="utf-8", newline="")
    with raw_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    measured = [row for row in rows if int(row["rep"]) > 0]
    expected = 2 * (args.n // 4)
    cells = []
    for algorithm in ("naive", "kahan", "neumaier_serial", "neumaier_tree"):
        for threads in (1, 2, 4):
            cell = [row for row in measured if row["algorithm"] == algorithm and int(row["requested_threads"]) == threads]
            times = [float(row["seconds"]) for row in cell]
            results = [float(row["result"]) for row in cell]
            cells.append({
                "algorithm": algorithm,
                "requested_threads": threads,
                "actual_team_counts": sorted({int(row["actual_team"]) for row in cell}),
                "repetitions": len(cell),
                "median_seconds": statistics.median(times),
                "min_seconds": min(times),
                "max_seconds": max(times),
                "median_effective_scan_GBps": statistics.median(float(row["effective_GBps"]) for row in cell),
                "exact_runs": sum(result == expected for result in results),
                "results": results,
                "maxrss_kib": max(int(row["maxrss_kib"]) for row in cell),
            })
    raw_bytes = raw_path.read_bytes()
    source_bytes = SOURCE.read_bytes()
    before_throttled = counter(before, "nr_throttled")
    after_throttled = counter(after, "nr_throttled")
    before_usec = counter(before, "throttled_usec")
    after_usec = counter(after, "throttled_usec")
    runner_bytes = Path(__file__).read_bytes()
    runner_blob_sha1 = git_blob_sha1(runner_bytes)
    manifest = {
        "schema_version": 1,
        "study_id": "NOEMA-2026-005",
        "run_id": "NOEMA-005-RUN87-KVM-REPEAT",
        "date": "2026-11-29",
        "evidence_status": "REPRODUCED_RESULT",
        "input": {
            "generator": "deterministic repeating IEEE-754 binary64 pattern [1e16, 1, -1e16, 1]",
            "n_values": args.n,
            "bytes": args.n * 8,
            "pattern_values": list(PATTERN),
            "groups": args.n // 4,
            "exact_sum": expected,
            "sha256": input_sha256(args.n),
            "endianness": "little",
        },
        "protocol": {
            "warmups_per_cell": 1,
            "measured_repetitions_per_cell": args.repetitions,
            "requested_threads": [1, 2, 4],
            "algorithms": ["naive", "kahan", "neumaier_serial", "neumaier_tree"],
            "scheduling": "contiguous static partition by OpenMP worker",
            "compiler_command": [compiler, *flags, "scripts/noema005/run87_openmp.c", "-lm", "-o", "<output-dir>/run87-openmp"],
            "command": ["<output-dir>/run87-openmp", str(args.n), str(args.repetitions)],
            "environment_variables": {"OMP_DYNAMIC": "FALSE", "OMP_PROC_BIND": "close", "OMP_PLACES": "cores"},
        },
        "environment": environment(),
        "cgroup_before": before,
        "cgroup_after": after,
        "cgroup_delta": {
            "nr_throttled": after_throttled - before_throttled if before_throttled is not None and after_throttled is not None else None,
            "throttled_usec": after_usec - before_usec if before_usec is not None and after_usec is not None else None,
        },
        "counts": {
            "rows_total": len(rows),
            "warmup_rows": sum(int(row["rep"]) == 0 for row in rows),
            "measured_rows": len(measured),
            "cells": len(cells),
        },
        "summary": {
            "expected_exact_result": expected,
            "measured_exact_runs": sum(cell["exact_runs"] for cell in cells),
            "measured_runs": len(measured),
            "cells": cells,
        },
        "raw_artifact": {"path": raw_path.name, "sha256": sha256_bytes(raw_bytes), "bytes": len(raw_bytes)},
        "source": {"path": "scripts/noema005/run87_openmp.c", "sha256": sha256_bytes(source_bytes), "bytes": len(source_bytes)},
        "runner": {"path": "scripts/noema005/run87.py", "git_blob_sha1": runner_blob_sha1, "bytes": len(runner_bytes)},
        "limitations": [
            "This is one managed KVM x86-64 container run, not bare-metal or independent-host replication.",
            "The guest-reported CPU model and four-CPU-equivalent quota match the recorded Run82 environment class; this is a repeat, not a different architecture or host.",
            "The input is a synthetic cancellation fixture, not a representative production workload.",
            "Five measured repetitions per cell are descriptive; no confidence intervals or broad speedup claims are justified.",
            "Effective scan throughput is input bytes divided by wall time, not measured DRAM bandwidth.",
            "ru_maxrss is process high-water RSS, not per-algorithm incremental memory.",
            "No physical ARM64, NUMA scaling, hardware DRAM/cache counters or controlled CPU-frequency data were available.",
        ],
    }
    manifest_path = args.output_dir / "run87-openmp-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(manifest_path), "summary": manifest["summary"], "environment": manifest["environment"], "stderr": process.stderr}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
