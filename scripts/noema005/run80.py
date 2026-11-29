from __future__ import annotations

import array
import gzip
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
DATA_DIR = REPO_ROOT / "data" / "noema-005"
GROUPS = 4_194_304
REPETITIONS = 5
WORKERS = [1, 2, 4, 8]
LAYOUTS = ("interleaved", "grouped")
CHUNK_GROUPS = 65_536


def read_text(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def cpu_model() -> str | None:
    text = read_text("/proc/cpuinfo")
    if not text:
        return None
    for line in text.splitlines():
        if line.lower().startswith("model name"):
            return line.split(":", 1)[1].strip()
    return None


def cgroup_cpu() -> dict:
    raw = read_text("/sys/fs/cgroup/cpu.max")
    if raw:
        quota, period = raw.split()
        equivalents = None if quota == "max" else round(int(quota) / int(period), 6)
        return {"cpu_max": raw, "quota_cpu_equivalents": equivalents}
    return {"cpu_max": None, "quota_cpu_equivalents": None}


def cgroup_memory() -> dict:
    raw = read_text("/sys/fs/cgroup/memory.max")
    return {"memory_max_bytes": None if raw in (None, "max") else int(raw)}


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def make_input(layout: str, path: Path) -> tuple[str, int]:
    if sys.byteorder != "little":
        raise RuntimeError("The frozen protocol requires a little-endian IEEE-754 host")
    with path.open("wb") as output:
        if layout == "interleaved":
            chunk = array.array("d", [1.0e16, 1.0, -1.0e16] * CHUNK_GROUPS)
            for _ in range(GROUPS // CHUNK_GROUPS):
                chunk.tofile(output)
        elif layout == "grouped":
            for value in (1.0e16, 1.0, -1.0e16):
                chunk = array.array("d", [value] * CHUNK_GROUPS)
                for _ in range(GROUPS // CHUNK_GROUPS):
                    chunk.tofile(output)
        else:
            raise ValueError(layout)
    return hash_file(path), path.stat().st_size


def run() -> dict:
    gcc = subprocess.run(
        ["gcc", "--version"], check=True, capture_output=True, text=True
    ).stdout.splitlines()[0]
    macros = subprocess.run(
        ["gcc", "-dM", "-E", "-fopenmp", "-"],
        input="",
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    openmp_macro = next(
        (line.split()[2] for line in macros.splitlines() if line.startswith("#define _OPENMP ")),
        None,
    )
    cpuinfo = read_text("/proc/cpuinfo") or ""
    virtualization = "KVM (hypervisor flag in /proc/cpuinfo)" if "hypervisor" in cpuinfo else "not detected"
    binary = None
    all_rows = []
    inputs = []
    env = os.environ.copy()
    env.update({
        "OMP_DYNAMIC": "FALSE",
        "OMP_PROC_BIND": "close",
        "OMP_PLACES": "cores",
        "OMP_WAIT_POLICY": "PASSIVE",
    })

    with tempfile.TemporaryDirectory(prefix="noema-run80-") as temp_dir:
        temp = Path(temp_dir)
        binary = temp / "run80_openmp"
        subprocess.run(
            [
                "gcc", "-O3", "-fopenmp", "-std=c11", "-march=native",
                "-fno-fast-math", "-ffp-contract=off",
                str(SCRIPT_DIR / "run80_openmp.c"), "-o", str(binary),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        for layout in LAYOUTS:
            input_path = temp / (layout + ".bin")
            digest, size = make_input(layout, input_path)
            inputs.append({
                "layout": layout,
                "sha256": digest,
                "bytes": size,
                "groups": GROUPS,
                "elements": 3 * GROUPS,
                "expected_exact_sum": GROUPS,
                "generation": "IEEE-754 binary64; little-endian; deterministic repeated cancellation pattern",
            })
            for workers in WORKERS:
                process = subprocess.run(
                    [str(binary), str(input_path), str(GROUPS), str(workers), str(REPETITIONS)],
                    check=True,
                    capture_output=True,
                    text=True,
                    env=env,
                )
                lines = process.stdout.strip().splitlines()
                header = lines[0].split(",")
                for line in lines[1:]:
                    values = line.split(",")
                    row = dict(zip(header, values))
                    row["layout"] = layout
                    row["requested_workers"] = int(row["requested_workers"])
                    row["actual_workers"] = int(row["actual_workers"])
                    row["repetition"] = int(row["repetition"])
                    row["phase"] = "warmup" if row["repetition"] == 0 else "measured"
                    row["wall_seconds"] = float(row["wall_seconds"])
                    row["process_cpu_seconds"] = float(row["process_cpu_seconds"])
                    row["result"] = float(row["result"])
                    row["exact_match"] = row["exact_match"] == "1"
                    row["peak_rss_kib"] = int(row["peak_rss_kib"])
                    all_rows.append(row)

    actual_counts = sorted({row["actual_workers"] for row in all_rows})
    return {
        "schema_version": 1,
        "experiment_id": "NOEMA-2026-005-RUN80-OPENMP-CANCELLATION-001",
        "run_date_utc": datetime.now(timezone.utc).date().isoformat(),
        "evidence_status": "REPRODUCED_RESULT",
        "environment": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_model_guest_reported": cpu_model(),
            "visible_cpu_count": os.cpu_count(),
            "virtualization": virtualization,
            "cgroup_cpu": cgroup_cpu(),
            "cgroup_memory": cgroup_memory(),
            "compiler": gcc,
            "compile_flags": [
                "-O3", "-fopenmp", "-std=c11", "-march=native",
                "-fno-fast-math", "-ffp-contract=off",
            ],
            "openmp_macro": openmp_macro,
            "numa_nodes": read_text("/sys/devices/system/node/online"),
        },
        "protocol": {
            "layouts": list(LAYOUTS),
            "algorithms": ["naive", "kahan", "neumaier_state"],
            "requested_workers": WORKERS,
            "repetitions_per_cell": REPETITIONS,
            "warmup_runs_per_cell": 1,
            "schedule": "OpenMP schedule(static)",
            "input_elements_per_layout": 3 * GROUPS,
            "timing": "CLOCK_MONOTONIC_RAW wall time and CLOCK_PROCESS_CPUTIME_ID process CPU time; process high-water RSS from getrusage(RUSAGE_SELF)",
            "correctness": "exact binary64 equality to integer GROUPS; expected sum follows from one +1 per triple/group",
        },
        "inputs": inputs,
        "observed_actual_worker_counts": actual_counts,
        "rows": all_rows,
        "limitations": [
            "One managed KVM x86-64 environment only; not bare-metal, physical-host or independent-host replication.",
            "The guest-reported CPU model and visible CPU count do not identify the underlying physical host or guarantee exclusive cores.",
            "The cgroup CPU quota is four CPU-equivalents while five CPUs are visible; eight workers intentionally oversubscribe the quota.",
            "The cancellation arrays are synthetic and do not represent a production workload.",
            "Peak RSS is a process high-water mark and is not per-algorithm incremental memory or DRAM traffic.",
            "Five repetitions are descriptive; no confidence intervals or general speedup claims are made.",
            "Only static scheduling and one fixed partitioning protocol were tested.",
        ],
    }


if __name__ == "__main__":
    report = run()
    payload = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    raw = payload + b"\n"
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = DATA_DIR / "run80-openmp-raw.json"
    compressed_path = DATA_DIR / "run80-openmp-raw.json.gz"
    raw_path.write_bytes(raw)
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    compressed_path.write_bytes(compressed)
    measured = [row for row in report["rows"] if row["phase"] == "measured"]
    warmups = [row for row in report["rows"] if row["phase"] == "warmup"]
    manifest = {
        "experiment_id": report["experiment_id"],
        "raw_report": raw_path.name,
        "raw_report_sha256": hashlib.sha256(raw).hexdigest(),
        "compressed_artifact": compressed_path.name,
        "compressed_artifact_sha256": hashlib.sha256(compressed).hexdigest(),
        "input_sha256": {item["layout"]: item["sha256"] for item in report["inputs"]},
        "rows_including_warmups": len(report["rows"]),
        "measured_rows": len(measured),
        "measured_exact_matches": sum(row["exact_match"] for row in measured),
        "warmup_rows": len(warmups),
        "warmup_exact_matches": sum(row["exact_match"] for row in warmups),
        "actual_worker_counts": report["observed_actual_worker_counts"],
    }
    (DATA_DIR / "run80-openmp-manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))
