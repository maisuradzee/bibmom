#!/usr/bin/env python3
"""Reproduce the Run126 current-Main governance read-back."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/infra001/run126-main-governance-readback-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/run126-main-governance-readback-2026-11-30.schema.json"

def load_snapshot() -> tuple[dict[str, Any], dict[str, Any]]:
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)
    return snapshot, schema

def reproduce() -> dict[str, Any]:
    snapshot, _ = load_snapshot()
    expected = {429: (14, 1318, False, False), 358: (6, 1539, False, True), 558: (30, 116, False, False)}
    observed = {}
    for item in snapshot["pull_requests"]:
        ahead, behind, mergeable, draft = expected[item["number"]]
        compare = item["compare"]
        if (compare["ahead_by"], compare["behind_by"], item["mergeable"], item["draft"]) != (ahead, behind, mergeable, draft):
            raise ValueError(f"current-Main comparison differs for PR #{item['number']}")
        if compare["status"] != "diverged" or item["decision"] != "hold_unmerged":
            raise ValueError(f"unsafe decision for PR #{item['number']}")
        observed[item["number"]] = {"ahead": ahead, "behind": behind, "draft": draft, "mergeable": mergeable}
    if snapshot["main_branch"]["protected"] or snapshot["main_branch"]["rulesets_count"] != 0:
        raise ValueError("Run126 Main protection state differs from the snapshot")
    if snapshot["main_branch"]["required_status_checks_enforcement"] != "off":
        raise ValueError("required-check enforcement state differs")
    return {"result":"PASS: Run126 governance snapshot validates; all three diverged PRs remain held","main_sha":snapshot["main_sha"],"pull_requests":observed,"rulesets_count":snapshot["main_branch"]["rulesets_count"],"main_protected":snapshot["main_branch"]["protected"]}

if __name__ == "__main__":
    print(json.dumps(reproduce(), ensure_ascii=False, indent=2, sort_keys=True))
