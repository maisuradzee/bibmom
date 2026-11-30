#!/usr/bin/env python3
"""Validate the design-only Georgia HCF WASH feasibility pilot protocol."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "data/noema-009/georgia-hcf-wash-feasibility-pilot-protocol-2026-11-30.json"
SCHEMA = ROOT / "data/noema-009/georgia-hcf-wash-feasibility-pilot-protocol-2026-11-30.schema.json"


def load_and_validate(protocol_path: Path = PROTOCOL, schema_path: Path = SCHEMA) -> dict[str, Any]:
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(protocol),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        detail = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors
        )
        raise ValueError(f"protocol schema validation failed: {detail}")
    return protocol


def validate_invariants(protocol: dict[str, Any]) -> dict[str, Any]:
    if protocol["status"] != "design_only":
        raise ValueError("protocol must remain design_only until an authorised pilot is approved")
    if protocol["sample_size"]["fixed_facility_count"] is not None:
        raise ValueError("a fixed facility count is prohibited before the sampling frame and ICC are known")
    if protocol["sample_size"]["powered_for_effectiveness"] is not False:
        raise ValueError("the feasibility pilot must not claim effectiveness power")
    if protocol["design"]["causal_effect_claim_permitted"] is not False:
        raise ValueError("causal effect claims are prohibited by this protocol")
    impact = protocol["impact_boundary"]
    if any(impact[key] is not False for key in (
        "patient_level_data_collected",
        "patient_identifiers_collected",
        "healthcare_associated_infection_rates_collected",
        "mortality_or_morbidity_outcomes_collected",
    )):
        raise ValueError("patient and clinical impact data require a separate approved protocol")
    privacy = protocol["privacy_and_publication"]
    if any(privacy[key] is not False for key in (
        "patient_level_data_allowed",
        "direct_identifiers_allowed",
        "facility_names_allowed",
        "exact_coordinates_allowed",
        "free_text_allowed",
    )):
        raise ValueError("direct, patient, facility or exact-location data are prohibited")
    if protocol["progression_criteria"]["status"] != "thresholds_not_yet_set":
        raise ValueError("progression thresholds must be agreed before enrolment")
    if protocol["design"]["randomization"] != "none_in_feasibility_phase":
        raise ValueError("this protocol is a feasibility phase, not a randomized effectiveness trial")
    if protocol["design"]["intervention"] == protocol["design"]["implementation_strategy"]:
        raise ValueError("the WASH FIT intervention and implementation strategy must be described separately")
    if len(protocol["design"]["implementation_strategy"]) < 80 or len(protocol["design"]["fidelity_and_adaptation"]) < 80:
        raise ValueError("implementation strategy and fidelity/adaptation details are incomplete")
    if protocol["assessment_schedule"]["assessment_months"] != [0, 6, 12]:
        raise ValueError("the frozen proposed assessment schedule changed")
    if len(protocol["domains"]["primary"]) != 5:
        raise ValueError("five WASH FIT primary domains must remain separately represented")
    if "not nationally representative" not in protocol["setting"]["proposed_sampling"]:
        raise ValueError("purposive feasibility sampling must disclose non-representativeness")
    return {
        "status": "PASS",
        "study_id": protocol["study_id"],
        "protocol_status": protocol["status"],
        "assessment_months": protocol["assessment_schedule"]["assessment_months"],
        "primary_domains": protocol["domains"]["primary"],
        "fixed_facility_count": None,
        "causal_effect_claim_permitted": False,
        "patient_level_data_collected": False,
        "result_class": "protocol_validation_only_no_field_data",
    }


def reproduce() -> dict[str, Any]:
    return validate_invariants(load_and_validate())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate the frozen protocol and print a compact result")
    args = parser.parse_args()
    result = reproduce()
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
