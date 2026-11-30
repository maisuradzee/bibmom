#!/usr/bin/env python3
"""Reproduce the frozen Run121 INFRA-001 live PR divergence read-back."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/infra001/pr429-pr358-live-divergence-run121-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/pr429-pr358-live-divergence-run121-2026-11-30.schema.json"


def reproduce(data_path: Path = DATA, schema_path: Path = SCHEMA) -> dict[str, Any]:
    snapshot = json.loads(data_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)

    numbers = {item["pr_number"] for item in snapshot["comparisons"]}
    if numbers != {358, 429}:
        raise ValueError("Run121 must contain exactly PR #358 and #429")
    for item in snapshot["comparisons"]:
        if item["behind_current_main"] <= 0 or item["merge_decision"] != "blocked":
            raise ValueError(f"stale PR #{item['pr_number']} cannot be merge-eligible")
        if item["ahead_of_current_main"] <= 0:
            raise ValueError(f"PR #{item['pr_number']} must preserve its divergent state")
    if not any(item["mergeable"] and item["behind_current_main"] > 0 for item in snapshot["comparisons"]):
        raise ValueError("the mergeable-but-stale warning case must remain represented")
    return {
        "audit_id": snapshot["audit_id"],
        "main_sha": snapshot["main_sha"],
        "comparisons": [
            {
                "pr_number": item["pr_number"],
                "head_sha": item["head_sha"],
                "ahead": item["ahead_of_current_main"],
                "behind": item["behind_current_main"],
                "mergeable": item["mergeable"],
                "merge_decision": item["merge_decision"],
            }
            for item in snapshot["comparisons"]
        ],
        "protection_readback": {
            "branch_metadata_protected": snapshot["protection_readback"]["branch_metadata_protected"],
            "rulesets": snapshot["protection_readback"]["repository_rulesets_count"],
            "classic_detail": snapshot["protection_readback"]["classic_protection_endpoint_status"],
        },
        "result": "PASS: frozen Run121 PR divergence and governance read-back reproduced",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--schema", type=Path, default=SCHEMA)
    args = parser.parse_args()
    print(json.dumps(reproduce(args.data, args.schema), ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
