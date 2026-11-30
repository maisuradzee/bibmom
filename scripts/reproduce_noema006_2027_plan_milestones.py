#!/usr/bin/env python3
"""Validate and reproduce the frozen AquaSignal 2027 plan milestone snapshot."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-006" / "water-monitoring-plan-milestones-2027-run130-2026-11-30.json"
SCHEMA = ROOT / "data" / "noema-006" / "water-monitoring-plan-milestones-2027-run130-2026-11-30.schema.json"

def reproduce():
    record = json.loads(DATA.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(record))
    if errors:
        raise ValueError("; ".join(error.message for error in errors))
    milestones = record["milestones"]
    expected = {"submission", "ministerial_approval", "public_release", "implementation", "monitoring_data_access"}
    if set(milestones) != expected:
        raise ValueError("milestone set changed")
    if any(item["status"] != "unverified" or item["evidence"] is not None for item in milestones.values()):
        raise ValueError("snapshot must not claim unverified milestones")
    if record["deadline"]["status_at_snapshot"] != "upcoming_at_snapshot":
        raise ValueError("deadline state changed for the frozen 2026-11-30 snapshot")
    rules = record["rules"]
    if not rules["milestones_are_independent"] or any(
        rules[key] for key in (
            "absence_of_public_document_is_non_submission_evidence",
            "deadline_expiry_alone_proves_non_submission",
            "plan_approval_proves_implementation",
            "public_access_proves_open_reuse_licence",
        )
    ):
        raise ValueError("unsafe milestone inference rule")
    return {
        "snapshot_id": record["snapshot_id"],
        "as_of": record["observed_at"],
        "deadline": record["deadline"]["date"],
        "deadline_status": record["deadline"]["status_at_snapshot"],
        "milestones": {name: item["status"] for name, item in milestones.items()},
        "non_submission_inferred": False,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = reproduce()
    print("AquaSignal 2027 plan milestone snapshot reproduction OK" if args.check else json.dumps(result, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
