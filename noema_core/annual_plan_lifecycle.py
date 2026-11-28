"""Evidence-separated lifecycle contract for Georgia's annual water-monitoring plan.

This metadata-only prototype distinguishes statutory submission, ministerial
approval, public release, implementation and monitoring-data access. It never
infers legal compliance from another milestone or from missing public evidence.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date, datetime
from urllib.parse import urlsplit
from typing import Any


class AnnualPlanLifecycleError(ValueError):
    """Raised when annual-plan milestone evidence is incomplete or ambiguous."""


_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_OPAQUE = re.compile(r"^opaque-[A-Za-z0-9_-]{3,56}$")
_STAGES = (
    "submission",
    "ministerial_approval",
    "public_release",
    "implementation",
    "monitoring_data_access",
)
_STATUSES = {"not_verified", "reported", "document_reviewed", "authority_confirmed"}
_MILESTONE_FIELDS = {
    "status", "event_date", "evidence_ref", "source_sha256", "authority_name"
}
_ROOT_FIELDS = {
    "schema_version", "record_id", "as_of", "due_date",
    "public_release_deadline", "legal_compliance_conclusion",
    "milestones", "source", "interpretation_limits", "privacy",
}
_SOURCE_FIELDS = {
    "publisher", "instrument", "articles", "url", "accessed_at",
    "annex_url", "annex_payload_status", "annex_byte_length_reported",
    "annex_mime_type_reported", "annex_sha256",
}


def _calendar_date(value: Any, field: str) -> date:
    if type(value) is not date:
        raise AnnualPlanLifecycleError(f"{field} must be a calendar date, not datetime")
    return value


def _public_https_url(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value or len(value) > 2048:
        raise AnnualPlanLifecycleError(f"{field} must be a bounded absolute HTTPS URL")
    try:
        parsed = urlsplit(value)
        _ = parsed.port
    except ValueError as exc:
        raise AnnualPlanLifecycleError(f"{field} has an invalid URL authority") from exc
    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        raise AnnualPlanLifecycleError(
            f"{field} must be HTTPS without credentials, query or fragment"
        )
    return value


def _validate_milestone(value: Any, stage: str, as_of: date) -> None:
    if not isinstance(value, Mapping):
        raise AnnualPlanLifecycleError(f"{stage} must be an object")
    if set(value) != _MILESTONE_FIELDS:
        raise AnnualPlanLifecycleError(f"{stage} has missing or unapproved fields")
    status = value["status"]
    if not isinstance(status, str) or status not in _STATUSES:
        raise AnnualPlanLifecycleError(f"{stage}.status is unsupported")

    event_date = value["event_date"]
    evidence_ref = value["evidence_ref"]
    source_sha256 = value["source_sha256"]
    authority_name = value["authority_name"]

    if status == "not_verified":
        if any(item is not None for item in (event_date, evidence_ref, source_sha256, authority_name)):
            raise AnnualPlanLifecycleError(
                f"{stage} not_verified status must not carry event or evidence fields"
            )
        return

    event_date = _calendar_date(event_date, f"{stage}.event_date")
    if event_date > as_of:
        raise AnnualPlanLifecycleError(f"{stage}.event_date cannot be after as_of")
    if not isinstance(evidence_ref, str) or not _OPAQUE.fullmatch(evidence_ref):
        raise AnnualPlanLifecycleError(f"{stage}.evidence_ref must be an opaque reference")

    if source_sha256 is not None:
        if not isinstance(source_sha256, str) or not _SHA256.fullmatch(source_sha256):
            raise AnnualPlanLifecycleError(f"{stage}.source_sha256 must be 64 lowercase hex characters")
    if status in {"document_reviewed", "authority_confirmed"} and source_sha256 is None:
        raise AnnualPlanLifecycleError(
            f"{stage}.{status} requires a source_sha256 for the reviewed evidence snapshot"
        )
    if authority_name is not None and (
        not isinstance(authority_name, str) or not authority_name.strip() or len(authority_name) > 200
    ):
        raise AnnualPlanLifecycleError(f"{stage}.authority_name must be a bounded non-empty string")
    if status == "authority_confirmed" and authority_name is None:
        raise AnnualPlanLifecycleError(f"{stage}.authority_confirmed requires authority_name")


def validate_annual_plan_lifecycle(record: Mapping[str, Any]) -> None:
    """Validate metadata while keeping each legal/operational milestone independent."""
    if not isinstance(record, Mapping):
        raise AnnualPlanLifecycleError("record must be an object")
    if set(record) != _ROOT_FIELDS:
        raise AnnualPlanLifecycleError("record has missing or unapproved fields")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise AnnualPlanLifecycleError("schema_version must be integer 1")

    record_id = record["record_id"]
    if not isinstance(record_id, str) or not _OPAQUE.fullmatch(record_id):
        raise AnnualPlanLifecycleError("record_id must be an opaque reference")
    as_of = _calendar_date(record["as_of"], "as_of")
    due_date = _calendar_date(record["due_date"], "due_date")

    # Decree No.447/2026 Article 3(2)(a) states a submission-to-Minister
    # deadline. The reviewed text does not specify a separate public-release date.
    if record["public_release_deadline"] is not None:
        raise AnnualPlanLifecycleError("public_release_deadline is not specified by the reviewed source")
    if record["legal_compliance_conclusion"] != "not_assessed":
        raise AnnualPlanLifecycleError("legal_compliance_conclusion must remain not_assessed")

    milestones = record["milestones"]
    if not isinstance(milestones, Mapping) or set(milestones) != set(_STAGES):
        raise AnnualPlanLifecycleError("milestones must contain exactly the five independent stages")
    for stage in _STAGES:
        _validate_milestone(milestones[stage], stage, as_of)

    source = record["source"]
    if not isinstance(source, Mapping) or set(source) != _SOURCE_FIELDS:
        raise AnnualPlanLifecycleError("source has missing or unapproved fields")
    for field in ("publisher", "instrument", "accessed_at", "annex_mime_type_reported"):
        if not isinstance(source[field], str) or not source[field].strip():
            raise AnnualPlanLifecycleError(f"source.{field} must be non-empty text")
    _calendar_date(date.fromisoformat(source["accessed_at"]), "source.accessed_at")
    if not isinstance(source["articles"], list) or not source["articles"] or any(
        not isinstance(item, str) or not item.strip() for item in source["articles"]
    ):
        raise AnnualPlanLifecycleError("source.articles must be a non-empty string array")
    _public_https_url(source["url"], "source.url")
    _public_https_url(source["annex_url"], "source.annex_url")
    if source["annex_payload_status"] != "not_retrieved":
        raise AnnualPlanLifecycleError("this snapshot must retain the not_retrieved annex state")
    if type(source["annex_byte_length_reported"]) is not int or source["annex_byte_length_reported"] <= 0:
        raise AnnualPlanLifecycleError("annex_byte_length_reported must be a positive integer")
    if source["annex_sha256"] is not None:
        raise AnnualPlanLifecycleError("an un-retrieved annex must not claim a SHA-256 digest")

    limits = record["interpretation_limits"]
    if not isinstance(limits, list) or not limits or any(
        not isinstance(item, str) or len(item.strip()) < 20 for item in limits
    ):
        raise AnnualPlanLifecycleError("interpretation_limits must contain explicit limitations")
    privacy = record["privacy"]
    expected_privacy = {
        "personal_data_included", "exact_site_coordinates_included", "raw_sample_records_included"
    }
    if not isinstance(privacy, Mapping) or set(privacy) != expected_privacy:
        raise AnnualPlanLifecycleError("privacy has missing or unapproved fields")
    if any(type(privacy[field]) is not bool or privacy[field] for field in expected_privacy):
        raise AnnualPlanLifecycleError("this public snapshot must exclude personal, location and raw-sample data")


def assess_annual_plan_lifecycle(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return independent evidence states; never infer approval, release or compliance."""
    validate_annual_plan_lifecycle(record)
    as_of = record["as_of"]
    due_date = record["due_date"]
    submission = record["milestones"]["submission"]

    if submission["status"] == "not_verified":
        if as_of < due_date:
            submission_status = "upcoming"
        elif as_of == due_date:
            submission_status = "due_today"
        else:
            submission_status = "deadline_passed_status_unverified"
    elif submission["event_date"] <= due_date:
        submission_status = "submission_reported_on_time"
    else:
        submission_status = "submission_reported_after_deadline"

    return {
        "submission_deadline_status": submission_status,
        "milestone_evidence_statuses": {
            stage: record["milestones"][stage]["status"] for stage in _STAGES
        },
        "public_release_deadline": None,
        "approval_is_separate_from_submission": True,
        "public_release_is_separate_from_approval": True,
        "implementation_is_separate_from_publication": True,
        "data_access_is_separate_from_publication": True,
        "legal_compliance_conclusion": "not_assessed",
        "legal_compliance_determination_permitted": False,
    }
