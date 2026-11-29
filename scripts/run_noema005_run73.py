from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import platform
import random
import shutil
import statistics
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/noema005_run73.c"
RAW = ROOT / "data/noema-005/raw/run73-native-openmp-algorithms-raw-2026-11-29.json.gz"
MANIFEST = ROOT / "data/noema-005/run73-native-openmp-algorithms-manifest-2026-11-29.json"
DERIVED = ROOT / "data/noema-005/run73-native-openmp-algorithms-derived-2026-11-29.json.gz"
METHODS = ("naive", "kahan", "neumaier", "long_double", "pairwise")
LAYOUTS = ("interleaved", "grouped")
THREADS = (1, 2, 4, 8)
REPETITIONS = 20
WARMUPS = 2
N = 4_194_304
COMPILER_FLAGS = (
    "-O3", "-std=c11", "-Wall", "-Wextra", "-Werror", "-fopenmp",
    "-ffp-contract=off", "-fno-fast-math",
)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return None


def lscpu_fields() -> dict[str, str]:
    try:
        output = subprocess.check_output(["lscpu"], text=True, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        return {}
    wanted = {
        "CPU(s)", "On-line CPU(s) list", "Vendor ID", "Model name", "Thread(s) per core",
        "Core(s) per socket", "Socket(s)", "NUMA node(s)", "Hypervisor vendor", "Virtualization type",
    }
    fields: dict[str, str] = {}
    for line in output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key in wanted:
            fields[key] = value.strip()
    return fields


def cgroup_snapshot() -> dict[str, str | int | None]:
    cpu_max = read_text(Path("/sys/fs/cgroup/cpu.max"))
    memory_max = read_text(Path("/sys/fs/cgroup/memory.max"))
    cpuset = read_text(Path("/sys/fs/cgroup/cpuset.cpus.effective"))
    quota_equivalents: float | None = None
    if cpu_max and cpu_max != "max":
        parts = cpu_max.split()
        if len(parts) == 2 and parts[1].isdigit() and int(parts[1]) > 0:
            quota_equivalents = int(parts[0]) / int(parts[1])
    memory_limit: int | None = None
    if memory_max and memory_max != "max" and memory_max.isdigit():
        memory_limit = int(memory_max)
    return {
        "cpu_max": cpu_max,
        "cpu_quota_equivalents": quota_equivalents,
        "cpuset_cpus_effective": cpuset,
        "memory_max_bytes": memory_limit,
    }


def compiler_info(compiler: str) -> str:
    return subprocess.check_output([compiler, "--version"], text=True).splitlines()[0]


def configuration_order() -> list[tuple[str, str, int]]:
    configurations = [(layout, method, threads) for layout in LAYOUTS for method in METHODS for threads in THREADS]
    random.Random(20261129).shuffle(configurations)
    return configurations


def run_benchmark(compiler: str = "gcc") -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    source_sha = sha256_file(SOURCE)
    runner_sha = sha256_file(Path(__file__))
    with tempfile.TemporaryDirectory(prefix="noema005-run73-") as temp_dir:
        binary = Path(temp_dir) / "noema005_run73"
        command = [compiler, *COMPILER_FLAGS, str(SOURCE), "-lm", "-o", str(binary)]
        subprocess.run(command, check=True, capture_output=True, text=True)
        binary_sha = sha256_file(binary)

        configs = configuration_order()
        rows: list[dict[str, Any]] = []
        environment = os.environ.copy()
        environment["OMP_DYNAMIC"] = "FALSE"
        environment["OMP_PROC_BIND"] = "FALSE"
        for layout, method, threads in configs:
            completed = subprocess.run(
                [str(binary), method, layout, str(threads), str(N), str(REPETITIONS)],
                check=True,
                capture_output=True,
                text=True,
                env=environment,
            )
            row = json.loads(completed.stdout)
            if row["actual_threads"] != threads:
                raise RuntimeError(f"OpenMP created {row['actual_threads']} threads, requested {threads}")
            if len(row["samples_wall_ns"]) != REPETITIONS or len(row["sample_results"]) != REPETITIONS:
                raise RuntimeError("benchmark returned an unexpected sample count")
            if any(not isinstance(x, int) or x <= 0 for x in row["samples_wall_ns"]):
                raise RuntimeError("benchmark returned an invalid wall-time sample")
            if any(not math.isfinite(x) for x in row["sample_results"]):
                raise RuntimeError("benchmark returned a non-finite result")
            rows.append(row)

        raw = {
            "schema_version": 1,
            "research_id": "NOEMA-2026-033",
            "input_spec": {
                "n_binary64_values": N,
                "array_bytes": N * 8,
                "methods": list(METHODS),
                "layouts": list(LAYOUTS),
                "requested_openmp_threads": list(THREADS),
                "warmup_repetitions_per_configuration": WARMUPS,
                "measured_repetitions_per_configuration": REPETITIONS,
                "configuration_order_seed": 20261129,
                "interleaved_generator": "repeat [1e16, 1, -1e16, 1]",
                "grouped_generator": "[1e16]^(n/4) ++ [1]^(n/4) ++ [-1e16]^(n/4) ++ [1]^(n/4)",
                "analytic_exact_sum": N // 2,
                "pairwise_leaf_size": 256,
                "timed_region": "one complete OpenMP reduction call, including team creation/join; excludes allocation, input generation, compilation, process startup and output",
                "clock": "CLOCK_MONOTONIC_RAW",
            },
            "runs": rows,
        }
        raw_bytes = (json.dumps(raw, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
        compressed_raw = gzip.compress(raw_bytes, compresslevel=9, mtime=0)
        raw_sha = sha256_bytes(compressed_raw)
        raw_uncompressed_sha = sha256_bytes(raw_bytes)
        input_spec_sha = sha256_bytes((json.dumps(raw["input_spec"], sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))
        manifest = {
            "schema_version": 1,
            "research_id": "NOEMA-2026-033",
            "run_id": "run73-native-openmp-algorithms-2026-11-29",
            "created_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "source_path": "scripts/noema005_run73.c",
            "runner_path": "scripts/run_noema005_run73.py",
            "raw_path": "data/noema-005/raw/run73-native-openmp-algorithms-raw-2026-11-29.json.gz",
            "raw_sha256": raw_sha,
            "raw_uncompressed_sha256": raw_uncompressed_sha,
            "input_spec_sha256": input_spec_sha,
            "source_sha256": source_sha,
            "runner_sha256": runner_sha,
            "binary_sha256": binary_sha,
            "compiler": compiler_info(compiler),
            "compiler_flags": list(COMPILER_FLAGS),
            "openmp_macro": "201511 (OpenMP 4.5 macro level)",
            "platform": {
                "system": platform.system(),
                "release": platform.release(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python": platform.python_version(),
                "lscpu": lscpu_fields(),
                "visible_cpu_count": os.cpu_count(),
                "cgroup": cgroup_snapshot(),
            },
            "limitations": [
                "One managed KVM virtual machine; not bare-metal evidence or independent-host replication.",
                "The cgroup CPU quota is four CPU-equivalents while five logical CPUs are visible; eight OpenMP workers are oversubscribed relative to quota.",
                "Synthetic deterministic cancellation fixtures only; no production dataset or scientific workload.",
                "The exact reference is an analytic integer sum for the generated binary64 values, not a separately executed arbitrary-precision library calculation.",
                "Long double precision is ABI/platform dependent and is not a portable exact accumulator.",
                "Pairwise summation uses recursive bisection with sequential leaves of at most 256 values; it is not a binned or exact superaccumulator.",
                "The benchmark includes OpenMP team creation/join in each timed call; it does not isolate steady-state worker-pool compute time.",
                "No CPU pinning, frequency locking, NUMA variation, hardware DRAM counters or independent reproduction was available.",
            ],
        }
        derived = derive_results(raw, manifest)
        derived_bytes = (json.dumps(derived, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
        compressed_derived = gzip.compress(derived_bytes, compresslevel=9, mtime=0)
        manifest["derived_path"] = "data/noema-005/run73-native-openmp-algorithms-derived-2026-11-29.json.gz"
        manifest["derived_sha256"] = sha256_bytes(compressed_derived)
        manifest["derived_uncompressed_sha256"] = sha256_bytes(derived_bytes)
        return raw, manifest, derived


def derive_results(raw: dict[str, Any], manifest: dict[str, Any]) -> dict[str, Any]:
    runs = raw["runs"]
    summary: list[dict[str, Any]] = []
    by_key: dict[tuple[str, str, int], dict[str, Any]] = {}
    for row in runs:
        times = row["samples_wall_ns"]
        results = row["sample_results"]
        exact = row["exact_reference"]
        sorted_times = sorted(times)
        p95_index = max(0, math.ceil(0.95 * len(sorted_times)) - 1)
        item = {
            "layout": row["layout"],
            "method": row["method"],
            "requested_threads": row["requested_threads"],
            "actual_threads": row["actual_threads"],
            "median_wall_ns": statistics.median(times),
            "p95_wall_ns_nearest_rank": sorted_times[p95_index],
            "min_wall_ns": min(times),
            "max_wall_ns": max(times),
            "exact_result_repetitions": sum(1 for value in results if value == exact),
            "total_repetitions": len(results),
            "max_rss_kib": row["max_rss_kib"],
        }
        summary.append(item)
        by_key[(row["layout"], row["method"], row["requested_threads"])] = item

    for item in summary:
        baseline = by_key[(item["layout"], item["method"], 1)]["median_wall_ns"]
        item["speedup_vs_one_thread"] = round(baseline / item["median_wall_ns"], 6)

    scaling: list[dict[str, Any]] = []
    for layout in LAYOUTS:
        for method in METHODS:
            four = by_key[(layout, method, 4)]["median_wall_ns"]
            eight = by_key[(layout, method, 8)]["median_wall_ns"]
            scaling.append({
                "layout": layout,
                "method": method,
                "median_4_threads_ns": four,
                "median_8_threads_ns": eight,
                "ratio_8_over_4": round(eight / four, 6),
            })

    neumaier_rows = [item for item in summary if item["method"] == "neumaier"]
    all_neumaier_exact = all(item["exact_result_repetitions"] == item["total_repetitions"] for item in neumaier_rows)
    method_accuracy: dict[str, dict[str, int | float]] = {}
    for method in METHODS:
        selected = [item for item in summary if item["method"] == method]
        exact_count = sum(item["exact_result_repetitions"] for item in selected)
        total_count = sum(item["total_repetitions"] for item in selected)
        method_accuracy[method] = {
            "exact_result_repetitions": exact_count,
            "total_repetitions": total_count,
            "exact_rate_percent": round(100 * exact_count / total_count, 3),
        }
    return {
        "schema_version": 1,
        "research_id": "NOEMA-2026-033",
        "raw_sha256": manifest["raw_sha256"],
        "raw_uncompressed_sha256": manifest["raw_uncompressed_sha256"],
        "source_sha256": manifest["source_sha256"],
        "runner_sha256": manifest["runner_sha256"],
        "input_spec_sha256": manifest["input_spec_sha256"],
        "configuration_count": len(summary),
        "measured_call_count": sum(item["total_repetitions"] for item in summary),
        "summary": summary,
        "eight_vs_four_thread_scaling": scaling,
        "method_accuracy": method_accuracy,
        "findings": {
            "neumaier_exact_in_every_configuration": all_neumaier_exact,
            "neumaier_exact_configuration_count": sum(1 for item in neumaier_rows if item["exact_result_repetitions"] == item["total_repetitions"]),
            "neumaier_configuration_count": len(neumaier_rows),
            "naive_not_exact_in_all_configurations": any(item["exact_result_repetitions"] < item["total_repetitions"] for item in summary if item["method"] == "naive"),
            "kahan_not_exact_in_all_configurations": any(item["exact_result_repetitions"] < item["total_repetitions"] for item in summary if item["method"] == "kahan"),
            "long_double_not_exact_in_all_configurations": any(item["exact_result_repetitions"] < item["total_repetitions"] for item in summary if item["method"] == "long_double"),
            "pairwise_not_exact_in_all_configurations": any(item["exact_result_repetitions"] < item["total_repetitions"] for item in summary if item["method"] == "pairwise"),
            "interpretation": "For these two synthetic cancellation layouts on one four-CPU-quota KVM host, worker-local Neumaier sum+compensation merged with Neumaier remained exact in every measured configuration. Kahan, long double and recursive pairwise summation were not uniformly exact across both layouts and worker counts. This is a fixture-specific numerical result, not a universal ranking or production recommendation.",
        },
        "limitations": manifest["limitations"],
    }


def check_frozen() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    compressed_raw = RAW.read_bytes()
    if sha256_bytes(compressed_raw) != manifest["raw_sha256"]:
        raise SystemExit("compressed raw result SHA-256 differs from the frozen manifest")
    raw_bytes = gzip.decompress(compressed_raw)
    if sha256_bytes(raw_bytes) != manifest["raw_uncompressed_sha256"]:
        raise SystemExit("uncompressed raw result SHA-256 differs from the frozen manifest")
    raw = json.loads(raw_bytes.decode("utf-8"))
    compressed_derived = DERIVED.read_bytes()
    if sha256_bytes(compressed_derived) != manifest["derived_sha256"]:
        raise SystemExit("compressed derived result SHA-256 differs from the frozen manifest")
    derived_bytes = gzip.decompress(compressed_derived)
    if sha256_bytes(derived_bytes) != manifest["derived_uncompressed_sha256"]:
        raise SystemExit("uncompressed derived result SHA-256 differs from the frozen manifest")
    derived = json.loads(derived_bytes.decode("utf-8"))
    if sha256_file(SOURCE) != manifest["source_sha256"]:
        raise SystemExit("C source SHA-256 differs from the frozen manifest")
    if sha256_file(Path(__file__)) != manifest["runner_sha256"]:
        raise SystemExit("runner SHA-256 differs from the frozen manifest")
    canonical_raw = (json.dumps(raw, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    if sha256_bytes(canonical_raw) != manifest["raw_uncompressed_sha256"]:
        raise SystemExit("canonical uncompressed raw result SHA-256 differs from the frozen manifest")
    reproduced = derive_results(raw, manifest)
    if reproduced != derived:
        raise SystemExit("derived result differs from the frozen JSON")
    if len(raw["runs"]) != 40 or reproduced["measured_call_count"] != 800:
        raise SystemExit("unexpected frozen experiment dimensions")
    if not reproduced["findings"]["neumaier_exact_in_every_configuration"]:
        raise SystemExit("frozen Neumaier exactness condition no longer holds")
    print("NOEMA-005 Run 73 frozen result, source hashes and derived analysis verified")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run or verify NOEMA-005 native OpenMP algorithm comparison")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--run", action="store_true", help="compile and execute the benchmark on this host")
    group.add_argument("--check", action="store_true", help="verify frozen raw/manifest/derived artifacts without rerunning")
    parser.add_argument("--compiler", default="gcc")
    args = parser.parse_args()
    if args.check:
        check_frozen()
        return 0
    raw, manifest, derived = run_benchmark(args.compiler)
    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_bytes(gzip.compress((json.dumps(raw, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"), compresslevel=9, mtime=0))
    write_json(MANIFEST, manifest)
    derived_bytes = (json.dumps(derived, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    DERIVED.write_bytes(gzip.compress(derived_bytes, compresslevel=9, mtime=0))
    print(f"Wrote {len(raw['runs'])} configurations and {derived['measured_call_count']} measured reductions")
    print(f"Neumaier exact in every configuration: {derived['findings']['neumaier_exact_in_every_configuration']}")
    print(f"Raw SHA-256: {manifest['raw_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
