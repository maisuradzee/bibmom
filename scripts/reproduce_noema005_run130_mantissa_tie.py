#!/usr/bin/env python3
"""Reproduce the NOEMA-2026-092 frozen protocol/result and rerun its native corpus."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-result-run130-2026-11-30.json"
SCHEMA = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-result-run130-2026-11-30.schema.json"
PROTOCOL = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-protocol-run130-2026-11-30.json"

def git_blob_sha(path: Path) -> str:
    content = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(content)).encode("ascii") + b"\0" + content).hexdigest()

def reproduce(run_native: bool = False):
    record = json.loads(DATA.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(record))
    if errors:
        raise ValueError("; ".join(error.message for error in errors))
    if record["protocol_id"] != protocol["protocol_id"]:
        raise ValueError("protocol identifier mismatch")
    if record["base_main_sha"] != protocol["base_main_sha"]:
        raise ValueError("protocol base Main SHA mismatch")
    for item in record["source_files"]:
        path = ROOT / item["path"]
        if not path.is_file() or git_blob_sha(path) != item["git_blob_sha"]:
            raise ValueError(f"source Git blob mismatch: {item['path']}")
    sys.path.insert(0, str(ROOT / "tests"))
    from test_noema005_mantissa_tie_adversarial import Noema005MantissaTieAdversarialTests
    cases = Noema005MantissaTieAdversarialTests.cases()
    if len(cases) != record["corpus"]["total_arrays"]:
        raise ValueError("corpus array count mismatch")
    if sum(len(group) for group in cases[:32]) != record["corpus"]["stratified_values"]:
        raise ValueError("stratified value count mismatch")
    if [len(group) for group in cases[:32]] != record["corpus"]["stratified_group_sizes"]:
        raise ValueError("stratified group-size mismatch")
    if len(cases[32:]) != record["corpus"]["rounding_boundary_arrays"]:
        raise ValueError("rounding-boundary case count mismatch")
    if len(cases) * len(record["corpus"]["requested_workers"]) * len(record["corpus"]["schedules"]) != record["corpus"]["partition_executions_per_architecture"]:
        raise ValueError("partition execution arithmetic mismatch")
    if record["result"]["exact_accumulator_state_mismatches"] != 0 or record["result"]["final_binary64_bit_mismatches"] != 0:
        raise ValueError("frozen result does not record zero mismatches")
    if run_native:
        subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests",
             "-p", "test_noema005_mantissa_tie_adversarial.py", "-v"],
            cwd=ROOT, check=True, timeout=180,
        )
    return {
        "study_id": record["study_id"],
        "tested_head_sha": record["tested_head_sha"],
        "merge_commit_sha": record["merge_commit_sha"],
        "arrays": len(cases),
        "partition_executions_per_architecture": record["corpus"]["partition_executions_per_architecture"],
        "quality_ci_run_id": record["execution"]["quality_ci"]["run_id"],
        "native_replication_run_id": record["execution"]["native_replication"]["run_id"],
        "x86_64": record["result"]["x86_64"],
        "arm64": record["result"]["arm64"],
        "source_blob_checks": len(record["source_files"]),
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--run-native", action="store_true")
    args = parser.parse_args()
    result = reproduce(run_native=args.run_native)
    print("NOEMA-2026-092 frozen result reproduction OK" if args.check else json.dumps(result, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
