"""Privacy-preserving validation for aggregate accessible-warning assessments."""
from __future__ import annotations

from datetime import datetime
import re
from typing import Any
from urllib.parse import urlsplit


class WarningAccessibilityValidationError(ValueError):
    """Raised when an accessibility assessment violates the public-safe contract."""


_TOP_LEVEL = {
    "schema_version", "record_type", "record_id", "event", "scope",
    "assessment_window", "cells", "privacy", "limitations",
}
_EVENT_FIELDS = {
    "hazard", "authority", "warning_reference", "source_url",
    "issued_at_utc", "action_deadline_utc",
}
_SCOPE_FIELDS = {"area_level", "area_code"}
_WINDOW_FIELDS = {"start_utc", "end_utc"}
_PRIVACY_FIELDS = {
    "aggregation_only", "person_level_records_included", "direct_identifiers_included",
    "disability_or_mobility_status_included", "exact_coordinates_included",
    "raw_message_content_included", "device_ids_included", "raw_device_logs_included",
    "small_cell_suppression_applied",
    "minimum_cell_size", "data_controller_approved", "privacy_reviewer_approved",
    "approval_date_utc",
}
_COUNT_FIELDS = (
    "frame_n", "invited_n", "completed_n", "receipt_assessed_n", "received_n",
    "comprehension_assessed_n", "comprehension_correct_n",
    "action_feasibility_assessed_n", "action_feasible_n",
)
_CELL_FIELDS = {"channel", "language_code", "format", "presence_context", "presence_context_basis", "presence_context_source_ref", *_COUNT_FIELDS}
_CHANNELS = {
    "cell_broadcast", "sms", "radio", "siren", "official_app",
    "community_relay", "broadcast_tv", "other",
}
_FORMATS = {
    "plain_text", "screen_reader_compatible_text", "large_print", "audio",
    "captioned_video", "sign_language_video", "easy_read", "pictogram", "vibration",
}
_HAZARDS = {"flood", "landslide", "debris_flow", "avalanche", "drought", "heat", "hail", "wind", "other"}
_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z$")
_LANGUAGE = re.compile(r"^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})?$")
_RECORD_ID = re.compile(r"^wa_[A-Za-z0-9_-]{8,48}$")
_AREA_CODE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{1,31}$")
_WARNING_REF = re.compile(r"^[A-Za-z0-9_-]{4,64}$")
_PRESENCE_REF = re.compile(r"^(SYNTH|SRC|NOT)-[A-Za-z0-9_-]{3,48}$")
_PRESENCE_CONTEXTS = {"usual_resident_presence", "temporary_presence", "transit_or_service_hub_presence", "work_or_school_presence", "movement_constraint_accessibility", "not_assessed"}
_PRESENCE_BASES = {"official_aggregate", "transport_aggregate", "facility_occupancy_aggregate", "community_partner_aggregate", "synthetic", "not_assessed"}


