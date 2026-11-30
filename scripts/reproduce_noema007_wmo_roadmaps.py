#!/usr/bin/env python3
"""Reproduce arithmetic derived from WMO's published 35-roadmap aggregates."""
from __future__ import annotations

import argparse
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data/noema-007/wmo-roadmaps-2026-source-snapshot.json"
DEFAULT_OUTPUT = ROOT / "data/noema-007/wmo-roadmaps-2026-derived-results.json"
DEFAULT_SOURCE_SCHEMA = ROOT / "data/noema-007/wmo-roadmaps-2026-source-snapshot.schema.json"
DEFAULT_DERIVED_SCHEMA = ROOT / "data/noema-007/wmo-roadmaps-2026-derived-results.schema.json"


def _validate(value: dict[str, Any], schema_path: Path, label: str) -> None:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(value),
        key=lambda error: (tuple(str(part) for part in error.absolute_path), error.message),
    )
    if errors:
        details = []
        for error in errors:
            location = "/".join(str(part) for part in error.absolute_path) or "$"
            details.append(f"{location}: {error.message}")
        raise ValueError(f"{label} schema validation failed: " + "; ".join(details))


def _percent(numerator: int, denominator: int) -> float:
    value = (Decimal(numerator) * Decimal(100) / Decimal(denominator)).quantize(
        Decimal("0.0001"), rounding=ROUND_HALF_UP
    )
    return float(value)


def reproduce(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Validate the frozen source set, then reproduce only published-aggregate arithmetic."""
    _validate(snapshot, DEFAULT_SOURCE_SCHEMA, "WMO roadmap source snapshot")
    source = snapshot["source"]
    values = snapshot["reported_aggregates"]
    total = values["government_validated_roadmaps_analyzed"]
    budgeted = values["roadmaps_with_clear_budget_allocations"]
    population = values["population_represented_approx"]
    children = values["children_age_0_14_approx"]
    youth = values["youth_age_18_24_approx"]
    investment = values["identified_investment_usd_approx"]
    countries = snapshot["analyzed_countries"]
    country_verification = source["country_list_verification"]
    if (
        country_verification["status"] != "exact_match"
        or country_verification["source_country_count"] != total
        or country_verification["snapshot_country_count"] != total
        or country_verification["matched_count"] != total
        or country_verification["missing"]
        or country_verification["extra"]
    ):
        raise ValueError("official WMO footnote country-list reconciliation is not an exact match")

    if len(countries) != total or len(set(countries)) != total:
        raise ValueError("analyzed country list must be unique and match the roadmap denominator")
    if not (0 < budgeted <= total):
        raise ValueError("budgeted roadmap count must be within the analyzed total")
    if not (0 <= children <= population and 0 <= youth <= population):
        raise ValueError("age-group aggregates must not exceed represented population")
    if investment <= 0 or population <= 0:
        raise ValueError("investment and population aggregates must be positive")

    mean_investment = int(
        (Decimal(investment) / Decimal(budgeted)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    )
    georgia_in_sample = any(country.casefold() == "georgia" for country in countries)

    result = {
        "source_snapshot": "data/noema-007/wmo-roadmaps-2026-source-snapshot.json",
        "method": "Deterministic Decimal arithmetic over WMO's published rounded aggregate values and the explicitly listed 35-country analysis set; no row-level roadmap data or causal model is used.",
        "results": {
            "analyzed_country_count": total,
            "geographical_regions_covered": values["geographical_regions_covered"],
            "georgia_in_analyzed_sample": georgia_in_sample,
            "roadmaps_not_in_clear_budget_subset": total - budgeted,
            "budgeted_roadmaps_share_percent": _percent(budgeted, total),
            "mean_identified_investment_per_budgeted_roadmap_usd": mean_investment,
            "children_age_0_14_share_of_represented_population_percent": _percent(children, population),
            "youth_age_18_24_share_of_represented_population_percent": _percent(youth, population),
            "prioritized_hazard_types": values["prioritized_hazard_types"],
        },
        "interpretation_boundary": [
            "All percentages are ratios of WMO-reported approximate aggregate counts and should not be read as actual warning reach, protective action, or population protection.",
            "The mean investment is arithmetic over the 20 roadmaps with clear budgets, not a representative cost benchmark or a Georgia estimate.",
            "The 15 roadmaps outside the clear-budget subset are not evidence of zero budget.",
            "Georgia is not among the 35 named countries in this analysis; this does not establish that Georgia has no national EW4All roadmap.",
            "This is a reproduced calculation from published rounded aggregates, not an independent reproduction or re-analysis of WMO's underlying roadmap documents.",
        ],
    }
    _validate(result, DEFAULT_DERIVED_SCHEMA, "WMO roadmap derived result")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check", action="store_true", help="compare generated result with frozen result")
    args = parser.parse_args()

    snapshot = json.loads(args.input.read_text(encoding="utf-8"))
    result = reproduce(snapshot)
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.check:
        frozen = json.loads(args.output.read_text(encoding="utf-8"))
        _validate(frozen, DEFAULT_DERIVED_SCHEMA, "frozen WMO roadmap result")
        if result != frozen:
            raise SystemExit("WMO roadmap derived results differ from frozen result")
        print("NOEMA-007 WMO roadmap arithmetic and country-sample boundary match frozen result")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
