"""Conservative timing contract for event-level early-warning evidence.

The module separates issuance, receipt and impact-window timestamps. It never
infers human receipt from device delivery and never infers protective action.
"""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import parse_qsl, unquote_plus, urlsplit


class WarningTimingValidationError(ValueError):
    """Raised when a timing record violates the public-safe contract."""


ROOT_FIELDS = {
    "schema_version", "event_id", "hazard", "warning", "impact",
    "clock", "privacy", "evidence_sources", "limitations",
}
WARNING_FIELDS = {
    "issued_at_utc", "issued_uncertainty_seconds", "receipt_at_utc",
    "receipt_uncertainty_seconds", "receipt_basis",
}
IMPACT_FIELDS = {"basis", "earliest_at_utc", "latest_at_utc"}
CLOCK_FIELDS = {"synchronization_status"}
PRIVACY_FIELDS = {
    "aggregation_only", "direct_identifiers_included",
    "raw_message_content_included", "raw_device_logs_included",
    "small_cell_suppression_applied", "minimum_cell_size",
    "data_controller_approved", "privacy_reviewer_approved",
}
SOURCE_FIELDS = {"title", "url", "type"}
HAZARDS = {"flood", "landslide", "debris_flow", "avalanche", "drought", "heat", "hail", "wind", "other"}
RECEIPT_BASES = {"human_acknowledged", "operator_recorded", "device_delivery", "respondent_recall", "unknown"}
IMPACT_BASES = {"observed_onset_interval", "forecast_window", "unknown"}
CLOCK_STATES = {"verified", "unverified"}
EVENT_ID = re.compile(r"^evt_[a-f0-9]{16}$")
UTC_TIMESTAMP = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")


def _object(value: Any, name: str, fields: set[str]) -> Mapping[str, Any]:
    if not isinstance(value, dict) or set(value) != fields:
        raise WarningTimingValidationError(f"{name} must contain exactly the approved fields")
    return value


def _timestamp(value: Any, name: str) -> datetime:
    if not isinstance(value, str) or not UTC_TIMESTAMP.fullmatch(value):
        raise WarningTimingValidationError(f"{name} must be a whole-second ISO-8601 UTC timestamp ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise WarningTimingValidationError(f"{name} is not a valid UTC timestamp") from exc
    if parsed.utcoffset() != timedelta(0):
        raise WarningTimingValidationError(f"{name} must use UTC")
    return parsed.astimezone(timezone.utc)


def _uncertainty(value: Any, name: str) -> int:
    if type(value) is not int or value < 0 or value > 86_400:
        raise WarningTimingValidationError(f"{name} must be an integer from 0 through 86400")
    return value



CREDENTIAL_QUERY_NAMES = {
    "token", "accesstoken", "refreshtoken", "idtoken", "bearertoken",
    "apikey", "xapikey", "clientsecret", "secret", "password",
    "signature", "sig", "authorization", "auth", "credential",
    "privatekey", "xauthtoken", "awsaccesskeyid", "xamzsignature",
    "xamzcredential", "xamzsecuritytoken", "xgoogsignature",
    "xgoogcredential", "googleaccessid",
}


def _credential_query_parameter(name: str) -> bool:
    """Detect credential-like query names after bounded decoding/normalization."""
    candidate = name
    for _ in range(4):
        normalized = re.sub(
            r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", candidate).casefold()
        )
        if normalized in CREDENTIAL_QUERY_NAMES:
            return True
        decoded = unquote_plus(candidate)
        if decoded == candidate:
            break
        candidate = decoded
    return False

def _public_https_url(value: Any, name: str) -> None:
    if (
        not isinstance(value, str)
        or not value
        or len(value) > 2048
        or any(ord(character) <= 0x20 or ord(character) == 0x7F for character in value)
    ):
        raise WarningTimingValidationError(f"{name} must be a bounded HTTPS URL without control characters")
    try:
        parsed = urlsplit(value)
        port = parsed.port
        query_fields = parse_qsl(
            parsed.query,
            keep_blank_values=True,
            strict_parsing=False,
            max_num_fields=64,
        )
    except ValueError as exc:
        raise WarningTimingValidationError(f"{name} is malformed or has too many query fields") from exc
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
        or "\\" in parsed.netloc
        or (port is not None and not 1 <= port <= 65535)
    ):
        raise WarningTimingValidationError(f"{name} must be HTTPS with a valid host/port and without user-info or fragment")
    if any(_credential_query_parameter(key) for key, _ in query_fields):
        raise WarningTimingValidationError(f"{name} contains a credential-like query parameter name")


