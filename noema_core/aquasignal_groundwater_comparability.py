"""Fail-closed comparability gate for aggregate groundwater monitoring metrics.

This module compares metadata only. It does not calculate trends, prevalence,
water safety, potability, or legal compliance.
"""
from __future__ import annotations

_REQUIRED = (
    "metric_definition_id",
    "water_matrix",
    "unit",
    "denominator_definition",
    "sampling_frame_id",
    "method_version",
    "category_exclusivity",
)
_UNKNOWN = {None, "", "unknown", "not_stated", "not_specified"}


def assess_groundwater_metric_comparability(left: dict, right: dict) -> dict:
    """Classify whether two aggregate metrics have sufficient matching metadata."""
    if not isinstance(left, dict) or not isinstance(right, dict):
        raise TypeError("both metric metadata values must be objects")

    mismatches = [
        key for key in _REQUIRED
        if left.get(key) not in _UNKNOWN
        and right.get(key) not in _UNKNOWN
        and left.get(key) != right.get(key)
    ]
    if mismatches:
        return {
            "status": "not_comparable",
            "mismatches": sorted(mismatches),
            "missing_metadata": [],
        }

    missing = [
        key for key in _REQUIRED
        if left.get(key) in _UNKNOWN or right.get(key) in _UNKNOWN
    ]
    if missing:
        return {
            "status": "not_assessable",
            "mismatches": [],
            "missing_metadata": sorted(missing),
        }

    return {
        "status": "comparable",
        "mismatches": [],
        "missing_metadata": [],
    }
