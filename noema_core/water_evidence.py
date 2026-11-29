from __future__ import annotations

from collections.abc import Mapping
from math import isfinite
from numbers import Real
from typing import Any


_ALLOWED_CLAIMS = {
    "perceived_risk": {"perceived_safety_concern"},
    "experienced_harm": {"self_reported_experienced_harm"},
    "experiential_water_insecurity": {"household_water_insecurity"},
    "laboratory_measurement": {"measured_analyte_concentration"},
    "regulatory_compliance": {"parameter_specific_compliance_assessment"},
    "service_access": {"service_access_reliability"},
}

_REQUIRED_CONTEXT = {
    "perceived_risk": {
        "source_id", "survey_question_id", "survey_wave", "population",
        "weighting", "denominator", "reference_period",
    },
    "experienced_harm": {
        "source_id", "survey_question_id", "survey_wave", "population",
        "weighting", "denominator", "reference_period", "response_code_definition",
    },
    "experiential_water_insecurity": {
        "source_id", "instrument_id", "instrument_version", "population",
        "sample_size", "study_site", "reference_period", "scoring_rule",
    },
    "laboratory_measurement": {
        "source_id", "analyte", "water_matrix", "unit", "analytical_method_id",
        "sampling_frame_id", "period_start", "period_end", "detection_limit_status",
        "sample_count",
    },
    "regulatory_compliance": {
        "source_id", "standard_id", "standard_version", "analyte", "limit_value",
        "limit_unit", "comparison_operator", "water_matrix", "analytical_method_id",
        "sampling_frame_id", "period_start", "period_end", "numerator", "denominator",
    },
    "service_access": {
        "source_id", "supply_type_scope", "geography_level", "period_start",
        "period_end", "denominator",
    },
}


def _present(value: Any) -> bool:
    return value is not None and not (isinstance(value, str) and not value.strip())


def _positive_number(value: Any, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{field} must be a finite positive number")
    if not isfinite(float(value)) or float(value) <= 0:
        raise ValueError(f"{field} must be a finite positive number")


def validate_water_evidence_claim(
    evidence_class: str,
    claim_type: str,
    context: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate that a water-evidence class can support the requested claim.

    This is a claim-scope guard, not a scientific validation of the underlying
    source and not a potability decision. No class in this contract can issue
    an overall potability verdict.
    """
    if not isinstance(evidence_class, str) or evidence_class not in _ALLOWED_CLAIMS:
        raise ValueError("unsupported water evidence class")
    if not isinstance(claim_type, str):
        raise ValueError("claim_type must be a string")
    if claim_type == "potability_verdict":
        raise ValueError("overall potability verdict requires an authorised assessment")
    if claim_type not in _ALLOWED_CLAIMS[evidence_class]:
        raise ValueError(f"{evidence_class} cannot support claim {claim_type}")

    values = {} if context is None else context
    if not isinstance(values, Mapping):
        raise ValueError("context must be a mapping")
    missing = sorted(
        field for field in _REQUIRED_CONTEXT[evidence_class]
        if field not in values or not _present(values[field])
    )
    if missing:
        raise ValueError("missing required context: " + ", ".join(missing))

    if evidence_class in {"perceived_risk", "experienced_harm"}:
        _positive_number(values["denominator"], "denominator")
    elif evidence_class == "experiential_water_insecurity":
        _positive_number(values["sample_size"], "sample_size")
    elif evidence_class == "service_access":
        _positive_number(values["denominator"], "denominator")
    elif evidence_class == "laboratory_measurement":
        sample_count = values["sample_count"]
        if isinstance(sample_count, bool) or not isinstance(sample_count, int) or sample_count < 1:
            raise ValueError("sample_count must be a positive integer")
    elif evidence_class == "regulatory_compliance":
        numerator = values["numerator"]
        denominator = values["denominator"]
        if isinstance(numerator, bool) or not isinstance(numerator, int) or numerator < 0:
            raise ValueError("numerator must be a non-negative integer")
        if isinstance(denominator, bool) or not isinstance(denominator, int) or denominator <= 0:
            raise ValueError("denominator must be a positive integer")
        if numerator > denominator:
            raise ValueError("numerator cannot exceed denominator")
        limit_value = values["limit_value"]
        if isinstance(limit_value, bool) or not isinstance(limit_value, Real):
            raise ValueError("limit_value must be a finite non-negative number")
        if not isfinite(float(limit_value)) or float(limit_value) < 0:
            raise ValueError("limit_value must be a finite non-negative number")
        if not isinstance(values["limit_unit"], str) or not values["limit_unit"].strip():
            raise ValueError("limit_unit must be a non-empty string")
        operator = values["comparison_operator"]
        if not isinstance(operator, str) or operator not in {"<", "<=", ">", ">=", "="}:
            raise ValueError("unsupported comparison_operator")

    return {
        "evidence_class": evidence_class,
        "claim_type": claim_type,
        "validated": True,
        "potability_verdict": False,
    }
