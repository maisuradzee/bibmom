from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts" / "noema005_run71_resident_array.c"
COMPILE_FLAGS = [
    "-O3", "-std=c11", "-fopenmp", "-ffp-contract=off",
    "-fno-fast-math", "-Wall", "-Wextra", "-Werror",
]
OPENMP_ENV = {
    "OMP_DYNAMIC": "FALSE",
    "OMP_PROC_BIND": "TRUE",
    "OMP_PLACES": "cores",
}


def _read_optional(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return None


def _environment() -> dict[str, Any]:
    cpuinfo = _read_optional("/proc/cpuinfo") or ""
    cpu_model = next(
        (line.split(":", 1)[1].strip() for line in cpuinfo.splitlines()
         if line.lower().startswith("model name")),
        None,
    )
    flags = next(
        (line.split(":", 1)[1].split() for line in cpuinfo.splitlines()
         if line.lower().startswith("flags")),
        [],
    )
    lscpu = subprocess.run(["lscpu"], capture_output=True, text=True, check=False)
    hypervisor = next(
        (line.split(":", 1)[1].strip() for line in lscpu.stdout.splitlines()
         if line.startswith("Hypervisor vendor:")),
        None,
    )
    if hypervisor is None and "hypervisor" in flags:
        hypervisor = "hypervisor flag present; vendor not reported"
    compiler = subprocess.run(
        ["gcc", "--version"], capture_output=True, text=True, check=True
    ).stdout.splitlines()[0]
    affinity = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None
    return {
        "kernel_release": platform.release(),
        "machine": platform.machine(),
        "cpu_model": cpu_model,
        "hypervisor": hypervisor,
        "visible_cpu_count": os.cpu_count(),
        "process_affinity_cpus": affinity,
        "cgroup_cpu_max": _read_optional("/sys/fs/cgroup/cpu.max"),
        "cgroup_cpuset_cpus_effective": _read_optional("/sys/fs/cgroup/cpuset.cpus.effective"),
        "compiler": compiler,
        "openmp_version": 201511,
    }


def run(output: Path) -> dict[str, Any]:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite existing output: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="noema005-run71-") as temporary:
        binary = Path(temporary) / "noema005-run71"
        subprocess.run(
            ["gcc", *COMPILE_FLAGS, str(SOURCE), "-lm", "-o", str(binary)],
            check=True, capture_output=True, text=True, timeout=60,
        )
        env = os.environ.copy()
        env.update(OPENMP_ENV)
        completed = subprocess.run(
            [str(binary)], check=True, capture_output=True, text=True,
            env=env, timeout=300,
        )
    document = json.loads(completed.stdout)
    spec = {
        "array_bytes": document["array_bytes"],
        "array_elements": document["array_elements"],
        "pattern_0": ["1e16", "1", "-1e16", "1"],
        "pattern_1": ["1e16", "1", "1", "-1e16"],
        "exact_sum_formula": "2 * (array_elements / 4)",
        "warmups": document["warmups"],
        "measured_repetitions": document["measured_repetitions"],
        "requested_workers": [1, 2, 4, 8],
        "methods": document["methods"],
        "compile_flags": COMPILE_FLAGS,
        "openmp_environment": OPENMP_ENV,
    }
    spec_bytes = json.dumps(spec, sort_keys=True, separators=(",", ":")).encode("utf-8")
    document["environment"] = _environment()
    document["input_spec"] = spec
    document["input_spec_sha256"] = hashlib.sha256(spec_bytes).hexdigest()
    document["source_sha256"] = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    encoded = (json.dumps(document, sort_keys=True, indent=2) + "\n").encode("utf-8")
    with output.open("xb") as stream:
        stream.write(encoded)
    return {
        "output": str(output),
        "byte_length": len(encoded),
        "sha256": hashlib.sha256(encoded).hexdigest(),
        "run_count": len(document["runs"]),
        "input_spec_sha256": document["input_spec_sha256"],
        "source_sha256": document["source_sha256"],
        "environment": document["environment"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the NOEMA-005 Run 71 resident-array benchmark")
    parser.add_argument("--output", required=True, type=Path, help="new output path; existing files are never overwritten")
    args = parser.parse_args()
    print(json.dumps(run(args.output), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
