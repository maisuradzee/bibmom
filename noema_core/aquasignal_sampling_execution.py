"""AquaSignal sample-execution ledger with analyte/matrix-specific denominators.

This metadata-only control separates planned quantities from observed execution.
It does not determine potability or legal compliance.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date
from typing import Any
from urllib.parse import urlsplit


class SamplingExecutionError(ValueError):
    """Raised when sample-execution evidence is incomplete or ambiguous."""


_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_OPAQUE = re.compile(r"^opaque-[A-Za-z0-9_-]{3,56}$")
_ROOT_FIELDS = {
    "schema_version", "record_id", "study_id", "as_of", "evidence_status",
    "source", "planned_groups", "reported_total_planned_count",
    "denominator_policy", "interpretation_limits", "privacy",
}
_SOURCE_FIELDS = {
    "publisher", "title", "url", "publication_date_status", "accessed_at",
}
_GROUP_FIELDS = {
    "group_id", "matrix", "planned_count", "planned_count_kind", "execution",
}
_EXECUTION_FIELDS = {
    "status", "collected_count", "received_count", "valid_count",
    "tested_count", "reported_count", "evidence_ref", "source_sha256",
}
_COUNT_FIELDS = (
    "collected_count", "received_count", "valid_count",
    "tested_count", "reported_count",
)
_MATRICES = {"drinking_water", "bottled_water"}
_GROUP_MATRIX = {
    "base_drinking_water": "drinking_water",
    "additional_bottled_water": "bottled_water",
}


def _https_url(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value or len(value) > 2048:
        raise SamplingExecutionError(f"{field} must be a bounded HTTPS URL")
    try:
        parsed = urlsplit(value)
        _ = parsed.port
    except ValueError as exc:
        raise SamplingExecutionError(f"{field} is malformed") from exc
    if (
        parsed.scheme.lower() != "https" or not parsed.hostname
        or parsed.username is not None or parsed.password is not None
        or parsed.query or parsed.fragment
    ):
        raise SamplingExecutionError(f"{field} must be HTTPS without credentials, query or fragment")


def _count(value: Any, field: str) -> int | None:
    if value is None:
        return None
    if type(value) is not int or value < 0:
        raise SamplingExecutionError(f"{field} must be a non-negative integer or null")
    return value


def validate_sampling_execution_record(record: Mapping[str, Any]) -> None:
    """Validate a closed, privacy-safe plan/execution record."""
    if not isinstance(record, Mapping) or set(record) != _ROOT_FIELDS:
        raise SamplingExecutionError("record has missing or unapproved fields")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise SamplingExecutionError("schema_version must be integer 1")
    if record["record_id"] != "AQUASIGNAL-NFA-2026-EXECUTION-2026-11-29":
        raise SamplingExecutionError("record_id is not the approved snapshot")
    if record["study_id"] != "NOEMA-2026-006" or record["evidence_status"] != "FACT":
        raise SamplingExecutionError("study_id or evidence_status is unsupported")
    source = record["source"]
    if not isinstance(source, Mapping) or set(source) != _SOURCE_FIELDS:
        raise SamplingExecutionError("source has missing or unapproved fields")
    try:
        as_of = date.fromisoformat(record["as_of"])
        accessed_at = date.fromisoformat(source["accessed_at"])
    except (TypeError, ValueError, KeyError) as exc:
        raise SamplingExecutionError("as_of/accessed_at must be ISO calendar dates") from exc
    if as_of.isoformat() != record["as_of"] or accessed_at > as_of:
        raise SamplingExecutionError("source date must not be after the snapshot date")
    for field in ("publisher", "title", "publication_date_status"):
        if not isinstance(source[field], str) or not source[field].strip():
            raise SamplingExecutionError(f"source.{field} must be non-empty text")
    _https_url(source["url"], "source.url")

    groups = record["planned_groups"]
    if not isinstance(groups, list) or len(groups) != 2:
        raise SamplingExecutionError("exactly two separate planned sample groups are required")
    group_ids: set[str] = set()
    matrices: set[str] = set()
    planned_total = 0
    for group in groups:
        if not isinstance(group, Mapping) or set(group) != _GROUP_FIELDS:
            raise SamplingExecutionError("planned group has missing or unapproved fields")
        group_id = group["group_id"]
        matrix = group["matrix"]
        if (
            not isinstance(group_id, str) or group_id not in _GROUP_MATRIX
            or not isinstance(matrix, str) or matrix not in _MATRICES
        ):
            raise SamplingExecutionError("unsupported group_id or water matrix")
        if _GROUP_MATRIX[group_id] != matrix:
            raise SamplingExecutionError("sample group and water matrix do not match")
        if group_id in group_ids or matrix in matrices:
            raise SamplingExecutionError("sample groups and matrices must remain distinct")
        group_ids.add(group_id)
        matrices.add(matrix)
        planned = group["planned_count"]
        if type(planned) is not int or planned <= 0:
            raise SamplingExecutionError("planned_count must be a positive integer")
        if not isinstance(group["planned_count_kind"], str) or group["planned_count_kind"] not in {"fixed", "estimate"}:
            raise SamplingExecutionError("planned_count_kind must be fixed or estimate")
        planned_total += planned

        execution = group["execution"]
        if not isinstance(execution, Mapping) or set(execution) != _EXECUTION_FIELDS:
            raise SamplingExecutionError("execution has missing or unapproved fields")
        status = execution["status"]
        if not isinstance(status, str) or status not in {"not_retrieved", "reported", "document_reviewed"}:
            raise SamplingExecutionError("unsupported execution evidence status")
        counts = {field: _count(execution[field], field) for field in _COUNT_FIELDS}
        if status == "not_retrieved":
            if any(value is not None for value in counts.values()):
                raise SamplingExecutionError("not_retrieved execution cannot carry sample counts")
            if execution["evidence_ref"] is not None or execution["source_sha256"] is not None:
                raise SamplingExecutionError("not_retrieved execution cannot carry evidence references")
        else:
            if not isinstance(execution["evidence_ref"], str) or not _OPAQUE.fullmatch(execution["evidence_ref"]):
                raise SamplingExecutionError("reported execution requires an opaque evidence_ref")
            if not any(value is not None for value in counts.values()):
                raise SamplingExecutionError("reported execution requires at least one observed count")
            digest = execution["source_sha256"]
            if digest is not None and (not isinstance(digest, str) or not _SHA256.fullmatch(digest)):
                raise SamplingExecutionError("source_sha256 must be 64 lowercase hexadecimal characters")
            if status == "document_reviewed" and digest is None:
                raise SamplingExecutionError("document_reviewed execution requires source_sha256")

        previous = None
        for field in _COUNT_FIELDS:
            current = counts[field]
            if current is not None:
                if previous is None and field != "collected_count":
                    raise SamplingExecutionError(f"{field} requires the preceding execution-stage count")
                if previous is not None and current > previous:
                    raise SamplingExecutionError(f"{field} cannot exceed the preceding execution-stage count")
                previous = current
            elif previous is not None:
                # A later known stage after a missing intermediate stage is not auditable.
                later = _COUNT_FIELDS[_COUNT_FIELDS.index(field) + 1:]
                if any(counts[item] is not None for item in later):
                    raise SamplingExecutionError(f"missing {field} prevents validation of a later stage")

    if group_ids != set(_GROUP_MATRIX) or matrices != _MATRICES:
        raise SamplingExecutionError("both drinking-water and bottled-water groups must be present")
    if type(record["reported_total_planned_count"]) is not int or record["reported_total_planned_count"] != planned_total:
        raise SamplingExecutionError("reported_total_planned_count must equal the two source-reported plan groups")
    if record["denominator_policy"] != "valid_tested_samples_for_same_analyte_and_matrix_only":
        raise SamplingExecutionError("planned totals cannot replace analyte/matrix-specific valid-tested denominators")

    limits = record["interpretation_limits"]
    if not isinstance(limits, list) or len(limits) < 5 or any(
        not isinstance(item, str) or len(item.strip()) < 30 for item in limits
    ):
        raise SamplingExecutionError("at least five explicit interpretation limits are required")
    privacy = record["privacy"]
    expected_privacy = {
        "respondent_data_included", "personal_data_included",
        "business_identifiers_included", "raw_sample_records_included",
    }
    if not isinstance(privacy, Mapping) or set(privacy) != expected_privacy:
        raise SamplingExecutionError("privacy has missing or unapproved fields")
    if any(type(privacy[field]) is not bool or privacy[field] for field in expected_privacy):
        raise SamplingExecutionError("public sample-execution metadata must exclude private and raw records")


def assess_sampling_execution(record: Mapping[str, Any]) -> dict[str, Any]:
    """Classify only the strongest execution stage actually present in the record."""
    validate_sampling_execution_record(record)
    counts = [
        group["execution"][field]
        for group in record["planned_groups"]
        for field in _COUNT_FIELDS
    ]
    if all(value is None for value in counts):
        status = "plan_only_no_execution_evidence"
    elif any(group["execution"]["reported_count"] is not None for group in record["planned_groups"]):
        status = "results_reported"
    elif any(group["execution"]["tested_count"] is not None for group in record["planned_groups"]):
        status = "testing_reported"
    elif any(group["execution"]["collected_count"] is not None for group in record["planned_groups"]):
        status = "collection_reported"
    else:
        status = "execution_partially_reported"
    return {
        "status": status,
        "reported_total_planned_count": record["reported_total_planned_count"],
        "execution_counts_present": not all(value is None for value in counts),
        "prevalence_denominator_available": False,
        "legal_compliance_determined": False,
    }


def calculate_noncompliance_percentage(
    *,
    numerator: int,
    denominator: int,
    denominator_basis: str,
    matrix: str,
    analyte: str,
    evidence_ref: str,
    source_sha256: str,
) -> dict[str, Any]:
    """Calculate a descriptive sample share only from same-analyte/matrix valid tests."""
    if denominator_basis != "valid_tested_samples_for_same_analyte_and_matrix":
        raise SamplingExecutionError("denominator must be valid tested samples for the same analyte and matrix")
    if not isinstance(matrix, str) or matrix not in _MATRICES:
        raise SamplingExecutionError("unsupported water matrix")
    if not isinstance(analyte, str) or not analyte.strip() or len(analyte) > 120:
        raise SamplingExecutionError("analyte must be bounded non-empty text")
    if not isinstance(evidence_ref, str) or not _OPAQUE.fullmatch(evidence_ref):
        raise SamplingExecutionError("an opaque denominator evidence_ref is required")
    if not isinstance(source_sha256, str) or not _SHA256.fullmatch(source_sha256):
        raise SamplingExecutionError("a 64-character source_sha256 is required")
    if type(numerator) is not int or type(denominator) is not int:
        raise SamplingExecutionError("numerator and denominator must be integers")
    if denominator <= 0 or numerator < 0 or numerator > denominator:
        raise SamplingExecutionError("sample numerator/denominator are outside valid bounds")
    return {
        "matrix": matrix,
        "analyte": analyte,
        "noncompliant_samples": numerator,
        "valid_tested_samples": denominator,
        "percentage": round(100.0 * numerator / denominator, 4),
        "evidence_ref": evidence_ref,
        "source_sha256": source_sha256,
        "interpretation": "descriptive_sample_share_only_not_a_legal_compliance_determination",
    }
