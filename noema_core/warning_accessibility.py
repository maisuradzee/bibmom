"""Privacy-preserving validation for aggregate accessible-warning assessments."""
from __future__ import annotations

from datetime import datetime
import re
from typing import Any

class WarningAccessibilityValidationError(ValueError):
    """Raised when an accessibility assessment violates the public-safe contract."""

_TOP_LEVEL = {
    "schema_version", "record_type", "record_id", "event", "scope",
    "assessment_window", "cells", "privacy", "limitations",
}
_PRIVACY_FIELDS = {
    "aggregation_only", "person_level_records_included", "direct_identifiers_included",
    "disability_or_mobility_status_included", "exact_coordinates_included",
    "raw_message_content_included", "small_cell_suppression_applied",
    "minimum_cell_size", "data_controller_approved", "privacy_reviewer_approved",
    "approval_date_utc",
}
_COUNT_FIELDS = (
    "frame_n", "invited_n", "completed_n", "receipt_assessed_n", "received_n",
    "comprehension_assessed_n", "comprehension_correct_n",
    "action_feasibility_assessed_n", "action_feasible_n",
)
_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z$")


def _utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not _UTC.fullmatch(value):
        raise WarningAccessibilityValidationError(f"{field} must be canonical UTC ISO-8601 ending in Z")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise WarningAccessibilityValidationError(f"{field} is not a valid UTC timestamp") from exc


