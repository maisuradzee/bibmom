#!/usr/bin/env python3
"""Validate the frozen Run131 INFRA-001 governance read-back; no network calls are made."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data/infra001/run131-main-governance-readback-2026-11-30.json"
DEFAULT_SCHEMA = ROOT / "data/infra001/run131-main-governance-readback-2026-11-30.schema.json"


def validate_snapshot(snapshot: dict[str, Any]) -> None:
    schema = json.loads(DEFAULT_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(snapshot),
        key=lambda error: (tuple(str(part) for part in error.absolute_path), error.message),
    )
    if errors:
        detail = "; ".join(
            f"{'/'.join(str(part) for part in error.absolute_path) or '$'}: {error.message}"
            for error in errors
        )
        raise ValueError("INFRA-001 Run131 schema validation failed: " + detail)

    if snapshot["main_branch"]["protected"] is not False:
        raise ValueError("Main protection state changed from the frozen read-back")
    if snapshot["repository_rulesets"]["ids"] or snapshot["repository_rulesets"]["count"] != 0:
        raise ValueError("Unexpected repository ruleset in frozen read-back")
    if snapshot["classic_branch_protection_endpoint"]["http_status"] != 403:
        raise ValueError("Classic protection endpoint response differs from frozen read-back")
    if "not evidence" not in snapshot["classic_branch_protection_endpoint"]["interpretation"].lower():
        raise ValueError("HTTP 403 must not be interpreted as proof of protection")
    if snapshot["decision"] != "hold_all":
        raise ValueError("All three divergent PRs must remain held in this snapshot")
    for pr in snapshot["pull_requests"]:
        if pr["compare"]["status"] != "diverged":
            raise ValueError(f"PR #{pr['number']} is no longer recorded as diverged")
        if pr["mergeability"]["mergeable"] is not None or pr["mergeability"]["state"] != "unknown":
            raise ValueError(f"PR #{pr['number']} mergeability was not null/unknown in this read-back")
        if pr["reviews"]["approval_count"] != 0:
            raise ValueError(f"PR #{pr['number']} has an approval not present in this read-back")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--check", action="store_true", help="validate the frozen snapshot without rewriting it")
    args = parser.parse_args()
    snapshot = json.loads(args.input.read_text(encoding="utf-8"))
    validate_snapshot(snapshot)
    if args.check:
        print("INFRA-001 Run131 exact-Main governance snapshot and hold decision match the frozen schema")
    else:
        print(json.dumps(snapshot, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
