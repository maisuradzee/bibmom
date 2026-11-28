"""Fail-closed audit helpers for groundwater monitoring count semantics."""
from __future__ import annotations

from typing import Any


def audit_groundwater_denominators(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Return diagnostics without silently reconciling ambiguous counts.

    The source reports 72 assessment points, 66 wells and 8 springs. Because it
    does not state that wells and springs are disjoint components of the 72,
    their sum is a conditional diagnostic, not a corrected total.
    """
    counts = snapshot["reported_counts"]
    assessment = counts["groundwater_assessment"]
    laboratory = counts["laboratory_2024"]
    nitrate = counts["nitrate_risk_fieldwork"]
    target = counts["separate_network_target"]

    component_sum = assessment["wells"] + assessment["springs"]
    category_sum = sum(laboratory["analysis_or_sample_counts"].values())
    return {
        "reported_monitoring_points": assessment["monitoring_points"],
        "wells_plus_springs_if_disjoint": component_sum,
        "conditional_difference_if_disjoint": component_sum - assessment["monitoring_points"],
        "component_reconciliation": "unresolved_not_comparable_without_source_definition",
        "reported_lab_samples": laboratory["reported_samples"],
        "analysis_category_sum": category_sum,
        "category_sum_matches_reported_total": category_sum == laboratory["reported_samples"],
        "category_percentages_allowed": False,
        "category_exclusivity": laboratory["categories_mutually_exclusive"],
        "nitrate_field_study_points": nitrate["field_study_points"],
        "confirmed_nitrate_positive_points": nitrate["confirmed_positive_points"],
        "nitrate_positive_prevalence_allowed": False,
        "target_progress_percentage": None,
        "target_comparable_to_assessed_points": target["comparable_to_72_assessed_points"],
        "target_progress_blocker": "denominator_scope_not_proven_comparable",
    }
