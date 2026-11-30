#!/usr/bin/env python3
"""Reproduce the frozen INFRA-001 Run129 governance snapshot."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/infra001/run129-main-governance-readback-2026-11-30.json"
SCHEMA=ROOT/"data/infra001/run129-main-governance-readback-2026-11-30.schema.json"
def reproduce():
    record=json.loads(DATA.read_text(encoding="utf-8"))
    schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors=list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(record))
    if errors: raise ValueError("; ".join(e.message for e in errors))
    prs={p["number"]:p for p in record["pull_requests"]}
    if set(prs)!={429,358,558}: raise ValueError("held PR set changed")
    expected={429:(14,1460,1474),358:(6,1681,1687),558:(31,258,289)}
    for n,(ahead,behind,total) in expected.items():
        p=prs[n]
        if (p["ahead_by"],p["behind_by"],p["ahead_by"]+p["behind_by"])!=(ahead,behind,total):
            raise ValueError(f"PR #{n} comparison arithmetic changed")
        if p["mergeable"] or p["merge_status"]!="diverged": raise ValueError(f"PR #{n} is not held as recorded")
    if any(record["actions_taken"].values()): raise ValueError("snapshot unexpectedly claims a mutating action")
    if record["main_branch"]["protected"] or record["main_branch"]["repository_rulesets_count"]!=0:
        raise ValueError("Main protection boundary changed")
    if [r["state"] for r in prs[558]["reviews"]]!=["COMMENTED"]: raise ValueError("PR #558 review state changed")
    return {"snapshot_id":record["snapshot_id"],"main_sha":record["main_sha"],"main_protected":record["main_branch"]["protected"],"rulesets":record["main_branch"]["repository_rulesets_count"],"held_prs":{str(n):{"ahead":prs[n]["ahead_by"],"behind":prs[n]["behind_by"],"mergeable":prs[n]["mergeable"]} for n in (429,358,558)}}
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--check",action="store_true"); a=p.parse_args()
    result=reproduce()
    print("INFRA-001 Run129 governance read-back reproduction OK" if a.check else json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__": main()
