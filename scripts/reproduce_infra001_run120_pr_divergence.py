#!/usr/bin/env python3
"""Reproduce the frozen Run120 INFRA-001 PR divergence audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/infra001/pr429-pr358-live-divergence-run120-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/pr429-pr358-live-divergence-run120-2026-11-30.schema.json"


def reproduce(data_path: Path = DATA, schema_path: Path = SCHEMA) -> dict[str, Any]:
    snapshot = json.loads(data_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)

    for item in snapshot["comparisons"]:
        if item["behind_current_main"] > 0 and item["merge_decision"] != "blocked":
            raise ValueError(f"stale PR #{item['pr_number']} cannot be merge-eligible")
        if item["compare_status"] == "diverged" and item["behind_current_main"] == 0:
            raise ValueError(f"PR #{item['pr_number']} divergence metadata is inconsistent")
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
        "protection_readback": snapshot["protection_readback"]["status"],
        "result": "PASS: frozen PR divergence and merge-gate snapshot reproduced",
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