def validate_warning_timing_record(record: Mapping[str, Any]) -> None:
    """Validate aggregate timing evidence; raw people/device logs are prohibited."""
    root = _object(record, "record", ROOT_FIELDS)
    if type(root["schema_version"]) is not int or root["schema_version"] != 1:
        raise WarningTimingValidationError("schema_version must be integer 1")
    if not isinstance(root["event_id"], str) or not EVENT_ID.fullmatch(root["event_id"]):
        raise WarningTimingValidationError("event_id must be an opaque non-personal event reference")
    if not isinstance(root["hazard"], str) or root["hazard"] not in HAZARDS:
        raise WarningTimingValidationError("unsupported hazard")

    warning = _object(root["warning"], "warning", WARNING_FIELDS)
    issued = _timestamp(warning["issued_at_utc"], "warning.issued_at_utc")
    _uncertainty(warning["issued_uncertainty_seconds"], "warning.issued_uncertainty_seconds")
    receipt_value = warning["receipt_at_utc"]
    receipt_basis = warning["receipt_basis"]
    receipt_uncertainty = _uncertainty(warning["receipt_uncertainty_seconds"], "warning.receipt_uncertainty_seconds")
    if not isinstance(receipt_basis, str) or receipt_basis not in RECEIPT_BASES:
        raise WarningTimingValidationError("unsupported receipt_basis")
    if receipt_value is None:
        if receipt_basis != "unknown" or receipt_uncertainty != 0:
            raise WarningTimingValidationError("missing receipt time requires unknown basis and zero uncertainty")
    else:
        receipt = _timestamp(receipt_value, "warning.receipt_at_utc")
        if receipt_basis == "unknown":
            raise WarningTimingValidationError("known receipt time cannot use unknown receipt_basis")
        if receipt < issued:
            raise WarningTimingValidationError("receipt timestamp cannot precede warning issuance")

    impact = _object(root["impact"], "impact", IMPACT_FIELDS)
    if not isinstance(impact["basis"], str) or impact["basis"] not in IMPACT_BASES:
        raise WarningTimingValidationError("unsupported impact basis")
    if impact["basis"] == "unknown":
        if impact["earliest_at_utc"] is not None or impact["latest_at_utc"] is not None:
            raise WarningTimingValidationError("unknown impact basis requires null impact bounds")
    else:
        earliest = _timestamp(impact["earliest_at_utc"], "impact.earliest_at_utc")
        latest = _timestamp(impact["latest_at_utc"], "impact.latest_at_utc")
        if latest < earliest:
            raise WarningTimingValidationError("impact interval end cannot precede its start")

    clock = _object(root["clock"], "clock", CLOCK_FIELDS)
    if not isinstance(clock["synchronization_status"], str) or clock["synchronization_status"] not in CLOCK_STATES:
        raise WarningTimingValidationError("unsupported clock synchronization status")

    privacy = _object(root["privacy"], "privacy", PRIVACY_FIELDS)
    expected = {
        "aggregation_only": True,
        "direct_identifiers_included": False,
        "raw_message_content_included": False,
        "raw_device_logs_included": False,
        "small_cell_suppression_applied": True,
        "data_controller_approved": True,
        "privacy_reviewer_approved": True,
    }
    for field, value in expected.items():
        if privacy[field] is not value:
            raise WarningTimingValidationError(f"privacy.{field} must be {str(value).lower()}")
    if type(privacy["minimum_cell_size"]) is not int or privacy["minimum_cell_size"] < 10:
        raise WarningTimingValidationError("minimum_cell_size must be an integer of at least 10")

    sources = root["evidence_sources"]
    if not isinstance(sources, list) or not sources:
        raise WarningTimingValidationError("evidence_sources must be a non-empty array")
    for index, raw in enumerate(sources):
        source = _object(raw, f"evidence_sources[{index}]", SOURCE_FIELDS)
        if not all(isinstance(source[key], str) and source[key].strip() for key in ("title", "type")):
            raise WarningTimingValidationError("evidence source title and type must be non-empty")
        _public_https_url(source["url"], f"evidence_sources[{index}].url")

    limitations = root["limitations"]
    if not isinstance(limitations, list) or not limitations or any(
        not isinstance(item, str) or len(item.strip()) < 10 for item in limitations
    ):
        raise WarningTimingValidationError("limitations must contain explicit non-empty statements")


