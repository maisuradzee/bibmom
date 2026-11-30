"""Fail-closed evidence and legal-timeline checks for public EIA review records."""
from __future__ import annotations

from datetime import date
import re
from typing import Any


class EIAEvidenceError(ValueError):
    """Raised when an EIA record overstates retrieved evidence or legal timing."""


_TOP = {"schema_version", "record_id", "snapshot_date", "status", "project", "notice",
        "legal_timing", "verification", "review_matrix", "technical_reference", "limitations"}


def _closed(value: Any, keys: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise EIAEvidenceError(f"{label} must be an object")
    unknown, missing = set(value) - keys, keys - set(value)
    if unknown or missing:
        raise EIAEvidenceError(
            f"{label} violates closed contract; unknown={sorted(unknown)}, missing={sorted(missing)}"
        )
    return value


def _date(value: str, label: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise EIAEvidenceError(f"{label} must be an ISO date") from exc


def validate_eia_review_record(record: dict[str, Any]) -> dict[str, Any]:
    """Validate the snapshot without calculating statutory compliance."""
    _closed(record, _TOP, "record")
    if record["schema_version"] != 1 or record["record_id"] != "NOEMA-2026-065":
        raise EIAEvidenceError("unsupported EIA record identity")
    if record["status"] != "documentary_snapshot_only":
        raise EIAEvidenceError("this record must remain documentary-only")

    project = _closed(record["project"], {"portal_record_id", "applicant", "activity", "locations", "municipality"}, "project")
    if project["portal_record_id"] != "c8b42fe7-7634-40d5-b428-aa58e2340f53":
        raise EIAEvidenceError("unexpected official portal record identifier")
    if not isinstance(project["locations"], list) or set(project["locations"]) != {"Bakuriani", "Didi Mitarbi"}:
        raise EIAEvidenceError("project locations must remain separately identified")

    notice = _closed(record["notice"], {"source_url", "notice_start_date", "notice_start_date_label", "notice_publication_date", "hearing_date", "hearing_time_local", "venue", "written_comment_deadline", "written_comment_deadline_inclusive", "submission_email", "submission_address", "portal_project_url", "portal_record_retrieval"}, "notice")
    start = _date(notice["notice_start_date"], "notice_start_date")
    hearing = _date(notice["hearing_date"], "hearing_date")
    deadline = _date(notice["written_comment_deadline"], "written_comment_deadline")
    if not start < hearing <= deadline:
        raise EIAEvidenceError("notice, hearing and comment-deadline order is invalid")
    if notice["notice_start_date_label"] != "დაწყების თარიღი":
        raise EIAEvidenceError("the source label for the listed date must be preserved")
    if notice["notice_publication_date"] is not None:
        raise EIAEvidenceError("a procedure start date must not be silently promoted to a publication date")
    if notice["portal_record_retrieval"] not in {"not_retrieved_by_this_run", "retrieved_metadata_only"}:
        raise EIAEvidenceError("portal retrieval status must reflect this run's evidence boundary")

    legal = _closed(record["legal_timing"], {"source_url", "consolidated_version_date", "article_3_day_definition", "article_12_4_public_comment_window_working_days", "article_12_5_hearing_window_working_days_min", "article_12_5_hearing_window_working_days_max", "article_12_5_minimum_hearing_notice_working_days", "article_12_6_notice_requirements", "article_10_3_review_requirements", "article_13_decision_requirements"}, "legal_timing")
    if legal["article_3_day_definition"] != "working_day":
        raise EIAEvidenceError("statutory 'day' must be interpreted as a working day")
    if (legal["article_12_4_public_comment_window_working_days"] != 40
        or legal["article_12_5_hearing_window_working_days_min"] != 25
        or legal["article_12_5_hearing_window_working_days_max"] != 30
        or legal["article_12_5_minimum_hearing_notice_working_days"] != 20):
        raise EIAEvidenceError("statutory EIA timing constants differ from the cited consolidated code")

    verification = _closed(record["verification"], {"portal_publication_date", "hearing_notice_publication_timestamp", "official_working_day_calendar_source", "eia_report_retrieved", "eia_report_sha256", "timeline_assessment", "legal_compliance_claim", "reason"}, "verification")
    missing_clock_inputs = (verification["portal_publication_date"] is None
        or verification["hearing_notice_publication_timestamp"] is None
        or verification["official_working_day_calendar_source"] is None)
    expected_timeline = "not_verifiable" if missing_clock_inputs else "requires_independent_legal_review"
    if verification["timeline_assessment"] != expected_timeline:
        raise EIAEvidenceError("timeline status overstates the available date/calendar evidence")
    if verification["legal_compliance_claim"] is not False:
        raise EIAEvidenceError("this metadata snapshot cannot make a legal-compliance finding")
    if verification["eia_report_retrieved"] is not False or verification["eia_report_sha256"] is not None:
        raise EIAEvidenceError("the EIA report has not been retrieved or hashed in this run")

    matrix = record["review_matrix"]
    if not isinstance(matrix, list) or len(matrix) != 10:
        raise EIAEvidenceError("review matrix must retain the ten preregistered topics")
    ids, reviewed = set(), 0
    for index, raw in enumerate(matrix):
        item = _closed(raw, {"id", "topic", "status", "questions", "evidence_ref"}, f"review_matrix[{index}]")
        if item["id"] in ids:
            raise EIAEvidenceError("review matrix identifiers must be unique")
        ids.add(item["id"])
        if not isinstance(item["questions"], list) or len(item["questions"]) < 2:
            raise EIAEvidenceError("each review topic requires at least two evidence questions")
        if item["status"] == "not_reviewed":
            if item["evidence_ref"] is not None:
                raise EIAEvidenceError("not-reviewed items cannot carry a verified evidence reference")
        elif item["status"] in {"reviewed", "independently_reviewed"}:
            ref = item["evidence_ref"]
            if not isinstance(ref, dict) or not re.fullmatch(r"[0-9a-f]{64}", str(ref.get("sha256", ""))) or not ref.get("page_or_section") or not ref.get("source_url"):
                raise EIAEvidenceError("reviewed items require a source URL, page/section and SHA-256")
            reviewed += 1
        else:
            raise EIAEvidenceError("unknown review-matrix evidence status")
    if verification["eia_report_retrieved"] is False and reviewed:
        raise EIAEvidenceError("EIA report claims cannot be reviewed before the report is retrieved")

    return {"record_id":record["record_id"],"snapshot_date":record["snapshot_date"],"notice_start_date":notice["notice_start_date"],"hearing_date":notice["hearing_date"],"written_comment_deadline":notice["written_comment_deadline"],"portal_publication_date":verification["portal_publication_date"],"hearing_notice_publication_timestamp":verification["hearing_notice_publication_timestamp"],"timeline_assessment":expected_timeline,"legal_compliance_claim":False,"eia_report_retrieved":False,"reviewed_matrix_items":reviewed,"total_matrix_items":len(matrix)}
