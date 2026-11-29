#!/usr/bin/env python3
"""Reproduce arithmetic derived from the frozen UNDRR MHEWS 2026 source snapshot."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "noema-007" / "mhews-2026-source-snapshot.json"
DEFAULT_OUTPUT = ROOT / "data" / "noema-007" / "mhews-2026-derived-results.json"
DEFAULT_SCHEMA = ROOT / "data" / "noema-007" / "mhews-2026-source-snapshot.schema.json"

PILLARS = (
    "disaster_risk_knowledge",
    "detection_monitoring_forecasting",
    "warning_dissemination_communication",
    "preparedness_to_respond",
)


def validate_snapshot(snapshot: dict[str, Any], schema_path: Path = DEFAULT_SCHEMA) -> None:
    """Validate source provenance and closed snapshot shape before arithmetic."""
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(snapshot),
        key=lambda error: (
            tuple(str(part) for part in error.absolute_path),
            error.message,
        ),
    )
    if errors:
        details = []
        for error in errors:
            location = "/".join(str(part) for part in error.absolute_path) or "$"
            details.append(f"{location}: {error.message}")
        raise ValueError("MHEWS source snapshot schema validation failed: " + "; ".join(details))


def reproduce(snapshot: dict[str, Any]) -> dict[str, Any]:
    validate_snapshot(snapshot)
    if snapshot.get("schema_version") != 1:
        raise ValueError("unsupported source snapshot schema_version")
    source = snapshot.get("source")
    if not isinstance(source, dict) or not str(source.get("url", "")).startswith("https://"):
        raise ValueError("source URL must be HTTPS")

    denominator = snapshot.get("mhews_countries")
    reporting = snapshot.get("reporting_countries")
    if not isinstance(denominator, int) or isinstance(denominator, bool) or denominator <= 0:
        raise ValueError("mhews_countries must be a positive integer")
    if reporting != denominator:
        raise ValueError("source snapshot must keep the MHEWS reporting denominator explicit")

    counts = snapshot.get("pillar_counts")
    if not isinstance(counts, dict) or set(counts) != set(PILLARS):
        raise ValueError("pillar_counts must contain exactly the four MHEWS pillars")
    for pillar in PILLARS:
        count = counts[pillar]
        if not isinstance(count, int) or isinstance(count, bool) or not 0 <= count <= denominator:
            raise ValueError(f"invalid country count for {pillar}")

    all_four = snapshot.get("all_four_pillars")
    if not isinstance(all_four, int) or isinstance(all_four, bool):
        raise ValueError("all_four_pillars must be an integer")
    if not 0 <= all_four <= min(counts.values()):
        raise ValueError("all_four_pillars must not exceed any individual pillar count")

    score = snapshot.get("preparedness_average_score")
    if not isinstance(score, dict):
        raise ValueError("preparedness_average_score is required")
    start = score.get("start")
    end = score.get("end")
    if any(not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1
           for value in (start, end)):
        raise ValueError("preparedness scores must be numeric values in [0, 1]")

    return {
        "schema_version": 1,
        "study_id": snapshot["study_id"],
        "source_url": source["url"],
        "source_accessed_at": source["accessed_at"],
        "denominator_countries": denominator,
        "denominator_definition": "countries reporting MHEWS in the 2026 source snapshot",
        "pillar_percentages": {
            pillar: round(counts[pillar] * 100 / denominator, 4)
            for pillar in PILLARS
        },
        "countries_not_reporting_by_pillar": {
            pillar: denominator - counts[pillar]
            for pillar in PILLARS
        },
        "all_four_pillars": {
            "count": all_four,
            "percent": round(all_four * 100 / denominator, 4),
        },
        "countries_not_reporting_all_four_pillars": denominator - all_four,
        "countries_not_reporting_all_four_pillars_percent": round((denominator - all_four) * 100 / denominator, 4),
        "all_four_share_below_half": (all_four * 2) < denominator,
        "weakest_reported_pillar": min(PILLARS, key=lambda pillar: counts[pillar]),
        "preparedness_average_score_change": {
            "from_year": score["comparison_period_start"],
            "to_year": score["comparison_period_end"],
            "from": start,
            "to": end,
            "absolute_change": round(end - start, 4),
        },
        "interpretation_boundary": (
            snapshot["interpretation_boundary"]
            + " Counts labelled not_reporting indicate missing source-reported capability evidence, not proven absence of capability."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    snapshot = json.loads(args.input.read_text(encoding="utf-8"))
    result = reproduce(snapshot)
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