def _time_bounds(center: datetime, uncertainty_seconds: int) -> tuple[datetime, datetime]:
    delta = timedelta(seconds=uncertainty_seconds)
    return center - delta, center + delta


def _lead_bounds(
    impact_earliest: datetime,
    impact_latest: datetime,
    reference_earliest: datetime,
    reference_latest: datetime,
) -> dict[str, int]:
    lower = int((impact_earliest - reference_latest).total_seconds())
    upper = int((impact_latest - reference_earliest).total_seconds())
    if lower > 0:
        status = "positive_within_bounds"
    elif upper < 0:
        status = "reference_after_impact"
    elif lower == 0 and upper == 0:
        status = "coincident"
    else:
        status = "indeterminate_interval_crosses_zero"
    return {"lower_seconds": lower, "upper_seconds": upper, "status": status}


def compute_warning_timing_metrics(record: Mapping[str, Any]) -> dict[str, Any]:
    """Compute issuance/receipt-to-impact bounds without inferring action or reach."""
    validate_warning_timing_record(record)
    warning = record["warning"]
    impact = record["impact"]
    human_receipt_claimed = warning["receipt_basis"] == "human_acknowledged"
    if record["clock"]["synchronization_status"] != "verified":
        return {
            "status": "not_estimable_clock_synchronization_unverified",
            "issue_to_impact": None,
            "receipt_to_impact": None,
            "human_receipt_claimed_by_record": human_receipt_claimed,
            "human_receipt_independently_authenticated": False,
            "clock_synchronization_evidence_status": "caller_declared_not_independently_authenticated",
            "human_receipt_inferred_from_device_delivery": False,
            "actionability_inference_permitted": False,
            "population_inference_permitted": False,
        }
    if impact["basis"] == "unknown":
        return {
            "status": "not_estimable_impact_time_unknown",
            "issue_to_impact": None,
            "receipt_to_impact": None,
            "human_receipt_claimed_by_record": human_receipt_claimed,
            "human_receipt_independently_authenticated": False,
            "clock_synchronization_evidence_status": "caller_declared_not_independently_authenticated",
            "human_receipt_inferred_from_device_delivery": False,
            "actionability_inference_permitted": False,
            "population_inference_permitted": False,
        }

    impact_earliest = _timestamp(impact["earliest_at_utc"], "impact.earliest_at_utc")
    impact_latest = _timestamp(impact["latest_at_utc"], "impact.latest_at_utc")
    issued = _timestamp(warning["issued_at_utc"], "warning.issued_at_utc")
    issue_earliest, issue_latest = _time_bounds(issued, warning["issued_uncertainty_seconds"])
    issue_metric = _lead_bounds(impact_earliest, impact_latest, issue_earliest, issue_latest)

    receipt_metric = None
    receipt_basis = warning["receipt_basis"]
    if warning["receipt_at_utc"] is not None:
        receipt = _timestamp(warning["receipt_at_utc"], "warning.receipt_at_utc")
        receipt_earliest, receipt_latest = _time_bounds(receipt, warning["receipt_uncertainty_seconds"])
        receipt_metric = _lead_bounds(impact_earliest, impact_latest, receipt_earliest, receipt_latest)
        metric_labels = {
            "human_acknowledged": "human_acknowledgement_to_impact",
            "operator_recorded": "operator_recorded_receipt_to_impact",
            "device_delivery": "device_delivery_to_impact_not_human_receipt",
            "respondent_recall": "self_reported_receipt_to_impact",
        }
        receipt_metric["metric_label"] = metric_labels[receipt_basis]
        receipt_metric["receipt_basis"] = receipt_basis
        receipt_metric["human_receipt_claimed_by_record"] = human_receipt_claimed
        receipt_metric["receipt_evidence_status"] = "caller_declared_not_independently_authenticated"

    return {
        "status": "estimable",
        "impact_basis": impact["basis"],
        "issue_to_impact": issue_metric,
        "receipt_to_impact": receipt_metric,
        "human_receipt_claimed_by_record": human_receipt_claimed,
        "human_receipt_independently_authenticated": False,
        "clock_synchronization_evidence_status": "caller_declared_not_independently_authenticated",
        "human_receipt_inferred_from_device_delivery": False,
        "actionability_inference_permitted": False,
        "population_inference_permitted": False,
    }
