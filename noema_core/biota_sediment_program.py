"""Evidence-separated tracker for Decree 447/2026 biota/sediment transition.

This public-safe prototype tracks programme-element evidence and the statutory
monitoring-start milestone. It does not ingest sample rows, identify sites,
select substances, or determine legal compliance or drinking-water safety.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date
from typing import Any
from urllib.parse import urlsplit


class BiotaSedimentProgramError(ValueError):
    """Raised when statutory transition evidence is incomplete or ambiguous."""


_DEADLINE = date(2028, 1, 1)
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_OPAQUE = re.compile(r"^opaque-[A-Za-z0-9_-]{3,56}$")
_STATUSES = {"not_verified", "reported", "document_reviewed", "authority_confirmed"}
_ELEMENTS = (
    "priority_substances",
    "monitoring_sites",
    "analytical_methods",
    "laboratory_requirements",
    "monitoring_frequency",
)
_MILESTONE_FIELDS = {"status", "event_date", "evidence_ref", "source_sha256", "authority_name"}
_ROOT_FIELDS = {
    "schema_version", "record_id", "as_of", "statutory_start_deadline",
    "required_matrices", "programme_elements", "monitoring_start",
    "legal_compliance_conclusion", "source", "interpretation_limits", "privacy",
}
_SOURCE_FIELDS = {"publisher", "instrument", "articles", "url", "accessed_at"}


def _calendar_date(value: Any, field: str) -> date:
    if type(value) is not date:
        raise BiotaSedimentProgramError(f"{field} must be a calendar date, not datetime")
    return value


def _public_https_url(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value or len(value) > 2048:
        raise BiotaSedimentProgramError(f"{field} must be a bounded absolute HTTPS URL")
    try:
        parsed = urlsplit(value)
        _ = parsed.port
    except ValueError as exc:
        raise BiotaSedimentProgramError(f"{field} has an invalid URL authority") from exc
    if (parsed.scheme.lower() != "https" or not parsed.hostname
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment):
        raise BiotaSedimentProgramError(f"{field} must be HTTPS without credentials, query or fragment")


def _validate_milestone(value: Any, name: str, as_of: date) -> None:
    if not isinstance(value, Mapping) or set(value) != _MILESTONE_FIELDS:
        raise BiotaSedimentProgramError(f"{name} has missing or unapproved fields")
    status = value["status"]
    if not isinstance(status, str) or status not in _STATUSES:
        raise BiotaSedimentProgramError(f"{name}.status is unsupported")
    event_date = value["event_date"]
    evidence_ref = value["evidence_ref"]
    source_sha256 = value["source_sha256"]
    authority_name = value["authority_name"]
    if status == "not_verified":
        if any(item is not None for item in (event_date, evidence_ref, source_sha256, authority_name)):
            raise BiotaSedimentProgramError(f"{name} not_verified status must not carry evidence fields")
        return
    event_date = _calendar_date(event_date, f"{name}.event_date")
    if event_date > as_of:
        raise BiotaSedimentProgramError(f"{name}.event_date cannot be after as_of")
    if not isinstance(evidence_ref, str) or not _OPAQUE.fullmatch(evidence_ref):
        raise BiotaSedimentProgramError(f"{name}.evidence_ref must be an opaque reference")
    if source_sha256 is not None and (not isinstance(source_sha256, str) or not _SHA256.fullmatch(source_sha256)):
        raise BiotaSedimentProgramError(f"{name}.source_sha256 must be 64 lowercase hex characters")
    if status in {"document_reviewed", "authority_confirmed"} and source_sha256 is None:
        raise BiotaSedimentProgramError(f"{name}.{status} requires source_sha256")
    if authority_name is not None and (not isinstance(authority_name, str) or not authority_name.strip() or len(authority_name) > 200):
        raise BiotaSedimentProgramError(f"{name}.authority_name must be bounded non-empty text")
    if status == "authority_confirmed" and authority_name is None:
        raise BiotaSedimentProgramError(f"{name}.authority_confirmed requires authority_name")


def validate_biota_sediment_program(record: Mapping[str, Any]) -> None:
    """Validate a public-safe record without inferring implementation or compliance."""
    if not isinstance(record, Mapping) or set(record) != _ROOT_FIELDS:
        raise BiotaSedimentProgramError("record has missing or unapproved fields")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise BiotaSedimentProgramError("schema_version must be integer 1")
    if not isinstance(record["record_id"], str) or not _OPAQUE.fullmatch(record["record_id"]):
        raise BiotaSedimentProgramError("record_id must be an opaque reference")
    as_of = _calendar_date(record["as_of"], "as_of")
    deadline = _calendar_date(record["statutory_start_deadline"], "statutory_start_deadline")
    if deadline != _DEADLINE:
        raise BiotaSedimentProgramError("statutory_start_deadline must match Decree 447/2026 Article 7(4)")
    if record["required_matrices"] != ["biota", "bottom_sediment"]:
        raise BiotaSedimentProgramError("required_matrices must preserve biota and bottom_sediment as distinct matrices")
    elements = record["programme_elements"]
    if not isinstance(elements, Mapping) or set(elements) != set(_ELEMENTS):
        raise BiotaSedimentProgramError("programme_elements must contain the five Article 7(5) elements")
    for element in _ELEMENTS:
        _validate_milestone(elements[element], f"programme_elements.{element}", as_of)
    _validate_milestone(record["monitoring_start"], "monitoring_start", as_of)
    if record["legal_compliance_conclusion"] != "not_assessed":
        raise BiotaSedimentProgramError("legal_compliance_conclusion must remain not_assessed")
    source = record["source"]
    if not isinstance(source, Mapping) or set(source) != _SOURCE_FIELDS:
        raise BiotaSedimentProgramError("source has missing or unapproved fields")
    for field in ("publisher", "instrument"):
        if not isinstance(source[field], str) or not source[field].strip():
            raise BiotaSedimentProgramError(f"source.{field} must be non-empty text")
    if source["articles"] != ["7(3)", "7(4)", "7(5)"]:
        raise BiotaSedimentProgramError("source.articles must identify the reviewed transition provisions")
    _public_https_url(source["url"], "source.url")
    if not isinstance(source["accessed_at"], str):
        raise BiotaSedimentProgramError("source.accessed_at must be an ISO calendar date")
    try:
        _calendar_date(date.fromisoformat(source["accessed_at"]), "source.accessed_at")
    except ValueError as exc:
        raise BiotaSedimentProgramError("source.accessed_at must be an ISO calendar date") from exc
    limits = record["interpretation_limits"]
    if not isinstance(limits, list) or not limits or any(not isinstance(x, str) or len(x.strip()) < 20 for x in limits):
        raise BiotaSedimentProgramError("interpretation_limits must contain explicit limitations")
    privacy = record["privacy"]
    expected = {"personal_data_included", "precise_site_coordinates_included", "raw_sample_records_included", "restricted_attachment_bytes_included"}
    if not isinstance(privacy, Mapping) or set(privacy) != expected or any(type(privacy[k]) is not bool or privacy[k] for k in expected):
        raise BiotaSedimentProgramError("public snapshot must exclude personal, precise-location, raw-sample and restricted bytes")


def assess_biota_sediment_program(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return evidence readiness only; never emit a legal-compliance decision."""
    validate_biota_sediment_program(record)
    statuses = {name: record["programme_elements"][name]["status"] for name in _ELEMENTS}
    documented = sum(status in {"document_reviewed", "authority_confirmed"} for status in statuses.values())
    if documented == 0:
        programme_status = "programme_evidence_not_verified"
    elif documented == len(_ELEMENTS):
        programme_status = "all_required_programme_elements_documented"
    else:
        programme_status = "programme_partially_documented"
    start = record["monitoring_start"]
    if start["status"] == "not_verified":
        start_status = "statutory_start_deadline_upcoming" if record["as_of"] < _DEADLINE else "deadline_passed_start_evidence_unverified"
    elif start["event_date"] <= _DEADLINE:
        start_status = "monitoring_start_reported_by_deadline"
    else:
        start_status = "monitoring_start_reported_after_deadline"
    return {
        "programme_status": programme_status,
        "documented_programme_element_count": documented,
        "required_programme_element_count": len(_ELEMENTS),
        "programme_element_statuses": statuses,
        "monitoring_start_status": start_status,
        "statutory_start_deadline": _DEADLINE.isoformat(),
        "legal_compliance_conclusion": "not_assessed",
        "legal_compliance_determination_permitted": False,
        "drinking_water_safety_determination_permitted": False,
        "site_or_substance_list_inference_permitted": False,
    }
