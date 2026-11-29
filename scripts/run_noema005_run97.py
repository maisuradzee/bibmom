from __future__ import annotations
import argparse, gzip, hashlib, json, math, os, platform, statistics, subprocess
from fractions import Fraction
from pathlib import Path

METHODS = ("naive", "kahan_partial", "kahan_state", "kahan_state_neumaier_merge", "neumaier_state", "long_double", "pairwise")
LAYOUTS = ("interleaved", "grouped")
THREADS = (1, 2, 4)
RUN_ID = "run97-kahan-state-merge-local-openmp-x86_64-2026-11-29"
RESEARCH_ID = "NOEMA-2026-064"
FLAGS = ["-O3", "-std=c11", "-Wall", "-Wextra", "-Werror", "-fopenmp", "-ffp-contract=off", "-fno-fast-math"]

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def exact_reference(n: int) -> Fraction:
    if n % 4:
        raise ValueError("n must be divisible by four")
    one = (Fraction.from_float(1e16) + Fraction.from_float(1.0)
           + Fraction.from_float(-1e16) + Fraction.from_float(1.0))
    return one * (n // 4)

def median(values: list[int]) -> int:
    return int(statistics.median(values))

def summarize(raw: dict) -> dict:
    ref = exact_reference(raw["n"])
    if ref.denominator != 1:
        raise ValueError("reference is not integral")
    ref_float = float(ref)
    rows = []
    for layout in raw["layouts"]:
        if Fraction.from_float(float(layout["exact_reference"])) != ref:
            raise ValueError("C fixture reference differs from exact binary64 Fraction oracle")
        if len(layout["cases"]) != len(METHODS) * len(THREADS):
            raise ValueError("case count mismatch")
        for case in layout["cases"]:
            if case["method"] not in METHODS or case["requested_threads"] not in THREADS:
                raise ValueError("unknown method or thread count")
            reps = raw["repetitions"]
            if case["actual_threads"] != case["requested_threads"]:
                raise ValueError("actual OpenMP team size differs from requested size")
            for field in ("wall_ns", "process_cpu_ns", "results"):
                if len(case[field]) != reps:
                    raise ValueError("raw sample count mismatch")
            if any(not isinstance(x, int) or x <= 0 for x in case["wall_ns"] + case["process_cpu_ns"]):
                raise ValueError("invalid timing sample")
            if any(not math.isfinite(x) for x in case["results"]):
                raise ValueError("non-finite result")
            correct = sum(x == ref_float for x in case["results"])
            wall = median(case["wall_ns"])
            rows.append({
                "layout": layout["name"], "method": case["method"], "threads": case["requested_threads"],
                "correct": correct, "total": reps,
                "median_wall_ns": wall,
                "median_process_cpu_ns": median(case["process_cpu_ns"]),
                "median_cpu_wall_ratio": round(statistics.median([c / w for c, w in zip(case["process_cpu_ns"], case["wall_ns"])]), 4),
                "effective_input_gib_s": round(raw["array_bytes"] / wall * 1e9 / (1024 ** 3), 4),
            })
    if len(rows) != 42:
        raise ValueError("expected 42 layout/method/thread configurations")
    keys = [(x["layout"], x["method"], x["threads"]) for x in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate configuration")
    by = {}
    for layout in LAYOUTS:
        for method in METHODS:
            selected = [x for x in rows if x["layout"] == layout and x["method"] == method]
            one = next(x for x in selected if x["threads"] == 1)
            four = next(x for x in selected if x["threads"] == 4)
            by[f"{layout}:{method}"] = {
                "exact_runs": sum(x["correct"] for x in selected),
                "total_runs": sum(x["total"] for x in selected),
                "four_thread_speedup_vs_one_thread": round(one["median_wall_ns"] / four["median_wall_ns"], 4),
            }
    return {
        "schema_version": 1, "research_id": RESEARCH_ID, "run_id": RUN_ID,
        "source_commit": raw["source_commit"], "total_configurations": len(rows),
        "total_measurements": sum(x["total"] for x in rows),
        "exact_reference": int(ref), "exact_reference_fraction": f"{ref.numerator}/{ref.denominator}",
        "by_layout_method": by, "configuration_summaries": rows,
        "limitations": [
            "One managed Linux x86-64 container; not bare-metal or independent physical-host replication.",
            "Synthetic cancellation patterns only; no representative production workload.",
            "The Kahan correction state is not a general exact expansion; merging sum and -correction did not recover all interleaved cases.",
            "Timings include OpenMP team creation/join and are affected by VM scheduling and a four-CPU-equivalent quota.",
            "No CPU affinity, frequency locking, NUMA controls, hardware counters or DRAM bandwidth measurement.",
            "Effective input throughput is not hardware DRAM bandwidth; long double is ABI-dependent.",
            "Exact reference uses Python Fraction over the exact binary64 fixture values; MPFR was not available.",
        ],
    }

def run(root: Path, source_commit: str) -> dict:
    src = root / "noema005_kahan_state_run97.c"
    binary = root / "noema005_kahan_state_run97"
    raw_path = root / "run97-kahan-state-raw-2026-11-29.json.gz"
    summary_path = root / "run97-kahan-state-summary-2026-11-29.json.gz"
    manifest_path = root / "run97-kahan-state-manifest-2026-11-29.json"
    compile_cmd = ["gcc", *FLAGS, str(src), "-lm", "-o", str(binary)]
    subprocess.run(compile_cmd, check=True, capture_output=True, text=True)
    output = subprocess.run([str(binary)], check=True, capture_output=True, text=True).stdout
    raw = json.loads(output)
    raw.update({"research_id": RESEARCH_ID, "run_id": RUN_ID, "source_commit": source_commit,
                "compiler": subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0],
                "compiler_flags": FLAGS,
                "environment": {"system": platform.system(), "release": platform.release(), "machine": platform.machine(),
                                "processor": platform.processor(), "visible_cpu_count": os.cpu_count(),
                                "python": platform.python_version(), "host_identifier_persisted": False,
                                "bare_metal_verified": False,
                                "cpu_max": Path("/sys/fs/cgroup/cpu.max").read_text().strip() if Path("/sys/fs/cgroup/cpu.max").exists() else None,
                                "memory_max": Path("/sys/fs/cgroup/memory.max").read_text().strip() if Path("/sys/fs/cgroup/memory.max").exists() else None}})
    raw_bytes = (json.dumps(raw, sort_keys=True, separators=(",", ":")) + "\n").encode()
    raw_gz = gzip.compress(raw_bytes, mtime=0)
    raw_path.write_bytes(raw_gz)
    summary = summarize(raw)
    summary_bytes = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
    summary_gz = gzip.compress(summary_bytes, mtime=0)
    summary_path.write_bytes(summary_gz)
    manifest = {
        "schema_version": 1, "research_id": RESEARCH_ID, "run_id": RUN_ID,
        "source_commit": source_commit, "source_path": src.name,
        "source_sha256": sha(src.read_bytes()), "runner_path": Path(__file__).name,
        "runner_sha256": sha(Path(__file__).read_bytes()), "binary_sha256": sha(binary.read_bytes()),
        "raw_path": raw_path.name, "raw_sha256": sha(raw_gz), "raw_uncompressed_sha256": sha(raw_bytes),
        "summary_path": summary_path.name, "summary_sha256": sha(summary_gz), "summary_uncompressed_sha256": sha(summary_bytes),
        "exact_reference_fraction": summary["exact_reference_fraction"],
        "exact_reference_method": "Python fractions.Fraction over exact binary64 fixture values",
        "created_at_utc": subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True).stdout.strip(),
        "configuration_count": summary["total_configurations"], "measured_reductions": summary["total_measurements"],
        "compiler": raw["compiler"], "compiler_flags": FLAGS,
        "environment": raw["environment"],
        "limitations": summary["limitations"],
    }
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return {"raw": raw, "summary": summary, "manifest": manifest}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--source-commit", required=True)
    args = ap.parse_args()
    result = run(args.root, args.source_commit)
    print(json.dumps({"status": "PASS", "configurations": result["summary"]["total_configurations"],
                      "measurements": result["summary"]["total_measurements"],
                      "by_layout_method": result["summary"]["by_layout_method"]}, indent=2))
