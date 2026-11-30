#!/usr/bin/env python3
"""Validate the frozen Run119 live governance read-back without calling GitHub."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/infra001/run119-live-governance-readback-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/run119-live-governance-readback-2026-11-30.schema.json"


def reproduce() -> dict:
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)
    if snapshot["main"]["protected"] is not False or snapshot["main"]["repository_ruleset_count"] != 0:
        raise ValueError("Main protection snapshot changed; capture a fresh live read-back")
    if snapshot["main"]["classic_protection_endpoint_http_status"] != 403:
        raise ValueError("classic protection endpoint access state changed")
    for number in ("429", "358"):
        pr = snapshot["open_pull_requests"][number]
        if pr["state"] != "open" or pr["mergeable"] is not False or pr["comparison_status"] != "diverged":
            raise ValueError(f"PR #{number} is not in the frozen diverged/unmergeable state")
    if any(snapshot["privacy"].values()):
        raise ValueError("public read-back must not include secrets, backup bytes or personal data")
    return snapshot


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate the frozen read-back")
    parser.parse_args()
    snapshot = reproduce()
    print(json.dumps({
        "snapshot_id": snapshot["snapshot_id"],
        "main_sha": snapshot["main"]["sha"],
        "protected": snapshot["main"]["protected"],
        "rulesets": snapshot["main"]["repository_ruleset_count"],
        "pr429_behind": snapshot["open_pull_requests"]["429"]["behind_by"],
        "pr358_behind": snapshot["open_pull_requests"]["358"]["behind_by"],
        "restore_certified": snapshot["decision"]["restore_certified"],
    }, ensure_ascii=False, indent=2, sort_keys=True))
    print("PASS: INFRA-001 Run119 governance read-back reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
