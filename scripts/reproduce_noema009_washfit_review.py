#!/usr/bin/env python3
"""Reproduce the NOEMA-2026-080 evidence percentages from the frozen review counts."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/wash-fit-2025-systematic-review-evidence.json"
SCHEMA = ROOT / "data/noema-009/wash-fit-2025-systematic-review-evidence.schema.json"

def reproduce(data_path: Path = DATA, schema_path: Path = SCHEMA) -> dict[str, Any]:
    record = json.loads(data_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
    review = record["review"]
    total = review["included_studies_in_synthesis"]
    designs = review["study_design_counts"]
    if sum(designs.values()) != total:
        raise ValueError("study design counts do not reconcile")
    evidence = review["evidence_reporting"]
    facility = review["facility_counts"]
    metrics = {
        "quantitative_output_share_pct": round(100 * evidence["quantitative_service_outputs"] / total, 4),
        "longitudinal_output_change_share_pct": round(100 * evidence["longitudinal_output_changes"] / total, 4),
        "quantitative_outcome_share_pct": round(100 * evidence["quantitative_outcomes"] / total, 4),
        "studies_with_10plus_facilities_share_pct": round(100 * facility["studies_reporting_10_or_more_facilities"] / total, 4),
    }
    if metrics != record["derived_metrics"]:
        raise ValueError("derived percentages do not reproduce")
    if evidence["directly_measured_impacts"] != 0 or evidence["rigorous_control_groups"] != 0:
        raise ValueError("the evidence boundary was changed")
    return {"study_id": record["study_id"], "included_studies": total, "design_counts": designs, "derived_metrics": metrics, "causal_effect_claim_permitted": False}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--schema", type=Path, default=SCHEMA)
    args = parser.parse_args()
    print(json.dumps(reproduce(args.data, args.schema), ensure_ascii=False, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
