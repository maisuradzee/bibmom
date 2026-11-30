#!/usr/bin/env python3
"""Run paired OpenMP ACTIVE/PASSIVE wait-policy attribution probes."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import os
import platform
import shutil
import statistics
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/noema005_openmp_wait_policy_probe.c"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_probe(pairs: int = 10, serial_iterations: int = 50_000_000, parallel_iterations: int = 1_000_000) -> dict:
    if pairs < 2:
        raise ValueError("pairs must be >= 2")
    compiler_name = os.environ.get("CC", "gcc")
    compiler = shutil.which(compiler_name)
    if compiler is None:
        raise RuntimeError(f"compiler not found: {compiler_name}")
    version = subprocess.run([compiler, "--version"], check=True, capture_output=True, text=True).stdout.splitlines()[0]

    with tempfile.TemporaryDirectory(prefix="noema005-wait-policy-") as directory:
        binary = Path(directory) / "wait-policy-probe"
        compiled = subprocess.run(
            [compiler, "-O2", "-std=c11", "-fopenmp", "-Wall", "-Wextra", "-Werror", str(SOURCE), "-o", str(binary)],
            capture_output=True,
            text=True,
        )
        if compiled.returncode:
            raise RuntimeError(f"OpenMP probe compilation failed:\n{compiled.stderr}")
        samples = []
        for pair in range(1, pairs + 1):
            for policy in ("ACTIVE", "PASSIVE"):
                env = os.environ.copy()
                env["OMP_WAIT_POLICY"] = policy
                env["OMP_NUM_THREADS"] = "4"
                env["OMP_DYNAMIC"] = "FALSE"
                env["NOEMA_SERIAL_ITERATIONS"] = str(serial_iterations)
                env["NOEMA_PARALLEL_ITERATIONS"] = str(parallel_iterations)
                completed = subprocess.run([str(binary)], env=env, check=True, capture_output=True, text=True)
                sample = json.loads(completed.stdout)
                sample["pair"] = pair
                if sample["policy"] != policy:
                    raise ValueError("child process did not report the requested OMP_WAIT_POLICY")
                if sample["actual_team_size"] != 4:
                    raise ValueError("requested four OpenMP workers but the runtime did not create four")
                samples.append(sample)

    summary = {}
    for policy in ("ACTIVE", "PASSIVE"):
        selected = [item for item in samples if item["policy"] == policy]
        process_ratios = [item["process_wall_ratio"] for item in selected]
        thread_ratios = [item["main_thread_wall_ratio"] for item in selected]
        summary[policy] = {
            "n": len(selected),
            "actual_team_sizes": sorted({item["actual_team_size"] for item in selected}),
            "process_wall_ratio_median": statistics.median(process_ratios),
            "process_wall_ratio_min": min(process_ratios),
            "process_wall_ratio_max": max(process_ratios),
            "main_thread_wall_ratio_median": statistics.median(thread_ratios),
        }

    return {
        "schema_version": 1,
        "probe_id": "NOEMA-2026-005-OPENMP-WAIT-POLICY",
        "evidence_status": "REPRODUCED_RESULT",
        "observed_at": date.today().isoformat(),
        "environment": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "python": platform.python_version(),
            "compiler": version,
            "cpu_count": os.cpu_count(),
        },
        "source_sha256": sha256_file(SOURCE),
        "design": {
            "pairs": pairs,
            "order": ["ACTIVE", "PASSIVE"],
            "requested_team_size": 4,
            "parallel_iterations_per_thread": parallel_iterations,
            "serial_iterations": serial_iterations,
            "timing_order": ["wall_start", "process_cpu_start", "thread_cpu_start", "thread_cpu_end", "process_cpu_end", "wall_end"],
        },
        "summary": summary,
        "samples": samples,
        "limitations": [
            "OMP_WAIT_POLICY is a hint; implementation behavior is not guaranteed by the specification.",
            "This synthetic probe is diagnostic and is not a representative scientific workload.",
            "Process CPU time includes every process thread; the main-thread clock covers only the calling thread.",
            "A single runner does not establish cross-runtime or physical-host generality.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", type=int, default=10)
    parser.add_argument("--serial-iterations", type=int, default=50_000_000)
    parser.add_argument("--parallel-iterations", type=int, default=1_000_000)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = run_probe(args.pairs, args.serial_iterations, args.parallel_iterations)
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
