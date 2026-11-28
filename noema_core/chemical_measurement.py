"""Fail-closed representation of censored quantitative chemical measurements.

This module preserves laboratory qualifiers and reporting limits. It does not
interpret microbial presence/absence or enumeration results, calculate trends,
or decide potability, legal compliance, or public alerts.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from math import isfinite
import re
from typing import Any


class ChemicalMeasurementError(ValueError):
    """Raised when a chemical measurement record is incomplete or unsafe."""


_REQUIRED = {
    "schema_version", "measurement_id", "supply_ref", "sample_ref",
    "sampled_at", "matrix", "measurement_domain", "analyte_code",
    "reported_value", "unit", "qualifier", "reporting_limit_value",
    "reporting_limit_kind", "method_id", "method_version",
    "laboratory_ref", "qa_qc_status", "source_record_ref",
}
_OPAQUE = re.compile(r"^opaque-[A-Za-z0-9_-]{3,56}$")
_MEASUREMENT = re.compile(r"^m-[A-Za-z0-9_-]{7,56}$")
_CODE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{1,63}$")
_MATRICES = {"drinking_water", "raw_groundwater", "surface_water", "marine_water"}
_LIMIT_KINDS = {"MDL", "LT_MDL", "LRL", "PQL", "LOQ", "QL"}
_QUALIFIERS = {"quantified", "estimated", "less_than", "greater_than", "rejected"}
_QA = {"passed", "failed", "not_recorded"}


def _text(value: Any, field: str, pattern: re.Pattern[str] | None = None, maximum: int = 128) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ChemicalMeasurementError(f"{field} must be a bounded non-empty string")
    value = value.strip()
    if pattern is not None and not pattern.fullmatch(value):
        raise ChemicalMeasurementError(f"{field} has an invalid opaque identifier or code")
    return value


def _finite_number(value: Any, field: str, *, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ChemicalMeasurementError(f"{field} must be a finite number")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ChemicalMeasurementError(f"{field} must be finite") from exc
    if not isfinite(number) or (positive and number <= 0):
        raise ChemicalMeasurementError(f"{field} must be finite and {'positive' if positive else 'valid'}")
    return number


def _timestamp(value: Any) -> datetime:
    if not isinstance(value, str) or "T" not in value:
        raise ChemicalMeasurementError("sampled_at must be an ISO-8601 timestamp with a timezone")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ChemicalMeasurementError("sampled_at must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ChemicalMeasurementError("sampled_at must include a timezone offset")
    return parsed


def validate_chemical_measurement(record: Mapping[str, Any]) -> None:
    """Validate one quantitative chemical result without imputing censored values."""
    if not isinstance(record, Mapping):
        raise ChemicalMeasurementError("record must be an object")
    missing = _REQUIRED - set(record)
    extra = set(record) - _REQUIRED
    if missing:
        raise ChemicalMeasurementError(f"record is missing fields: {sorted(missing)}")
    if extra:
        raise ChemicalMeasurementError(f"record contains unapproved fields: {sorted(extra)}")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise ChemicalMeasurementError("schema_version must be integer 1")

    _text(record["measurement_id"], "measurement_id", _MEASUREMENT)
    for field in ("supply_ref", "sample_ref", "laboratory_ref", "source_record_ref"):
        _text(record[field], field, _OPAQUE)
    _timestamp(record["sampled_at"])

    if not isinstance(record["matrix"], str) or record["matrix"] not in _MATRICES:
        raise ChemicalMeasurementError("matrix is unsupported")
    if record["measurement_domain"] != "chemical_concentration":
        raise ChemicalMeasurementError(
            "this contract is only for quantitative chemical concentrations; microbial enumeration and presence/absence need separate methods"
        )
    _text(record["analyte_code"], "analyte_code", _CODE, 64)
    _text(record["unit"], "unit", maximum=64)
    _text(record["method_id"], "method_id", _CODE, 64)
    _text(record["method_version"], "method_version", maximum=64)

    qualifier = record["qualifier"]
    if not isinstance(qualifier, str) or qualifier not in _QUALIFIERS:
        raise ChemicalMeasurementError("qualifier is unsupported")
    qa = record["qa_qc_status"]
    if not isinstance(qa, str) or qa not in _QA:
        raise ChemicalMeasurementError("qa_qc_status is unsupported")

    value = record["reported_value"]
    limit = record["reporting_limit_value"]
    limit_kind = record["reporting_limit_kind"]

    if qualifier == "rejected":
        if value is not None or limit is not None or limit_kind is not None:
            raise ChemicalMeasurementError("rejected results must not carry a usable value or reporting limit")
        return

    _finite_number(limit, "reporting_limit_value", positive=True)
    if not isinstance(limit_kind, str) or limit_kind not in _LIMIT_KINDS:
        raise ChemicalMeasurementError("reporting_limit_kind must identify the laboratory's limit type")

    if qualifier in {"less_than", "greater_than"}:
        if value is not None:
            raise ChemicalMeasurementError(
                "censored results must preserve reported_value as null; do not substitute zero or a fraction of the limit"
            )
        return

    measured = _finite_number(value, "reported_value")
    if measured < 0:
        raise ChemicalMeasurementError("chemical concentration cannot be negative")
    if qualifier == "quantified" and measured < float(limit):
        raise ChemicalMeasurementError(
            "quantified value is below its declared reporting limit; use the source laboratory qualifier"
        )


def classify_chemical_measurement(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return a conservative evidence state; never produce a safety/compliance verdict."""
    validate_chemical_measurement(record)
    qualifier = record["qualifier"]
    qa = record["qa_qc_status"]

    if qa != "passed":
        state = "QUALITY_HOLD"
    elif qualifier == "rejected":
        state = "REJECTED_RESULT"
    elif qualifier == "less_than":
        state = "LEFT_CENSORED_BELOW_REPORTING_LIMIT"
    elif qualifier == "greater_than":
        state = "RIGHT_CENSORED_ABOVE_REPORTING_LIMIT"
    elif qualifier == "estimated":
        state = "ESTIMATED_VALUE_REQUIRES_METHOD_REVIEW"
    else:
        state = "QUANTIFIED_QA_PASSED"

    exact_value_eligible = qa == "passed" and qualifier == "quantified"
    return {
        "measurement_id": record["measurement_id"],
        "supply_ref": record["supply_ref"],
        "evidence_state": state,
        "reported_value": record["reported_value"],
        "reported_unit": record["unit"],
        "reporting_limit_value": record["reporting_limit_value"],
        "reporting_limit_kind": record["reporting_limit_kind"],
        "exact_numeric_value_eligible": exact_value_eligible,
        "trend_comparison_eligible": exact_value_eligible,
        "potability_decision_permitted": False,
        "legal_compliance_decision_permitted": False,
        "automated_public_alert_permitted": False,
    }