def validate_warning_accessibility_record(record: dict[str, Any]) -> None:
    """Validate the aggregate-only record and its denominator hierarchy."""
    if not isinstance(record, dict):
        raise WarningAccessibilityValidationError("record must be an object")
    unknown = set(record) - _TOP_LEVEL
    if unknown:
        raise WarningAccessibilityValidationError(f"unapproved top-level fields: {sorted(unknown)}")
    if record.get("schema_version") != 1:
        raise WarningAccessibilityValidationError("unsupported schema_version")
    record_type = record.get("record_type")
    if record_type not in {"synthetic_fixture", "observed_aggregate"}:
        raise WarningAccessibilityValidationError("record_type must be synthetic_fixture or observed_aggregate")

    event = record.get("event")
    if not isinstance(event, dict):
        raise WarningAccessibilityValidationError("event must be an object")
    issued = _utc(event.get("issued_at_utc"), "issued_at_utc")
    deadline = _utc(event.get("action_deadline_utc"), "action_deadline_utc")
    if deadline < issued:
        raise WarningAccessibilityValidationError("action_deadline_utc cannot precede issued_at_utc")

    window = record.get("assessment_window")
    if not isinstance(window, dict):
        raise WarningAccessibilityValidationError("assessment_window must be an object")
    start = _utc(window.get("start_utc"), "assessment_window.start_utc")
    end = _utc(window.get("end_utc"), "assessment_window.end_utc")
    if end < start:
        raise WarningAccessibilityValidationError("assessment window end cannot precede start")

    privacy = record.get("privacy")
    if not isinstance(privacy, dict) or set(privacy) != _PRIVACY_FIELDS:
        raise WarningAccessibilityValidationError("privacy fields do not match the closed contract")
    for field in (
        "aggregation_only", "small_cell_suppression_applied"
    ):
        if privacy.get(field) is not True:
            raise WarningAccessibilityValidationError(f"{field} must be true")
    for field in (
        "person_level_records_included", "direct_identifiers_included",
        "disability_or_mobility_status_included", "exact_coordinates_included",
        "raw_message_content_included"
    ):
        if privacy.get(field) is not False:
            raise WarningAccessibilityValidationError(f"{field} must be false")
    minimum = privacy.get("minimum_cell_size")
    if isinstance(minimum, bool) or not isinstance(minimum, int) or minimum < 10:
        raise WarningAccessibilityValidationError("minimum_cell_size must be at least 10")

    if record_type == "observed_aggregate":
        if privacy.get("data_controller_approved") is not True or privacy.get("privacy_reviewer_approved") is not True:
            raise WarningAccessibilityValidationError("observed aggregates require data-controller and privacy-review approval")
        _utc(privacy.get("approval_date_utc"), "privacy.approval_date_utc")
    else:
        if privacy.get("data_controller_approved") is not False or privacy.get("privacy_reviewer_approved") is not False:
            raise WarningAccessibilityValidationError("synthetic fixtures cannot claim real approval")
        if privacy.get("approval_date_utc") is not None:
            raise WarningAccessibilityValidationError("synthetic fixtures must not carry an approval date")

    cells = record.get("cells")
    if not isinstance(cells, list) or not cells:
        raise WarningAccessibilityValidationError("cells must be a non-empty array")
    seen: set[tuple[str, str, str]] = set()
    for index, cell in enumerate(cells):
        if not isinstance(cell, dict):
            raise WarningAccessibilityValidationError(f"cell {index} must be an object")
        key_fields = ("channel", "language_code", "format")
        key = tuple(cell.get(name) for name in key_fields)
        if any(not isinstance(part, str) or not part for part in key):
            raise WarningAccessibilityValidationError(f"cell {index} requires channel, language_code and format")
        if key in seen:
            raise WarningAccessibilityValidationError("duplicate channel-language-format cell")
        seen.add(key)

        values: dict[str, int] = {}
        for field in _COUNT_FIELDS:
            value = cell.get(field)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise WarningAccessibilityValidationError(f"cell {index} {field} must be a non-negative integer")
            values[field] = value
        if values["completed_n"] < minimum:
            raise WarningAccessibilityValidationError(f"cell {index} is below the small-cell suppression threshold")
        if values["invited_n"] > values["frame_n"]:
            raise WarningAccessibilityValidationError("invited_n cannot exceed frame_n")
        if values["completed_n"] > values["invited_n"]:
            raise WarningAccessibilityValidationError("completed_n cannot exceed invited_n")
        if values["receipt_assessed_n"] > values["completed_n"]:
            raise WarningAccessibilityValidationError("receipt_assessed_n cannot exceed completed_n")
        if values["received_n"] > values["receipt_assessed_n"]:
            raise WarningAccessibilityValidationError("received_n cannot exceed receipt_assessed_n")
        if values["comprehension_assessed_n"] > values["received_n"]:
            raise WarningAccessibilityValidationError("comprehension_assessed_n cannot exceed received_n")
        if values["comprehension_correct_n"] > values["comprehension_assessed_n"]:
            raise WarningAccessibilityValidationError("comprehension_correct_n cannot exceed comprehension_assessed_n")
        if values["action_feasibility_assessed_n"] > values["completed_n"]:
            raise WarningAccessibilityValidationError("action_feasibility_assessed_n cannot exceed completed_n")
        if values["action_feasible_n"] > values["action_feasibility_assessed_n"]:
            raise WarningAccessibilityValidationError("action_feasible_n cannot exceed action_feasibility_assessed_n")


def _rate(numerator: int, denominator: int, denominator_unit: str) -> dict[str, Any]:
    return {
        "numerator": numerator,
        "denominator": denominator,
        "rate": round(numerator / denominator, 6) if denominator else None,
        "denominator_unit": denominator_unit,
    }


def compute_warning_accessibility_metrics(record: dict[str, Any]) -> dict[str, Any]:
    """Return cell-level rates only; never pool unlike cells or infer causality."""
    validate_warning_accessibility_record(record)
    metrics = []
    for cell in record["cells"]:
        metrics.append({
            "channel": cell["channel"],
            "language_code": cell["language_code"],
            "format": cell["format"],
            "human_receipt": _rate(
                cell["received_n"], cell["receipt_assessed_n"],
                "respondents_assessed_for_warning_receipt"
            ),
            "message_comprehension": _rate(
                cell["comprehension_correct_n"], cell["comprehension_assessed_n"],
                "respondents_assessed_for_comprehension"
            ),
            "action_feasibility": _rate(
                cell["action_feasible_n"], cell["action_feasibility_assessed_n"],
                "respondents_assessed_for_action_feasibility"
            ),
        })
    return {
        "evidence_status": record["record_type"],
        "cell_metrics": metrics,
        "pooled_across_cells": False,
        "causal_effect_estimated": False,
        "endpoint_delivery_is_human_receipt": False,
    }
