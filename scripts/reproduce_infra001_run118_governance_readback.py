#!/usr/bin/env python3
"""Reproduce the frozen INFRA-001 Run118 governance read-back."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/infra001/run118-governance-readback-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/run118-governance-readback-2026-11-30.schema.json"


def validate_record(record: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
    main = record["main"]
    if main["branch_metadata_protected"] is not False or main["repository_rulesets_count"] != 0:
        raise ValueError("Main protection metadata differs from the frozen read-back")
    endpoint = main["classic_branch_protection_endpoint"]
    if endpoint["http_status"] == 403 and endpoint["does_not_prove"] != "the detailed classic branch-protection configuration":
        raise ValueError("HTTP 403 must remain an access limitation, not a configuration finding")
    by_number = {item["number"]: item for item in record["pull_requests"]}
    pr429, pr358 = by_number[429], by_number[358]
    if (pr429["ahead_by"], pr429["behind_by"], pr429["mergeable"], pr429["submitted_reviews"]) != (14, 1091, False, 0):
        raise ValueError("PR #429 live comparison or review count changed")
    if (pr358["ahead_by"], pr358["behind_by"], pr358["mergeable"], pr358["submitted_reviews"], pr358["draft"]) != (6, 1312, True, 0, True):
        raise ValueError("PR #358 live comparison or review count changed")
    if pr358["mergeable"] is True and pr358["merge_decision"] != "keep_draft_open_unmerged_no_auto_rebase":
        raise ValueError("mergeable=true must not authorize merging a stale draft")
    return {
        "snapshot_id": record["snapshot_id"],
        "main_sha": main["sha"],
        "rulesets_count": main["repository_rulesets_count"],
        "pr429": {"ahead": pr429["ahead_by"], "behind": pr429["behind_by"], "mergeable": pr429["mergeable"]},
        "pr358": {"ahead": pr358["ahead_by"], "behind": pr358["behind_by"], "mergeable": pr358["mergeable"], "draft": pr358["draft"]},
        "decision": "keep_both_restore_prs_unmerged"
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
    print("PASS: INFRA-001 Run118 governance read-back reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
