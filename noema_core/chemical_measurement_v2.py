"""Version-2 chemical measurement contract with multiple method-specific limits.

This is a metadata and validation layer only. It does not fit a censored-data
estimator, establish method equivalence, or decide potability/compliance.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from math import isfinite
import re
from typing import Any


class ChemicalMeasurementV2Error(ValueError):
    """Raised when a v2 chemical measurement is ambiguous or invalid."""


_REQUIRED = {
    "schema_version", "measurement_id", "supply_ref", "sample_ref", "sampled_at",
    "matrix", "measurement_domain", "analyte_code", "reported_value", "unit",
    "qualifier", "reporting_limits", "censoring_limit_kind", "estimated_interval",
    "method_id", "method_version", "laboratory_ref", "qa_qc_status",
    "source_record_ref",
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
        raise ChemicalMeasurementV2Error(f"{field} must be a bounded non-empty string")
    value = value.strip()
    if pattern is not None and not pattern.fullmatch(value):
        raise ChemicalMeasurementV2Error(f"{field} has an invalid identifier or code")
    return value


def _number(value: Any, field: str, *, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ChemicalMeasurementV2Error(f"{field} must be a finite number")
    try:
        result = float(value)
    except OverflowError as exc:
        raise ChemicalMeasurementV2Error(f"{field} must be finite") from exc
    if not isfinite(result) or (positive and result <= 0):
        raise ChemicalMeasurementV2Error(f"{field} must be finite and {'positive' if positive else 'valid'}")
    return result


def _timestamp(value: Any) -> None:
    if not isinstance(value, str) or "T" not in value:
        raise ChemicalMeasurementV2Error("sampled_at must be a timezone-aware ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ChemicalMeasurementV2Error("sampled_at must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ChemicalMeasurementV2Error("sampled_at must include a timezone offset")


def validate_chemical_measurement_v2(record: Mapping[str, Any]) -> None:
    """Validate one chemical result while retaining every declared reporting limit."""
    if not isinstance(record, Mapping):
        raise ChemicalMeasurementV2Error("record must be an object")
    missing, extra = _REQUIRED - set(record), set(record) - _REQUIRED
    if missing:
        raise ChemicalMeasurementV2Error(f"record is missing fields: {sorted(missing)}")
    if extra:
        raise ChemicalMeasurementV2Error(f"record contains unapproved fields: {sorted(extra)}")
    if type(record["schema_version"]) is not int or record["schema_version"] != 2:
        raise ChemicalMeasurementV2Error("schema_version must be integer 2")

    _text(record["measurement_id"], "measurement_id", _MEASUREMENT)
    for field in ("supply_ref", "sample_ref", "laboratory_ref", "source_record_ref"):
        _text(record[field], field, _OPAQUE)
    _timestamp(record["sampled_at"])
    if not isinstance(record["matrix"], str) or record["matrix"] not in _MATRICES:
        raise ChemicalMeasurementV2Error("matrix is unsupported")
    if record["measurement_domain"] != "chemical_concentration":
        raise ChemicalMeasurementV2Error("v2 supports quantitative chemical concentrations only")
    _text(record["analyte_code"], "analyte_code", _CODE, 64)
    _text(record["unit"], "unit", maximum=64)
    _text(record["method_id"], "method_id", _CODE, 64)
    _text(record["method_version"], "method_version", maximum=64)

    qualifier, qa = record["qualifier"], record["qa_qc_status"]
    if not isinstance(qualifier, str) or qualifier not in _QUALIFIERS:
        raise ChemicalMeasurementV2Error("qualifier is unsupported")
    if not isinstance(qa, str) or qa not in _QA:
        raise ChemicalMeasurementV2Error("qa_qc_status is unsupported")

    raw_limits = record["reporting_limits"]
    if not isinstance(raw_limits, list) or len(raw_limits) > 6:
        raise ChemicalMeasurementV2Error("reporting_limits must be an array with at most six entries")
    limits: dict[str, float] = {}
    for index, raw in enumerate(raw_limits):
        if not isinstance(raw, Mapping) or set(raw) != {"kind", "value"}:
            raise ChemicalMeasurementV2Error(f"reporting_limits[{index}] must contain only kind and value")
        kind = raw["kind"]
        if not isinstance(kind, str) or kind not in _LIMIT_KINDS:
            raise ChemicalMeasurementV2Error(f"reporting_limits[{index}].kind is unsupported")
        if kind in limits:
            raise ChemicalMeasurementV2Error(f"duplicate reporting limit kind: {kind}")
        limits[kind] = _number(raw["value"], f"reporting_limits[{index}].value", positive=True)

    value = record["reported_value"]
    censoring_kind = record["censoring_limit_kind"]
    interval = record["estimated_interval"]

    if qualifier == "rejected":
        if value is not None or censoring_kind is not None or interval is not None:
            raise ChemicalMeasurementV2Error("rejected results cannot carry a usable value or qualifier interval")
        return

    if not limits:
        raise ChemicalMeasurementV2Error("non-rejected results require at least one reporting limit")

    if qualifier in {"less_than", "greater_than"}:
        if value is not None:
            raise ChemicalMeasurementV2Error("censored results must preserve reported_value as null; never substitute zero or a fraction of a limit")
        if not isinstance(censoring_kind, str) or censoring_kind not in limits:
            raise ChemicalMeasurementV2Error("censoring_limit_kind must reference a declared reporting limit")
        if interval is not None:
            raise ChemicalMeasurementV2Error("censored results cannot carry an estimated_interval")
        return

    if censoring_kind is not None:
        raise ChemicalMeasurementV2Error("censoring_limit_kind is only valid for less_than or greater_than results")
    measured = _number(value, "reported_value")
    if measured < 0:
        raise ChemicalMeasurementV2Error("chemical concentration cannot be negative")

    if qualifier == "quantified":
        if interval is not None:
            raise ChemicalMeasurementV2Error("quantified results cannot carry an estimated_interval")
        return

    if interval is None:
        return  # estimated, but the method-specific interval has not been supplied
    if not isinstance(interval, Mapping) or set(interval) != {"lower_limit_kind", "upper_limit_kind"}:
        raise ChemicalMeasurementV2Error("estimated_interval must contain only lower_limit_kind and upper_limit_kind")
    lower_kind, upper_kind = interval["lower_limit_kind"], interval["upper_limit_kind"]
    if not isinstance(lower_kind, str) or not isinstance(upper_kind, str):
        raise ChemicalMeasurementV2Error("estimated_interval limit kinds must be strings")
    if lower_kind not in limits or upper_kind not in limits or lower_kind == upper_kind:
        raise ChemicalMeasurementV2Error("estimated_interval must reference two distinct declared limits")
    lower, upper = limits[lower_kind], limits[upper_kind]
    if lower >= upper:
        raise ChemicalMeasurementV2Error("estimated_interval lower limit must be below upper limit")
    if not (lower <= measured < upper):
        raise ChemicalMeasurementV2Error("estimated value must be within [lower_limit, upper_limit)")


def classify_chemical_measurement_v2(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return a conservative evidence state; never emit a safety or compliance verdict."""
    validate_chemical_measurement_v2(record)
    qualifier, qa = record["qualifier"], record["qa_qc_status"]
    if qa != "passed":
        state = "QUALITY_HOLD"
    elif qualifier == "rejected":
        state = "REJECTED_RESULT"
    elif qualifier == "less_than":
        state = "LEFT_CENSORED_BELOW_DECLARED_LIMIT"
    elif qualifier == "greater_than":
        state = "RIGHT_CENSORED_ABOVE_DECLARED_LIMIT"
    elif qualifier == "estimated" and record["estimated_interval"] is not None:
        state = "ESTIMATED_BETWEEN_DECLARED_LIMITS_REQUIRES_METHOD_REVIEW"
    elif qualifier == "estimated":
        state = "ESTIMATED_VALUE_REQUIRES_METHOD_REVIEW"
    else:
        state = "QUANTIFIED_QA_PASSED"
    exact = qa == "passed" and qualifier == "quantified"
    return {
        "measurement_id": record["measurement_id"],
        "supply_ref": record["supply_ref"],
        "evidence_state": state,
        "reported_value": record["reported_value"],
        "reported_unit": record["unit"],
        "reporting_limits": [dict(item) for item in record["reporting_limits"]],
        "censoring_limit_kind": record["censoring_limit_kind"],
        "estimated_interval": record["estimated_interval"],
        "exact_numeric_value_eligible": exact,
        "trend_comparison_eligible": exact,
        "potability_decision_permitted": False,
        "legal_compliance_decision_permitted": False,
        "automated_public_alert_permitted": False,
    }


