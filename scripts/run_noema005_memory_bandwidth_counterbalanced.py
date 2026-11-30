#!/usr/bin/env python3
"""Compile and run the versioned counterbalanced NOEMA-005 native smoke runner."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import platform
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from noema_core.linux_cpu_capacity import inspect_linux_cpu_capacity

from scripts.reproduce_noema005_measurement_order import (
    DATA as DEFAULT_PROTOCOL,
    SCHEMA as DEFAULT_SCHEMA,
    generate_schedule,
    reproduce as reproduce_schedule,
    schedule_sha256,
    validate_report_order,
)
from scripts.run_noema005_memory_bandwidth_benchmark import (
    CACHE_ROOT,
    discover_cache_hierarchy,
    optional_text,
    select_l3_cache,
)
from scripts.validate_noema005_memory_bandwidth_report import validate_report

SOURCE = ROOT / "scripts/noema005_memory_bandwidth_counterbalanced.c"
ALGORITHM_SOURCE = ROOT / "scripts/noema005_memory_bandwidth_benchmark.c"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def purpose_metadata(purpose: str) -> dict[str, str]:
    profiles = {
        "smoke": {
            "benchmark_purpose": "smoke",
            "benchmark_role": "correctness_and_order_smoke_test_only",
            "execution_mode": "hosted_smoke_test_only",
        },
        "working_set_sweep": {
            "benchmark_purpose": "working_set_sweep",
            "benchmark_role": "counterbalanced_working_set_measurement",
            "execution_mode": "hosted_single_runner_working_set_sweep",
        },
    }
    try:
        return profiles[purpose].copy()
    except KeyError as exc:
        raise ValueError("purpose must be smoke or working_set_sweep") from exc


def run(
    repeat_count: int,
    tested_head_sha: str,
    protocol_path: Path = DEFAULT_PROTOCOL,
    schema_path: Path = DEFAULT_SCHEMA,
    purpose: str = "smoke",
) -> dict:
    if isinstance(repeat_count, bool) or not isinstance(repeat_count, int) or repeat_count < 8 or repeat_count % 8:
        raise ValueError("repeat-count must be >=8 and divisible by 8")
    if not isinstance(tested_head_sha, str) or len(tested_head_sha) != 40 or any(ch not in "0123456789abcdef" for ch in tested_head_sha):
        raise ValueError("tested_head_sha must be the exact 40-character lowercase commit SHA")

    protocol_bytes = protocol_path.read_bytes()
    protocol = json.loads(protocol_bytes)
    # Revalidate the exact frozen protocol and its deterministic schedule before compiling.
    reproduce_schedule(protocol_path, schema_path)
    schedule = generate_schedule(protocol["seed"])
    digest = schedule_sha256(schedule)

    compiler_name = os.environ.get("CC", "gcc")
    compiler = shutil.which(compiler_name)
    if compiler is None:
        raise RuntimeError(f"compiler not found: {compiler_name}")
    version = subprocess.run([compiler, "--version"], check=True, capture_output=True, text=True).stdout.splitlines()[0]
    flags = ["-std=c11", "-O2", "-fopenmp", "-Wall", "-Wextra", "-Werror"]

    with tempfile.TemporaryDirectory(prefix="noema005-counterbalanced-build-") as directory:
        binary = Path(directory) / "noema005-counterbalanced"
        compile_result = subprocess.run(
            [compiler, *flags, str(SOURCE), "-lm", "-o", str(binary)],
            capture_output=True,
            text=True,
        )
        if compile_result.returncode:
            raise RuntimeError(
                f"compiler failed ({compile_result.returncode}):\n"
                f"{compile_result.stderr}\n{compile_result.stdout}"
            )
        completed = subprocess.run(
            [
                str(binary),
                str(repeat_count),
                "--base-order",
                ",".join(schedule["base_order"]),
                "--round-offsets",
                ",".join(str(value) for value in schedule["round_offsets"]),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

    report = json.loads(completed.stdout)
    report["measurement_order"]["schedule_sha256"] = digest

    cache_hierarchy = discover_cache_hierarchy()
    reported_l3 = select_l3_cache(cache_hierarchy)
    l3_size = reported_l3.get("size") if reported_l3["status"] == "single_instance" else None
    report["provenance"] = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_path": "scripts/noema005_memory_bandwidth_counterbalanced.c",
        "source_sha256": sha256_file(SOURCE),
        "algorithm_source_path": "scripts/noema005_memory_bandwidth_benchmark.c",
        "algorithm_source_sha256": sha256_file(ALGORITHM_SOURCE),
        "runner_path": "scripts/run_noema005_memory_bandwidth_counterbalanced.py",
        "runner_sha256": sha256_file(Path(__file__).resolve()),
        "order_protocol_path": str(protocol_path.relative_to(ROOT)) if protocol_path.is_relative_to(ROOT) else protocol_path.name,
        "order_protocol_sha256": hashlib.sha256(protocol_bytes).hexdigest(),
        "order_schedule_sha256": digest,
        **purpose_metadata(purpose),
        "compiler_path": compiler,
        "compiler_version": version,
        "compile_flags": flags,
        "compile_command": shlex.join([
            Path(compiler).name,
            *flags,
            "scripts/noema005_memory_bandwidth_counterbalanced.c",
            "-lm",
            "-o",
            "<temporary-binary>",
        ]),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "cpu_capacity": inspect_linux_cpu_capacity(),
        "l3_cache_size": l3_size,
        "cache_hierarchy": cache_hierarchy,
        "reported_l3_cache": reported_l3,
        "cache_topology_root": str(CACHE_ROOT / "cpu*/cache/index*"),
        "cgroup_cpu_max": optional_text("/sys/fs/cgroup/cpu.max"),
        "cgroup_cpuset_cpus": optional_text("/sys/fs/cgroup/cpuset.cpus.effective"),
        "github_run_id": os.environ.get("GITHUB_RUN_ID"),
        "github_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "github_sha": os.environ.get("GITHUB_SHA"),
        "tested_head_sha": tested_head_sha,
    }
    validate_report(report)
    validate_report_order(report, schedule, digest)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat-count", type=int, default=64)
    parser.add_argument("--order-protocol", type=Path, default=DEFAULT_PROTOCOL)
    parser.add_argument("--order-schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--tested-head-sha", default=os.environ.get("NOEMA_TESTED_HEAD_SHA") or os.environ.get("GITHUB_SHA"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--purpose", choices=("smoke", "working-set-sweep"), default="smoke")
    args = parser.parse_args()
    if not args.tested_head_sha:
        parser.error("provide --tested-head-sha or NOEMA_TESTED_HEAD_SHA")
    purpose = "working_set_sweep" if args.purpose == "working-set-sweep" else "smoke"
    report = run(args.repeat_count, args.tested_head_sha, args.order_protocol, args.order_schema, purpose=purpose)
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
