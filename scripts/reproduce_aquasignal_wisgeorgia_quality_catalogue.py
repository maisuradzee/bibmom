#!/usr/bin/env python3
"""Validate the public-metadata-only WiseGeorgia quality-data access snapshot."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/noema-006/wisgeorgia-quality-data-catalogue-2026-11-30.json"
SCHEMA = ROOT / "data/noema-006/wisgeorgia-quality-data-catalogue-2026-11-30.schema.json"


def validate_snapshot(snapshot: dict, schema: dict) -> None:
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)
    if snapshot["source"]["reuse_permission_status"] != "not_verified":
        raise ValueError("WIS reuse permission must remain unverified")
    if snapshot["source"]["reuse_notice"] != "ALL RIGHTS RESERVED":
        raise ValueError("source rights notice changed; stop before copying any data")
    if any(snapshot["privacy"].values()):
        raise ValueError("raw station rows, coordinates, personal data or restricted bytes must not be published")
    if snapshot["indicator_crosswalk"]["C11"]["groundwater_nitrate_basis_status"] != "unresolved_conflict":
        raise ValueError("C11 groundwater nitrate basis cannot be silently resolved")
    if snapshot["indicator_crosswalk"]["C10"]["scope_reconciliation_status"] != "plausibly_explained_not_verified":
        raise ValueError("C10 site denominator difference requires source reconciliation")
    if not snapshot["indicator_methodology"]["C10"]["aggregate_series_filter"] or not snapshot["indicator_methodology"]["C11"]["gap_fill_method"]:
        raise ValueError("official C10/C11 gap-fill methodology must be preserved")
    if snapshot["freshness_assessment"]["current_operational_baseline_for_2026"]:
        raise ValueError("historical 2018/2020 indicator pages cannot be labelled a current 2026 baseline")
    if snapshot["legal_context"]["2027_plan_submission_status"] != "unverified_as_of_2026-11-30":
        raise ValueError("WIS page access must not be used to infer 2027 plan submission")


def reproduce(snapshot_path: Path = SNAPSHOT, schema_path: Path = SCHEMA) -> dict:
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validate_snapshot(snapshot, schema)
    return {
        "snapshot_id": snapshot["snapshot_id"],
        "access_status": snapshot["source"]["access_status"],
        "reuse_permission_status": snapshot["source"]["reuse_permission_status"],
        "river_table_period": [
            snapshot["visible_coverage"]["river_quality_table"]["period_start_year"],
            snapshot["visible_coverage"]["river_quality_table"]["period_end_year"],
        ],
        "groundwater_table_period": [
            snapshot["visible_coverage"]["groundwater_nitrate_table"]["period_start_year"],
            snapshot["visible_coverage"]["groundwater_nitrate_table"]["period_end_year"],
        ],
        "unresolved_reconciliation_count": len(snapshot["unresolved_reconciliation"]),
        "raw_rows_published": snapshot["source"]["raw_observations_copied"],
        "current_2026_baseline": snapshot["freshness_assessment"]["current_operational_baseline_for_2026"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate the frozen metadata snapshot")
    parser.parse_args()
    result = reproduce()
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    print("PASS: WiseGeorgia public quality-data access boundary reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
