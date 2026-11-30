#!/usr/bin/env python3
"""Reproduce the frozen NOEMA-005 Run129 differential-coverage metadata."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/c-python-all-exponent-differential-run129-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/c-python-all-exponent-differential-run129-2026-11-30.schema.json"


def reproduce() -> dict:
    record = json.loads(DATA.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(record))
    if errors:
        raise ValueError("; ".join(error.message for error in errors))

    for source in record["source_files"]:
        path = ROOT / source["path"]
        actual = subprocess.run(
            ["git", "hash-object", str(path)],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if actual != source["git_blob_sha"]:
            raise ValueError(f"Git blob SHA mismatch for {source['path']}: {actual}")

    corpus = record["corpus"]
    if sum(corpus["stratified_group_sizes"]) != corpus["finite_exponent_field_count"]:
        raise ValueError("stratified groups do not cover every finite exponent field")
    if len(corpus["stratified_group_sizes"]) != 8:
        raise ValueError("expected eight C-harness input groups")
    if corpus["edge_fixture_count"] + len(corpus["stratified_group_sizes"]) + corpus["mixed_exponent_array_count"] != corpus["total_input_arrays"]:
        raise ValueError("input-array total does not reconcile")
    expected_runs = corpus["total_input_arrays"] * len(corpus["requested_workers"]) * len(corpus["schedules"])
    if expected_runs != corpus["partition_executions_per_architecture"]:
        raise ValueError("partition execution count does not reconcile")

    return {
        "study_id": record["study_id"],
        "tested_head_sha": record["tested_head_sha"],
        "input_arrays": corpus["total_input_arrays"],
        "finite_exponent_fields": corpus["finite_exponent_field_count"],
        "partition_executions_per_architecture": expected_runs,
        "x86_64": record["execution"]["native_replication"]["platforms"][0]["conclusion"],
        "arm64": record["execution"]["native_replication"]["platforms"][1]["conclusion"],
        "exact_state_mismatches": record["result"]["exact_accumulator_state_mismatches"],
        "binary64_bit_mismatches": record["result"]["final_binary64_bit_mismatches"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate frozen metadata and source blob SHAs")
    args = parser.parse_args()
    result = reproduce()
    if args.check:
        print("NOEMA-005 Run129 differential coverage reproduction OK")
    else:
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