def measurement_series_comparability(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Check metadata comparability only; this is not a trend test or risk assessment."""
    if not isinstance(records, Sequence) or isinstance(records, (str, bytes)) or len(records) < 2:
        raise ChemicalMeasurementError("at least two measurement records are required")
    for record in records:
        validate_chemical_measurement(record)

    reasons: set[str] = set()
    if any(record["qa_qc_status"] != "passed" for record in records):
        reasons.add("all_measurements_must_pass_qa_qc")
    if any(record["qualifier"] != "quantified" for record in records):
        reasons.add("censored_estimated_or_rejected_results_need_a_censoring_aware_statistical_method")

    comparison_fields = (
        "supply_ref", "matrix", "analyte_code", "unit", "method_id",
        "method_version", "laboratory_ref", "reporting_limit_kind",
        "reporting_limit_value",
    )
    for field in comparison_fields:
        values = {record[field] for record in records}
        if len(values) != 1:
            reasons.add(f"inconsistent_{field}")

    sample_refs = [record["sample_ref"] for record in records]
    if len(set(sample_refs)) != len(sample_refs):
        reasons.add("duplicate_sample_ref")

    return {
        "eligible_for_basic_series_comparison": not reasons,
        "reasons": sorted(reasons),
        "interpretation": (
            "Metadata comparability only. A true trend analysis still needs a pre-specified statistical method, "
            "sampling design, temporal coverage, uncertainty and censoring treatment."
        ),
    }
