"""Fail-closed classification of small drinking-water supply evidence events.

This is an evidence-routing helper, not a potability, compliance or alerting
engine. Synthetic tests only; no Georgian supply records are included.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
import re
from urllib.parse import urlsplit
from typing import Any

_ALLOWED_KINDS = {
    "sanitary_inspection",
    "laboratory_result",
    "sensor_observation",
    "water_safety_plan_review",
    "operator_action",
}
_FORBIDDEN_FIELDS = {
    "owner_name", "owner_contact", "household_id", "exact_address",
    "coordinates", "latitude", "longitude", "cadastral_code",
}


class SmallSupplyEvidenceError(ValueError):
    """Raised when an evidence event is incomplete or unsafe to ingest."""


def _required_text(event: Mapping[str, Any], field: str) -> str:
    value = event.get(field)
    if not isinstance(value, str) or not value.strip():
        raise SmallSupplyEvidenceError(f"{field} must be a non-empty string")
    return value.strip()


def _validate_common(event: Mapping[str, Any]) -> str:
    forbidden = sorted(_FORBIDDEN_FIELDS.intersection(event))
    if forbidden:
        raise SmallSupplyEvidenceError(
            "personal or precise-location fields are not accepted: " + ", ".join(forbidden)
        )
    supply_ref = _required_text(event, "supply_ref")
    if not re.fullmatch(r"opaque-[A-Za-z0-9_-]{3,56}", supply_ref):
        raise SmallSupplyEvidenceError("supply_ref must be an opaque, non-identifying token")
    observed_at = _required_text(event, "observed_at")
    try:
        parsed = datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise SmallSupplyEvidenceError("observed_at must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise SmallSupplyEvidenceError("observed_at must include a timezone offset")
    source_url = _required_text(event, "source_url")
    parsed_url = urlsplit(source_url)
    if parsed_url.scheme != "https" or not parsed_url.netloc or parsed_url.username or parsed_url.password:
        raise SmallSupplyEvidenceError("source_url must be an absolute HTTPS URL")
    _required_text(event, "method_id")
    return supply_ref


def classify_small_supply_evidence(event: Mapping[str, Any]) -> dict[str, Any]:
    """Classify evidence for human follow-up without making safety decisions."""
    if not isinstance(event, Mapping):
        raise SmallSupplyEvidenceError("event must be a mapping")
    supply_ref = _validate_common(event)
    kind = event.get("event_kind")
    if not isinstance(kind, str) or kind not in _ALLOWED_KINDS:
        raise SmallSupplyEvidenceError("event_kind is not an accepted evidence type")

    requires_lab = False
    if kind == "sanitary_inspection":
        risk = event.get("priority_risk_observed")
        if type(risk) is not bool:
            raise SmallSupplyEvidenceError("priority_risk_observed must be boolean")
        state = "FOLLOW_UP_REQUIRED" if risk else "NO_PRIORITY_RISK_OBSERVED_IN_INSPECTION"
        requires_lab = risk
    elif kind == "laboratory_result":
        qa = event.get("qa_qc_status")
        if not isinstance(qa, str) or qa not in {"passed", "failed", "not_recorded"}:
            raise SmallSupplyEvidenceError("qa_qc_status must be passed, failed or not_recorded")
        state = "LAB_RESULT_REVIEW_REQUIRED" if qa == "passed" else "LAB_RESULT_QUALITY_HOLD"
    elif kind == "sensor_observation":
        calibration = event.get("calibration_status")
        freshness = event.get("freshness_status")
        crossed = event.get("site_limit_crossed")
        if not isinstance(calibration, str) or calibration not in {"valid", "invalid", "unknown"}:
            raise SmallSupplyEvidenceError("calibration_status is invalid")
        if not isinstance(freshness, str) or freshness not in {"current", "stale", "unknown"}:
            raise SmallSupplyEvidenceError("freshness_status is invalid")
        if type(crossed) is not bool:
            raise SmallSupplyEvidenceError("site_limit_crossed must be boolean")
        if calibration != "valid" or freshness != "current":
            state = "DATA_QUALITY_HOLD"
        elif crossed:
            state = "OPERATOR_REVIEW_REQUIRED"
        else:
            state = "SENSOR_OBSERVATION_ONLY"
    elif kind == "water_safety_plan_review":
        review = event.get("review_status")
        if not isinstance(review, str) or review not in {"current", "overdue", "incomplete"}:
            raise SmallSupplyEvidenceError("review_status is invalid")
        state = "PLAN_REVIEW_REQUIRED" if review != "current" else "PLAN_REVIEW_RECORDED"
    else:
        _required_text(event, "action_ref")
        state = "ACTION_RECORDED_EFFECTIVENESS_UNVERIFIED"

    return {
        "supply_ref": supply_ref,
        "event_kind": kind,
        "follow_up_state": state,
        "requires_human_review": True,
        "requires_laboratory_confirmation": requires_lab,
        "potability_decision_permitted": False,
        "legal_compliance_decision_permitted": False,
        "automated_public_alert_permitted": False,
    }
