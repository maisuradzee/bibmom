#!/usr/bin/env python3
"""Reproduce the frozen Run117 PR #429 comparison and protection-readback boundary."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/infra001/pr429-readback-run117-post-status-sync-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/pr429-readback-run117-post-status-sync-2026-11-30.schema.json"


def reproduce(data_path: Path = DATA, schema_path: Path = SCHEMA) -> dict[str, Any]:
    record = json.loads(data_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
    if record["branch_protection"]["main_protected"] is not None:
        raise ValueError("unavailable current protection read-back must remain null")
    if record["branch_protection"]["last_known_snapshot"]["is_current"]:
        raise ValueError("Run115 protection metadata must remain explicitly historical")
    if record["pull_request"]["mergeable"] is not False or record["compare"]["status"] != "diverged":
        raise ValueError("diverged PR #429 must remain fail-closed")
    return {
        "main_sha": record["main_sha"],
        "pr_head_sha": record["pull_request"]["head_sha"],
        "ahead_by": record["compare"]["ahead_by"],
        "behind_by": record["compare"]["behind_by"],
        "compare_status": record["compare"]["status"],
        "mergeable": record["pull_request"]["mergeable"],
        "current_protection_readback": record["branch_protection"]["readback_status"],
        "last_known_protection_is_current": record["branch_protection"]["last_known_snapshot"]["is_current"],
        "decision": record["decision"],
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
