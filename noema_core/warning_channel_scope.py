"""Fail-closed distinction between public warning distribution and emergency contact."""
from __future__ import annotations

from datetime import date
from typing import Any


class WarningChannelScopeError(ValueError):
    """Raised when a service record blurs warning distribution and emergency contact."""


_TOP = {"schema_version", "record_id", "snapshot_date", "service", "app", "sources", "limitations"}
_SERVICE = {
    "service_id", "authority", "name", "purpose", "direction", "user_initiated", "audience",
    "mediums", "geographic_scope", "availability", "free", "pre_registration_required",
    "supports_mass_warning", "warning_receipt_semantics", "evidence_status",
}
_APP = {"name", "functions", "gps_location_sharing", "download_metrics"}
_GPS = {"conditional_on_gps_activation", "initiator_may_share_coordinates_during_conversation"}
_DOWNLOADS = {"report_year", "downloads_during_report_year", "cumulative_downloads_lower_bound", "cumulative_relation", "interpretation"}
_SOURCE_REQUIRED = {"source_id", "title", "publisher", "publication_date", "accessed_at", "url", "source_type", "facts_supported"}
_SOURCE_ALLOWED = _SOURCE_REQUIRED | {"pages"}


def _closed(value: Any, fields: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise WarningChannelScopeError(f"{label} must be an object")
    unknown = set(value) - fields
    missing = fields - set(value)
    if unknown or missing:
        raise WarningChannelScopeError(
            f"{label} fields violate the closed contract; unknown={sorted(unknown)}, missing={sorted(missing)}"
        )
    return value


def validate_112_emergency_contact_record(record: dict[str, Any]) -> None:
    """Validate source-bounded, public-safe metadata for the cited 112 service."""
    _closed(record, _TOP, "record")
    if record.get("schema_version") != 1 or record.get("record_id") != "NOEMA-2026-077":
        raise WarningChannelScopeError("unsupported record identity or schema version")
    try:
        date.fromisoformat(record["snapshot_date"])
    except (TypeError, ValueError) as exc:
        raise WarningChannelScopeError("snapshot_date must be an ISO date") from exc

    service = _closed(record.get("service"), _SERVICE, "service")
    if service.get("purpose") != "emergency_contact":
        raise WarningChannelScopeError("this evidence record is restricted to emergency_contact purpose")
    if service.get("direction") != "individual_to_emergency_service" or service.get("user_initiated") is not True:
        raise WarningChannelScopeError("emergency contact must remain user-initiated and inbound to the service")
    if service.get("supports_mass_warning") is not False:
        raise WarningChannelScopeError("emergency-contact service cannot be reclassified as mass warning")
    if service.get("warning_receipt_semantics") != "not_applicable":
        raise WarningChannelScopeError("emergency contact is not a warning-receipt event")
    if service.get("pre_registration_required") is not True:
        raise WarningChannelScopeError("the cited SMS/video service requires prior registration")
    if set(service.get("mediums", [])) != {"sms", "video_call"}:
        raise WarningChannelScopeError("the cited service media must remain SMS and video call")

    app = _closed(record.get("app"), _APP, "app")
    gps = _closed(app.get("gps_location_sharing"), _GPS, "app.gps_location_sharing")
    if gps != {"conditional_on_gps_activation": True, "initiator_may_share_coordinates_during_conversation": True}:
        raise WarningChannelScopeError("GPS sharing must remain conditional on activation and user action")
    downloads = _closed(app.get("download_metrics"), _DOWNLOADS, "app.download_metrics")
    if downloads.get("report_year") != 2024 or downloads.get("downloads_during_report_year") != 13907:
        raise WarningChannelScopeError("download metrics do not match the cited 2024 annual report")
    if downloads.get("cumulative_downloads_lower_bound") != 88500 or downloads.get("cumulative_relation") != "greater_than":
        raise WarningChannelScopeError("cumulative download figure must retain its strict greater-than bound")
    if downloads.get("interpretation") != "downloads_are_not_unique_active_users_warning_receipts_comprehension_or_action_outcomes":
        raise WarningChannelScopeError("download counts cannot be interpreted as warning or action outcomes")

    sources = record.get("sources")
    if not isinstance(sources, list) or len(sources) != 2:
        raise WarningChannelScopeError("exactly two official source records are required")
    ids = set()
    for index, item in enumerate(sources):
        if not isinstance(item, dict):
            raise WarningChannelScopeError(f"sources[{index}] must be an object")
        unknown = set(item) - _SOURCE_ALLOWED
        missing = _SOURCE_REQUIRED - set(item)
        if unknown or missing:
            raise WarningChannelScopeError(
                f"sources[{index}] fields violate the closed contract; unknown={sorted(unknown)}, missing={sorted(missing)}"
            )
        source = item
        if source["source_id"] in ids:
            raise WarningChannelScopeError("source IDs must be unique")
        ids.add(source["source_id"])
        if not source["url"].startswith("https://"):
            raise WarningChannelScopeError("source URLs must use HTTPS")
    if ids != {"GE_112_COMMUNICATION_CHANNELS", "GE_112_ANNUAL_REPORT_2024"}:
        raise WarningChannelScopeError("the evidence set must contain the service page and 2024 annual report")
    if not isinstance(record.get("limitations"), list) or len(record["limitations"]) < 3:
        raise WarningChannelScopeError("limitations must remain explicit")


def classify_112_service_for_warning_metrics(record: dict[str, Any]) -> dict[str, Any]:
    """Return a deterministic role classification; never count contact as warning receipt."""
    validate_112_emergency_contact_record(record)
    service = record["service"]
    return {
        "record_id": record["record_id"],
        "service_id": service["service_id"],
        "classification": "user_initiated_emergency_contact",
        "can_count_as_mass_warning_delivery": False,
        "can_count_as_human_warning_receipt": False,
        "requires_pre_registration": service["pre_registration_required"],
        "evidence_status": service["evidence_status"],
    }
