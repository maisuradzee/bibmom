#!/usr/bin/env python3
"""Reproduce the WIS Georgia portal-access boundary for Decree 447 evidence."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/decree447-2027-plan-evidence.json"
SCHEMA = ROOT / "data/noema-006/decree447-2027-plan-evidence.schema.json"


def reproduce(data_path: Path = DATA, schema_path: Path = SCHEMA) -> dict[str, Any]:
    record = json.loads(data_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)

    expected_milestones = ("submission", "ministerial_approval", "public_release", "implementation", "data_access")
    if any(record["milestones"][name]["status"] != "unverified" for name in expected_milestones):
        raise ValueError("WIS landing-page observation must not verify any plan lifecycle milestone")

    portal = record["source_access"]["wis_georgia_portal"]
    if portal["url"] != "https://wis.mepa.gov.ge/Home/Welcome":
        raise ValueError("unexpected WIS Georgia portal source")
    if "does not verify the 2027 plan submission" not in " ".join(record["evidence_boundary"]).lower():
        raise ValueError("evidence boundary must state that the observation is not evidence of non-submission")
    if record["deadline"] != "2026-12-01" or record["snapshot_date"] != "2026-11-30":
        raise ValueError("snapshot/deadline dates changed; create a new dated record instead of rewriting this one")

    return {
        "research_id": record["research_id"],
        "snapshot_at": record["snapshot_at"],
        "deadline": record["deadline"],
        "portal_observation": "landing_page_only",
        "freshwater_data_view_retrieved": False,
        "plan_submission_verified": False,
        "ministerial_approval_verified": False,
        "public_release_verified": False,
        "implementation_verified": False,
        "data_access_verified": False,
        "legal_compliance_conclusion": "not_assessed",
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
