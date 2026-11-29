"""Denominator-aware validation for the public GLAAS 2024/2025 evidence snapshot."""
from __future__ import annotations
import json
import math
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator

def _round_half_up_percent(numerator: int, denominator: int) -> int:
    if type(numerator) is not int or type(denominator) is not int:
        raise ValueError("numerator and denominator must be integers, not booleans")
    if denominator <= 0 or numerator < 0 or numerator > denominator:
        raise ValueError("invalid numerator/denominator bounds")
    return math.floor((100 * numerator / denominator) + 0.5)

def validate_snapshot(snapshot: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    """Validate schema, source links, denominator arithmetic and non-inference gates."""
    errors = sorted(Draft202012Validator(schema).iter_errors(snapshot), key=lambda e: list(e.path))
    if errors:
        first = errors[0]
        location = ".".join(str(part) for part in first.path) or "<root>"
        raise ValueError(f"schema validation failed at {location}: {first.message}")
    source_ids = [source["id"] for source in snapshot["sources"]]
    if len(source_ids) != len(set(source_ids)):
        raise ValueError("source IDs must be unique")
    known_sources = set(source_ids)
    indicator_ids = [item["id"] for item in snapshot["indicators"]]
    if len(indicator_ids) != len(set(indicator_ids)):
        raise ValueError("indicator IDs must be unique")
    denominators: set[int] = set()
    for item in snapshot["indicators"]:
        if item["source_id"] not in known_sources:
            raise ValueError(f"unknown source_id for indicator {item['id']}")
        expected = _round_half_up_percent(item["numerator"], item["denominator"])
        if item["reported_percent"] != expected:
            raise ValueError(f"reported percentage mismatch for {item['id']}: {item['reported_percent']} != {expected}")
        if item["not_population_coverage"] is not True:
            raise ValueError(f"country percentage cannot be treated as population coverage: {item['id']}")
        denominators.add(item["denominator"])
    if len(denominators) < 2:
        raise ValueError("question-specific denominators must remain explicit and variable")
    if snapshot["country_participation"]["country_response_values_extracted"] is not False:
        raise ValueError("Georgia response values were not extracted; do not imply otherwise")
    if snapshot["country_participation"]["country_specific_inference_permitted"] is not False:
        raise ValueError("country participation alone cannot authorize Georgia-specific inference")
    gates = snapshot["comparability_rules"]
    for key in ("cross_indicator_aggregation_permitted","cross_cycle_comparison_permitted","country_ranking_permitted","causal_inference_permitted","composite_score_permitted"):
        if gates[key] is not False:
            raise ValueError(f"{key} must remain fail-closed")
    access = snapshot["data_access"]
    if access["raw_dataset_downloaded"] or access["raw_dataset_copied_to_public_repository"]:
        raise ValueError("this metadata-only snapshot must not contain raw GLAAS data")
    package = access["third_party_package_metadata"]
    if package["raw_data_copied"] or package["underlying_who_data_reuse_terms_independently_confirmed"]:
        raise ValueError("third-party package metadata must not be treated as data-reuse permission")
    if any(snapshot["privacy"].values()):
        raise ValueError("public snapshot must not contain raw, personal, private or precise-location data")
    return {"status":"valid","study_id":snapshot["study_id"],"source_count":len(source_ids),
            "indicator_count":len(indicator_ids),"distinct_question_denominators":len(denominators),
            "raw_country_dataset_reanalysed":False,"georgia_response_values_extracted":False,
            "cross_indicator_aggregation_permitted":False}

def load_and_validate(snapshot_path: str | Path, schema_path: str | Path) -> dict[str, Any]:
    snapshot=json.loads(Path(snapshot_path).read_text(encoding="utf-8"))
    schema=json.loads(Path(schema_path).read_text(encoding="utf-8"))
    return validate_snapshot(snapshot,schema)
