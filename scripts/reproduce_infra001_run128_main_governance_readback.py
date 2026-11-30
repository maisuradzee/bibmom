#!/usr/bin/env python3
"""Validate the frozen Run128 INFRA-001 governance read-back; this does not query GitHub."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker
ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/infra001/run128-main-governance-readback-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/run128-main-governance-readback-2026-11-30.schema.json"
def load_snapshot() -> tuple[dict[str, Any], dict[str, Any]]:
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)
    return snapshot, schema
def reproduce() -> dict[str, Any]:
    snapshot, _ = load_snapshot()
    expected = {429: (14, 1380, False, False, 0), 358: (6, 1601, True, True, 0), 558: (31, 178, False, False, 1)}
    observed = {}
    for item in snapshot["pull_requests"]:
        ahead, behind, mergeable, draft, review_count = expected[item["number"]]
        compare = item["compare"]
        actual = (compare["ahead_by"], compare["behind_by"], item["mergeable"], item["draft"], len(item["submitted_reviews"]))
        if actual != (ahead, behind, mergeable, draft, review_count):
            raise ValueError(f"Run128 read-back mismatch for PR #{item['number']}: {actual}")
        if compare["status"] != "diverged" or item["decision"] != "hold_unmerged":
            raise ValueError(f"unsafe merge decision for PR #{item['number']}")
        if item["number"] == 558 and any(r["state"] == "APPROVED" for r in item["submitted_reviews"]):
            raise ValueError("PR #558 COMMENTED review must not be promoted to approval")
        observed[item["number"]] = {"ahead": ahead, "behind": behind, "mergeable": mergeable, "draft": draft, "submitted_reviews": review_count, "decision": "hold_unmerged"}
    main = snapshot["main_branch"]
    if main["protected"] or main["protection_enabled"] or main["rulesets_count"] != 0 or main["required_status_checks_enforcement"] != "off":
        raise ValueError("Run128 Main governance boundary differs from the frozen read-back")
    return {"status": "REPRODUCED_RESULT", "main_sha": snapshot["main_sha"], "main_protected": main["protected"], "rulesets_count": main["rulesets_count"], "pull_requests": observed, "decision": "hold_all"}
if __name__ == "__main__":
    print(json.dumps(reproduce(), ensure_ascii=False, indent=2, sort_keys=True))
