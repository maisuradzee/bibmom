#!/usr/bin/env python3
"""Verify and reproduce summary statistics from the frozen Run128 artifact."""
from __future__ import annotations
import base64, gzip, hashlib, json, math, statistics
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005"
B64_PARTS = [DATA / f"instrumentation-calibration-run128-2026-11-30.part-{i}.b64" for i in (1, 2, 3)]
MANIFEST = DATA / "instrumentation-calibration-run128-2026-11-30.manifest.json"
SCHEMA = DATA / "instrumentation-calibration-run128-2026-11-30.schema.json"
SOURCE = ROOT / "data/noema-005/frozen-sources/run128/noema005_instrumentation_calibration.c"
RUNNER = ROOT / "data/noema-005/frozen-sources/run128/run_noema005_instrumentation_calibration.py"

def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()

def load_report() -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    encoded = "".join(part.read_text(encoding="ascii").strip() for part in B64_PARTS)
    compressed = base64.b64decode(encoded, validate=True)
    if sha256(compressed) != manifest["gzip_sha256"]:
        raise ValueError("compressed artifact SHA-256 mismatch")
    raw = gzip.decompress(compressed)
    if sha256(raw) != manifest["raw_report_sha256"]:
        raise ValueError("raw report SHA-256 mismatch")
    if sha256(SOURCE.read_bytes()) != manifest["source_sha256"]:
        raise ValueError("C source SHA-256 mismatch")
    if sha256(RUNNER.read_bytes()) != manifest["public_runner_sha256"]:
        raise ValueError("public redacted runner SHA-256 mismatch")
    report = json.loads(raw)
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(report)
    return report

def reproduce_summary(report: dict) -> list[dict]:
    reproduced = []
    for policy in ("ACTIVE", "PASSIVE"):
        for threads in (2, 4):
            group = [r for r in report["raw_pairs"] if r["policy_requested"] == policy and r["threads_requested"] == threads]
            if len(group) != 12:
                raise ValueError(f"expected 12 pairs for {policy}/{threads}, got {len(group)}")
            wall = [r["instrumented"]["wall_ns"] / r["unmodified"]["wall_ns"] for r in group]
            cpu = [r["instrumented"]["process_cpu_ns"] / r["unmodified"]["process_cpu_ns"] for r in group]
            reproduced.append({
                "policy_requested": policy, "threads": threads, "pairs": len(group),
                "wall_ratio_median": statistics.median(wall), "wall_ratio_min": min(wall), "wall_ratio_max": max(wall),
                "process_cpu_ratio_median": statistics.median(cpu), "process_cpu_ratio_min": min(cpu), "process_cpu_ratio_max": max(cpu),
                "all_correct": all(r["instrumented"]["correct"] and r["unmodified"]["correct"] for r in group),
            })
    return reproduced

def verify() -> dict:
    report = load_report()
    actual = reproduce_summary(report)
    for expected, got in zip(report["summary"], actual, strict=True):
        for key, value in got.items():
            if isinstance(value, float):
                if not math.isclose(expected[key], value, rel_tol=1e-12, abs_tol=1e-12):
                    raise ValueError(f"summary mismatch for {key}: {expected[key]} != {value}")
            elif expected[key] != value:
                raise ValueError(f"summary mismatch for {key}: {expected[key]} != {value}")
    return {"experiment_id": report["experiment_id"], "raw_pairs": len(report["raw_pairs"]), "summary": actual, "status": "reproduced"}

if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
