#!/usr/bin/env python3
"""Reproduce the frozen local OpenMP wait-policy probe summary."""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/openmp-wait-policy-probe-local-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/openmp-wait-policy-probe-local-2026-11-30.schema.json"
SOURCE = ROOT / "scripts/noema005_openmp_wait_policy_probe.c"


def reproduce() -> dict:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != data["source_sha256"]:
        raise ValueError("probe source SHA-256 differs from the frozen result")
    if len(data["samples"]) != 20:
        raise ValueError("expected 20 paired samples")
    summaries = {}
    for policy in ("ACTIVE", "PASSIVE"):
        selected = [item for item in data["samples"] if item["policy"] == policy]
        if len(selected) != 10 or {item["pair"] for item in selected} != set(range(1, 11)):
            raise ValueError(f"{policy} sample pairs are incomplete")
        ratios = [item["process_wall_ratio"] for item in selected]
        main_ratios = [item["main_thread_wall_ratio"] for item in selected]
        summaries[policy] = {
            "n": len(selected),
            "median_process_wall_ratio": statistics.median(ratios),
            "min_process_wall_ratio": min(ratios),
            "max_process_wall_ratio": max(ratios),
            "median_main_thread_wall_ratio": statistics.median(main_ratios),
        }
    if summaries["ACTIVE"]["median_process_wall_ratio"] < 3.0:
        raise ValueError("frozen ACTIVE result no longer matches the recorded probe")
    if not 0.98 <= summaries["PASSIVE"]["median_process_wall_ratio"] <= 1.02:
        raise ValueError("frozen PASSIVE result is outside the recorded near-1.0 range")
    if any(item["actual_team_size"] != 4 for item in data["samples"]):
        raise ValueError("a probe did not create the requested four-thread team")
    if len({item["checksum"] for item in data["samples"]}) != 1:
        raise ValueError("probe checksums differ")
    return summaries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    summary = reproduce()
    if args.check:
        print("PASS: frozen ACTIVE/PASSIVE OpenMP wait-policy probe reproduced")
    else:
        print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
