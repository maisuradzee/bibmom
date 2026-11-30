#!/usr/bin/env python3
"""Reproduce the Decree 447 annual water-monitoring-plan deadline state."""
from __future__ import annotations
import argparse, json
from datetime import date
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/aquasignal/monitoring-plan-2027-decree447-2026-11-30.json"
SCHEMA=ROOT/"data/aquasignal/monitoring-plan-2027-decree447-2026-11-30.schema.json"

def deadline_state(snapshot_date: str, deadline: str, submission_status: str) -> str:
    snapshot=date.fromisoformat(snapshot_date)
    due=date.fromisoformat(deadline)
    if submission_status=="verified":
        return "submission_verified"
    if snapshot < due:
        return "not_yet_due"
    if snapshot == due:
        return "due_today_submission_not_verified"
    return "deadline_passed_submission_unverified"

def reproduce(data_path: Path=DATA,schema_path: Path=SCHEMA)->dict[str,Any]:
    record=json.loads(data_path.read_text(encoding="utf-8"))
    schema=json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(record)
    plan=record["annual_plan"]
    state=deadline_state(record["snapshot_date"],plan["submission_deadline"],plan["submission_status"])
    if state!=plan["deadline_state"]:
        raise ValueError("frozen deadline state does not reproduce")
    if plan["ministerial_approval_status"]!="not_verified" or plan["publication_status"]!="not_verified" or plan["implementation_status"]!="not_verified":
        raise ValueError("approval, publication and implementation must remain separately unverified")
    return {"study_id":record["study_id"],"decree_number":447,"submission_deadline":plan["submission_deadline"],"snapshot_date":record["snapshot_date"],"deadline_state":state,"submission_status":plan["submission_status"],"approval_status":plan["ministerial_approval_status"],"publication_status":plan["publication_status"],"implementation_status":plan["implementation_status"],"requirements":len(record["requirements"])}

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=DATA)
    parser.add_argument("--schema",type=Path,default=SCHEMA)
    args=parser.parse_args()
    print(json.dumps(reproduce(args.data,args.schema),ensure_ascii=False,indent=2,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
