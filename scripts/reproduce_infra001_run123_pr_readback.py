from __future__ import annotations

import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/infra001/run123-pr429-pr358-readback-2026-11-30.json"
SCHEMA = ROOT / "data/infra001/run123-pr429-pr358-readback-2026-11-30.schema.json"


def reproduce(snapshot_path: Path = SNAPSHOT) -> dict:
    data = json.loads(snapshot_path.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)

    if data["main_sha"] != "eef9b6c8bbe2606af7b02241f356b469603a84fb":
        raise ValueError("unexpected Main SHA in frozen read-back")
    by_number = {item["number"]: item for item in data["pull_requests"]}
    if set(by_number) != {429, 358}:
        raise ValueError("expected exactly PR #429 and PR #358")
    expected = {
        429: (14, 1266, 8, False, False, "0b2116c3c6109b398ac5ee450e8ae32dd79c5039"),
        358: (6, 1487, 4, True, True, "a06f0088190c903878cb890f2db835ad480d86eb"),
    }
    for number, (ahead, behind, changed, mergeable, draft, head_sha) in expected.items():
        pr = by_number[number]
        observed = (
            pr["ahead_by"], pr["behind_by"], pr["changed_files"],
            pr["mergeable"], pr["draft"], pr["head_sha"]
        )
        if observed != (ahead, behind, changed, mergeable, draft, head_sha):
            raise ValueError(f"PR #{number} read-back differs from the frozen comparison")
        if pr["compare_status"] != "diverged" or pr["decision"] != "hold_unmerged":
            raise ValueError(f"PR #{number} must remain held while diverged")
        if pr["submitted_review_count"] != 0:
            raise ValueError(f"PR #{number} review count differs from the snapshot")
    governance = data["repository_governance"]
    if governance["main_branch_protection_status"] != "not_observed":
        raise ValueError("unobserved branch protection must not be inferred")
    return {
        "audit_id": data["audit_id"],
        "main_sha": data["main_sha"],
        "prs": {
            str(n): {
                "ahead_by": by_number[n]["ahead_by"],
                "behind_by": by_number[n]["behind_by"],
                "decision": by_number[n]["decision"],
            }
            for n in (429, 358)
        },
        "branch_protection": "not_observed",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = reproduce()
    if args.check:
        print("PASS: INFRA-001 Run123 PR divergence read-back reproduced")
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
