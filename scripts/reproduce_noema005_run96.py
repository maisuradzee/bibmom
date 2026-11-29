#!/usr/bin/env python3
from __future__ import annotations
import argparse, gzip, hashlib, json, math, statistics
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-005"
RUN_ID = "run96-local-openmp-x86_64-2026-11-29"
RESEARCH_ID = "NOEMA-2026-062"
METHODS = ("naive", "kahan", "neumaier", "long_double", "pairwise")
LAYOUTS = ("interleaved", "grouped")
THREADS = (1, 2, 4)

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def exact_reference(n: int) -> int:
    one = Fraction.from_float(1e16) + Fraction.from_float(1.0) + Fraction.from_float(-1e16) + Fraction.from_float(1.0)
    total = one * (n // 4)
    if total.denominator != 1:
        raise ValueError("fixture exact sum is not an integer")
    return int(total)

def median(values: list[int]) -> int:
    return int(statistics.median(values))

def summarize(raw: dict[str, Any]) -> dict[str, Any]:
    ref = exact_reference(raw["n"])
    rows = []
    for layout in raw["layouts"]:
        if int(layout["exact_reference"]) != ref:
            raise ValueError("C exact reference does not match Python Fraction oracle")
        for case in layout["cases"]:
            if case["method"] not in METHODS or case["requested_threads"] not in THREADS:
                raise ValueError("unknown method or thread count")
            repetitions = raw["repetitions"]
            if case["actual_threads"] != case["requested_threads"]:
                raise ValueError("actual OpenMP team size differs from request")
            if any(len(case[key]) != repetitions for key in ("wall_ns", "process_cpu_ns", "results")):
                raise ValueError("raw sample count mismatch")
            if any(not isinstance(x, int) or x <= 0 for x in case["wall_ns"] + case["process_cpu_ns"]):
                raise ValueError("invalid timing sample")
            if any(not math.isfinite(x) for x in case["results"]):
                raise ValueError("non-finite numerical result")
            correct = sum(float(x) == float(ref) for x in case["results"])
            wall = median(case["wall_ns"])
            rows.append({
                "layout": layout["name"], "method": case["method"], "threads": case["requested_threads"],
                "correct": correct, "total": repetitions,
                "median_wall_ns": wall,
                "median_process_cpu_ns": median(case["process_cpu_ns"]),
                "median_cpu_wall_ratio": round(statistics.median([c / w for c, w in zip(case["process_cpu_ns"], case["wall_ns"])]), 4),
                "effective_input_gib_s": round(raw["array_bytes"] / wall * 1e9 / (1024 ** 3), 4),
            })
    if len(rows) != 30:
        raise ValueError("expected 30 unique layout/method/thread configurations")
    keys = [(x["layout"], x["method"], x["threads"]) for x in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate configuration")
    by = {}
    for layout in LAYOUTS:
        for method in METHODS:
            one = next(x for x in rows if x["layout"] == layout and x["method"] == method and x["threads"] == 1)
            four = next(x for x in rows if x["layout"] == layout and x["method"] == method and x["threads"] == 4)
            selected = [x for x in rows if x["layout"] == layout and x["method"] == method]
            by[f"{layout}:{method}"] = {
                "exact_runs": sum(x["correct"] for x in selected),
                "total_runs": sum(x["total"] for x in selected),
                "four_thread_speedup_vs_one_thread": round(one["median_wall_ns"] / four["median_wall_ns"], 4),
            }
    return {
        "schema_version": 1, "research_id": RESEARCH_ID, "run_id": RUN_ID,
        "source_commit": raw["source_commit"], "total_configurations": len(rows),
        "total_measurements": sum(x["total"] for x in rows), "exact_reference": ref,
        "by_layout_method": by, "configuration_summaries": rows,
        "limitations": [
            "Single managed Linux container; not bare-metal or independent physical-host replication.",
            "CPU quota is four CPU-equivalents; timings include OpenMP team creation and join.",
            "Synthetic cancellation patterns only; no representative production workload.",
            "Effective input throughput is not hardware DRAM bandwidth; no hardware performance counters were available.",
            "The analytic exact reference is independently checked with Python Fraction, but no MPFR run was available.",
            "Long double precision is ABI-dependent; results are not portable exactness guarantees.",
        ],
    }

def reproduce(root: Path = ROOT) -> dict[str, Any]:
    data = root / "data" / "noema-005"
    manifest = json.loads((data / "run96-openmp-manifest-2026-11-29.json").read_text(encoding="utf-8"))
    raw_path = data / "run96-openmp-raw-2026-11-29.json.gz"
    raw_gz = raw_path.read_bytes()
    if sha(raw_gz) != manifest["raw_sha256"]:
        raise ValueError("raw gzip SHA-256 mismatch")
    raw_bytes = gzip.decompress(raw_gz)
    if sha(raw_bytes) != manifest["raw_uncompressed_sha256"]:
        raise ValueError("raw uncompressed SHA-256 mismatch")
    raw = json.loads(raw_bytes)
    if raw["run_id"] != RUN_ID or raw["research_id"] != RESEARCH_ID:
        raise ValueError("unexpected run or research ID")
    source = root / "scripts" / "noema005_run96_openmp.c"
    runner = root / "scripts" / "run_noema005_run96.py"
    if sha(source.read_bytes()) != manifest["source_sha256"]:
        raise ValueError("source SHA-256 mismatch")
    if sha(runner.read_bytes()) != manifest["runner_sha256"]:
        raise ValueError("runner SHA-256 mismatch")
    summary_bytes = (data / "run96-openmp-summary-2026-11-29.json").read_bytes()
    if sha(summary_bytes) != manifest["summary_sha256"]:
        raise ValueError("summary SHA-256 mismatch")
    expected = summarize(raw)
    stored = json.loads(summary_bytes)
    if expected != stored:
        raise ValueError("frozen summary does not reproduce from raw samples")
    return stored

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    args = ap.parse_args()
    summary = reproduce(args.root)
    print(json.dumps({"status": "PASS", "configurations": summary["total_configurations"],
                      "measurements": summary["total_measurements"], "exact_reference": summary["exact_reference"]}, indent=2))

if __name__ == "__main__":
    main()