def measurement_series_comparability_v2(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Check metadata compatibility only; this is not a trend test or method-equivalence proof."""
    if not isinstance(records, Sequence) or isinstance(records, (str, bytes)) or len(records) < 2:
        raise ChemicalMeasurementV2Error("at least two measurement records are required")
    for record in records:
        validate_chemical_measurement_v2(record)

    reasons: set[str] = set()
    if any(r["qa_qc_status"] != "passed" for r in records):
        reasons.add("all_measurements_must_pass_qa_qc")
    if any(r["qualifier"] != "quantified" for r in records):
        reasons.add("censored_estimated_or_rejected_results_need_a_censoring_aware_method")

    fields = ("supply_ref", "matrix", "analyte_code", "unit", "method_id", "method_version", "laboratory_ref")
    for field in fields:
        if len({r[field] for r in records}) != 1:
            reasons.add(f"inconsistent_{field}")

    def limit_signature(record: Mapping[str, Any]) -> tuple[tuple[str, float], ...]:
        return tuple(sorted((item["kind"], float(item["value"])) for item in record["reporting_limits"]))

    if len({limit_signature(r) for r in records}) != 1:
        reasons.add("inconsistent_reporting_limits")
    if len({r["sample_ref"] for r in records}) != len(records):
        reasons.add("duplicate_sample_ref")
    return {
        "eligible_for_basic_series_comparison": not reasons,
        "reasons": sorted(reasons),
        "interpretation": (
            "Metadata comparability only. It does not establish analytical method equivalence or a trend. "
            "A trend analysis needs a pre-specified censoring-aware method, sampling design, temporal coverage and uncertainty."
        ),
    }
