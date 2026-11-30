#!/usr/bin/env python3
"""Reproduce the frozen INFRA-001 Run122 post-merge governance read-back."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/infra001/run122-post-merge-governance-readback-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/run122-post-merge-governance-readback-2026-11-30.schema.json"


def validate_record(record: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
    if record["main"]["sha"] != record["main"]["comparison_base_sha"]:
        raise ValueError("PR comparisons must be pinned to the frozen Main SHA")
    if record["protection_readback"]["state"] != "unknown":
        raise ValueError("unavailable protection data must remain unknown")
    by_number = {item["number"]: item for item in record["pull_requests"]}
    pr429, pr358 = by_number[429], by_number[358]
    if (pr429["ahead_by"], pr429["behind_by"], pr429["mergeable"], pr429["submitted_reviews"]) != (14, 1258, False, 0):
        raise ValueError("PR #429 live comparison or review count changed")
    if (pr358["ahead_by"], pr358["behind_by"], pr358["mergeable"], pr358["submitted_reviews"], pr358["draft"]) != (6, 1479, True, 0, True):
        raise ValueError("PR #358 live comparison or review count changed")
    if pr358["mergeable"] is True and pr358["merge_decision"] != "keep_draft_open_unmerged_no_auto_rebase":
        raise ValueError("mergeable=true must not authorize merging a stale draft")
    return {
        "snapshot_id": record["snapshot_id"],
        "main_sha": record["main"]["sha"],
        "protection_state": record["protection_readback"]["state"],
        "pr429": {"ahead": pr429["ahead_by"], "behind": pr429["behind_by"], "mergeable": pr429["mergeable"]},
        "pr358": {"ahead": pr358["ahead_by"], "behind": pr358["behind_by"], "mergeable": pr358["mergeable"], "draft": pr358["draft"]},
        "decision": "keep_both_restore_prs_open_unmerged"
    }


def reproduce(data_path: Path = DATA, schema_path: Path = SCHEMA) -> dict[str, Any]:
    record = json.loads(data_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return validate_record(record, schema)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--schema", type=Path, default=SCHEMA)
    args = parser.parse_args()
    result = reproduce(args.data, args.schema)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    print("PASS: INFRA-001 Run122 post-merge governance read-back reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
