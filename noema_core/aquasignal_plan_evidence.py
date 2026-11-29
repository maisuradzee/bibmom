from __future__ import annotations

from datetime import date
import re
from urllib.parse import urlsplit
from typing import Any

MINISTRY_DEADLINE = date(2026, 12, 1)
MILESTONES = (
    "submission",
    "ministerial_approval",
    "public_release",
    "implementation",
    "data_access",
)
OFFICIAL_HOSTS = {
    "matsne.gov.ge",
    "www.matsne.gov.ge",
    "nea.gov.ge",
    "www.nea.gov.ge",
    "mepa.gov.ge",
    "www.mepa.gov.ge",
    "emoe.gov.ge",
    "www.emoe.gov.ge",
}
SOURCE_TYPES = {
    "submission": {"official_receipt", "official_plan"},
    "ministerial_approval": {"ministerial_order", "official_approval_record"},
    "public_release": {"official_publication"},
    "implementation": {"official_implementation_record"},
    "data_access": {"official_data_endpoint", "official_data_access_notice"},
}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _parse_date(value: Any, field: str) -> date:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO date string") from exc


def _validate_evidence(evidence: Any, milestone: str, *, require_verified_fields: bool) -> dict[str, Any]:
    if not isinstance(evidence, dict):
        raise ValueError(f"{milestone} evidence must be an object")

    required = {"source_url", "source_type", "document_date", "accessed_at"}
    if require_verified_fields:
        required |= {"sha256", "review_note"}
    missing = required - evidence.keys()
    if missing:
        raise ValueError(f"{milestone} evidence is missing: {', '.join(sorted(missing))}")

    source_type = evidence["source_type"]
    if source_type not in SOURCE_TYPES[milestone]:
        raise ValueError(f"unsupported evidence type for {milestone}")

    url = evidence["source_url"]
    if not isinstance(url, str) or len(url) > 2048:
        raise ValueError(f"{milestone} source_url must be a bounded HTTPS URL")
    try:
        parsed = urlsplit(url)
        hostname = (parsed.hostname or "").lower()
        has_invalid_port = parsed.port is not None
    except ValueError as exc:
        raise ValueError(f"{milestone} source_url is malformed") from exc
    if (
        parsed.scheme != "https"
        or hostname not in OFFICIAL_HOSTS
        or parsed.username is not None
        or parsed.password is not None
        or has_invalid_port
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError(f"{milestone} source_url must use an allowlisted official HTTPS host without credentials/query")

    _parse_date(evidence["document_date"], f"{milestone}.document_date")
    _parse_date(evidence["accessed_at"], f"{milestone}.accessed_at")

    if require_verified_fields:
        if not isinstance(evidence["sha256"], str) or not SHA256_RE.fullmatch(evidence["sha256"]):
            raise ValueError(f"{milestone} verified evidence requires a lowercase SHA-256 digest")
        if not isinstance(evidence["review_note"], str) or len(evidence["review_note"].strip()) < 10:
            raise ValueError(f"{milestone} verified evidence requires a review note")

    return evidence


def evaluate_plan_evidence(snapshot: dict[str, Any], as_of: str) -> dict[str, Any]:
    """Evaluate evidence milestones without inferring non-submission from missing public evidence.

    This validates metadata and chronology only. It does not fetch or authenticate source
    documents, make a legal-compliance determination, or infer that an unobserved milestone
    did not occur.
    """
    if not isinstance(snapshot, dict):
        raise TypeError("snapshot must be an object")

    deadline = _parse_date(snapshot.get("deadline"), "deadline")
    observed = _parse_date(as_of, "as_of")
    if observed < deadline:
        deadline_state = "upcoming"
    elif observed == deadline:
        deadline_state = "due_today"
    else:
        deadline_state = "elapsed"

    milestones = snapshot.get("milestones")
    if not isinstance(milestones, dict) or set(milestones) != set(MILESTONES):
        raise ValueError("snapshot must contain exactly the five independent milestones")

    states: dict[str, str] = {}
    submission_date: date | None = None
    for milestone in MILESTONES:
        item = milestones[milestone]
        if not isinstance(item, dict):
            raise ValueError(f"{milestone} must be an object")
        status = item.get("status")
        evidence = item.get("evidence")
        if status not in {"unverified", "candidate", "verified"}:
            raise ValueError(f"invalid status for {milestone}")
        if status == "unverified":
            if evidence is not None:
                raise ValueError(f"{milestone} unverified status must not carry evidence")
        elif status == "candidate":
            _validate_evidence(evidence, milestone, require_verified_fields=False)
        else:
            checked = _validate_evidence(evidence, milestone, require_verified_fields=True)
            if milestone == "submission":
                submission_date = _parse_date(checked["document_date"], "submission.document_date")
        states[milestone] = status

    if states["submission"] == "verified":
        submission_result = (
            "verified_submitted_by_deadline"
            if submission_date <= deadline
            else "verified_submission_after_deadline"
        )
    elif states["submission"] == "candidate":
        submission_result = "candidate_submission_evidence_requires_review"
    elif deadline_state == "upcoming":
        submission_result = "submission_unverified_deadline_upcoming"
    elif deadline_state == "due_today":
        submission_result = "submission_unverified_due_today"
    else:
        submission_result = "deadline_elapsed_submission_unverified"

    return {
        "deadline_state": deadline_state,
        "submission_result": submission_result,
        "milestone_states": states,
        "non_submission_inferred": False,
        "approval_inferred_from_submission": False,
        "publication_inferred_from_approval": False,
        "implementation_inferred_from_publication": False,
        "data_access_inferred_from_publication": False,
        "legal_compliance_determined": False,
    }