def _exact_fields(value: Any, expected: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise WarningAccessibilityValidationError(f"{label} must be an object")
    unknown = set(value) - expected
    missing = expected - set(value)
    if unknown or missing:
        raise WarningAccessibilityValidationError(
            f"{label} fields do not match the closed contract; unapproved={sorted(unknown)}, missing={sorted(missing)}"
        )
    return value


def _utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not _UTC.fullmatch(value):
        raise WarningAccessibilityValidationError(f"{field} must be canonical UTC ISO-8601 ending in Z")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise WarningAccessibilityValidationError(f"{field} is not a valid UTC timestamp") from exc


def validate_warning_accessibility_record(record: dict[str, Any]) -> None:
    """Validate the aggregate-only record and its denominator hierarchy."""
    record = _exact_fields(record, _TOP_LEVEL, "record")
    if record.get("schema_version") != 1:
        raise WarningAccessibilityValidationError("unsupported schema_version")
    record_type = record.get("record_type")
    if record_type not in {"synthetic_fixture", "observed_aggregate"}:
        raise WarningAccessibilityValidationError("record_type must be synthetic_fixture or observed_aggregate")
    if not isinstance(record.get("record_id"), str) or not _RECORD_ID.fullmatch(record["record_id"]):
        raise WarningAccessibilityValidationError("record_id has an invalid public-safe shape")

    event = _exact_fields(record.get("event"), _EVENT_FIELDS, "event")
    if event.get("hazard") not in _HAZARDS:
        raise WarningAccessibilityValidationError("event hazard is not supported")
    if not isinstance(event.get("authority"), str) or not event["authority"].strip():
        raise WarningAccessibilityValidationError("event authority is required")
    if not isinstance(event.get("warning_reference"), str) or not _WARNING_REF.fullmatch(event["warning_reference"]):
        raise WarningAccessibilityValidationError("warning_reference has an invalid shape")
    parsed_url = urlsplit(event.get("source_url", ""))
    if parsed_url.scheme != "https" or not parsed_url.netloc or parsed_url.username or parsed_url.password:
        raise WarningAccessibilityValidationError("source_url must be HTTPS without user-info credentials")
    issued = _utc(event.get("issued_at_utc"), "issued_at_utc")
    deadline = _utc(event.get("action_deadline_utc"), "action_deadline_utc")
    if deadline < issued:
        raise WarningAccessibilityValidationError("action_deadline_utc cannot precede issued_at_utc")

    scope = _exact_fields(record.get("scope"), _SCOPE_FIELDS, "scope")
    if scope.get("area_level") not in {"river_basin", "municipality", "region"}:
        raise WarningAccessibilityValidationError("scope area_level is not supported")
    if not isinstance(scope.get("area_code"), str) or not _AREA_CODE.fullmatch(scope["area_code"]):
        raise WarningAccessibilityValidationError("scope area_code has an invalid coarse-area shape")

    window = _exact_fields(record.get("assessment_window"), _WINDOW_FIELDS, "assessment_window")
    start = _utc(window.get("start_utc"), "assessment_window.start_utc")
    end = _utc(window.get("end_utc"), "assessment_window.end_utc")
    if end < start:
        raise WarningAccessibilityValidationError("assessment window end cannot precede start")

    privacy = _exact_fields(record.get("privacy"), _PRIVACY_FIELDS, "privacy")
    for field in ("aggregation_only", "small_cell_suppression_applied"):
        if privacy.get(field) is not True:
            raise WarningAccessibilityValidationError(f"{field} must be true")
    for field in (
        "person_level_records_included", "direct_identifiers_included",
        "disability_or_mobility_status_included", "exact_coordinates_included",
        "raw_message_content_included", "device_ids_included", "raw_device_logs_included",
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
    seen: set[tuple[str, str, str, str]] = set()
    for index, raw_cell in enumerate(cells):
        cell = _exact_fields(raw_cell, _CELL_FIELDS, f"cell {index}")
        key = (cell["channel"], cell["language_code"], cell["format"], cell["presence_context"])
        if cell["channel"] not in _CHANNELS or cell["format"] not in _FORMATS:
            raise WarningAccessibilityValidationError(f"cell {index} channel or format is not supported")
        if not isinstance(cell["language_code"], str) or not _LANGUAGE.fullmatch(cell["language_code"]):
            raise WarningAccessibilityValidationError(f"cell {index} language_code has an invalid shape")
        if cell["presence_context"] not in _PRESENCE_CONTEXTS:
            raise WarningAccessibilityValidationError(f"cell {index} presence_context is not supported")
        if cell["presence_context_basis"] not in _PRESENCE_BASES:
            raise WarningAccessibilityValidationError(f"cell {index} presence_context_basis is not supported")
        source_ref = cell["presence_context_source_ref"]
        if not isinstance(source_ref, str) or not _PRESENCE_REF.fullmatch(source_ref):
            raise WarningAccessibilityValidationError(f"cell {index} presence_context_source_ref has an invalid shape")
        if cell["presence_context"] == "not_assessed":
            if cell["presence_context_basis"] != "not_assessed" or not source_ref.startswith("NOT-"):
                raise WarningAccessibilityValidationError("not_assessed presence context requires not_assessed basis and NOT source reference")
        elif cell["presence_context_basis"] == "not_assessed":
            raise WarningAccessibilityValidationError("assessed presence context cannot use not_assessed basis")
        if record_type == "synthetic_fixture":
            if cell["presence_context_basis"] != "synthetic" or not source_ref.startswith("SYNTH-"):
                raise WarningAccessibilityValidationError("synthetic fixture presence context requires synthetic basis and SYNTH source reference")
        elif cell["presence_context_basis"] == "synthetic" or not source_ref.startswith(("SRC-", "NOT-")):
            raise WarningAccessibilityValidationError("observed aggregate presence context requires a non-synthetic source reference")
        if key in seen:
            raise WarningAccessibilityValidationError("duplicate channel-language-format-presence-context cell")
        seen.add(key)

        values: dict[str, int] = {}
        for field in _COUNT_FIELDS:
            value = cell.get(field)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise WarningAccessibilityValidationError(f"cell {index} {field} must be a non-negative integer")
            values[field] = value
        if any(0 < value < minimum for value in values.values()):
            raise WarningAccessibilityValidationError(f"cell {index} contains a non-zero count below the small-cell suppression threshold")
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

    limitations = record.get("limitations")
    if not isinstance(limitations, list) or len(limitations) < 3 or any(not isinstance(item, str) or len(item) < 20 for item in limitations):
        raise WarningAccessibilityValidationError("at least three explicit limitations are required")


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
            "presence_context": cell["presence_context"],
            "presence_context_basis": cell["presence_context_basis"],
            "presence_context_source_ref": cell["presence_context_source_ref"],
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
