"""Question-specific survey denominator contract for NOEMA-007.

This is a descriptive aggregate validator. It is not an AAPOR response-rate
calculator, a weighted estimator, or a population/causal inference engine.
"""
from __future__ import annotations

from collections.abc import Mapping
import re
from typing import Any


class SurveyQuestionBaseError(ValueError):
    """Raised when survey question dispositions or denominators are ambiguous."""


_REQUIRED = {
    "schema_version", "survey_ref", "question_ref", "instrument_version",
    "source_snapshot_ref", "sampling_method_declared", "denominator_policy",
    "recruitment_frame_n", "eligible_n", "ineligible_n", "eligibility_unknown_n",
    "invited_n", "asked_n", "not_asked_n", "invitation_status_unknown_n",
    "valid_response_n", "dont_know_n", "refused_n", "item_missing_n", "numerator_n",
}
_COUNT_FIELDS = (
    "recruitment_frame_n", "eligible_n", "ineligible_n", "eligibility_unknown_n",
    "invited_n", "asked_n", "not_asked_n", "invitation_status_unknown_n",
    "valid_response_n", "dont_know_n", "refused_n", "item_missing_n", "numerator_n",
)
_OPAQUE = re.compile(r"^opaque-[A-Za-z0-9_-]{3,56}$")
_QUESTION = re.compile(r"^q-[A-Za-z0-9_-]{7,56}$")
_SAMPLING_METHODS = {
    "probability", "stratified_probability", "cluster_probability",
    "non_probability", "unknown",
}
_DENOMINATOR_POLICIES = {"all_asked", "valid_responses_only"}
_MAX_COUNT = 1_000_000_000_000


def _count(value: Any, field: str) -> int:
    if type(value) is not int or value < 0 or value > _MAX_COUNT:
        raise SurveyQuestionBaseError(f"{field} must be an integer between 0 and {_MAX_COUNT}")
    return value


def _identifier(value: Any, field: str, pattern: re.Pattern[str]) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise SurveyQuestionBaseError(f"{field} has an invalid opaque identifier")
    return value


def validate_survey_question_base(record: Mapping[str, Any]) -> None:
    """Validate exhaustive, mutually exclusive case and item dispositions."""
    if not isinstance(record, Mapping):
        raise SurveyQuestionBaseError("record must be an object")
    missing, extra = _REQUIRED - set(record), set(record) - _REQUIRED
    if missing:
        raise SurveyQuestionBaseError(f"record is missing fields: {sorted(missing)}")
    if extra:
        raise SurveyQuestionBaseError(f"record contains unapproved fields: {sorted(extra)}")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise SurveyQuestionBaseError("schema_version must be integer 1")

    _identifier(record["survey_ref"], "survey_ref", _OPAQUE)
    _identifier(record["source_snapshot_ref"], "source_snapshot_ref", _OPAQUE)
    _identifier(record["question_ref"], "question_ref", _QUESTION)
    version = record["instrument_version"]
    if not isinstance(version, str) or not version.strip() or len(version) > 64:
        raise SurveyQuestionBaseError("instrument_version must be a bounded non-empty string")

    method = record["sampling_method_declared"]
    if not isinstance(method, str) or method not in _SAMPLING_METHODS:
        raise SurveyQuestionBaseError("sampling_method_declared is unsupported")
    policy = record["denominator_policy"]
    if not isinstance(policy, str) or policy not in _DENOMINATOR_POLICIES:
        raise SurveyQuestionBaseError("denominator_policy is unsupported")

    counts = {field: _count(record[field], field) for field in _COUNT_FIELDS}
    if counts["eligible_n"] + counts["ineligible_n"] + counts["eligibility_unknown_n"] != counts["recruitment_frame_n"]:
        raise SurveyQuestionBaseError("recruitment-frame dispositions must be mutually exclusive and sum to recruitment_frame_n")
    if counts["invited_n"] > counts["eligible_n"]:
        raise SurveyQuestionBaseError("invited_n cannot exceed known eligible_n")
    if counts["asked_n"] + counts["not_asked_n"] + counts["invitation_status_unknown_n"] != counts["invited_n"]:
        raise SurveyQuestionBaseError("invitation/question dispositions must sum to invited_n")
    if counts["valid_response_n"] + counts["dont_know_n"] + counts["refused_n"] + counts["item_missing_n"] != counts["asked_n"]:
        raise SurveyQuestionBaseError("asked-question outcomes must sum to asked_n")
    if counts["numerator_n"] > counts["valid_response_n"]:
        raise SurveyQuestionBaseError("numerator_n cannot exceed valid_response_n")


def compute_survey_question_fraction(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return an explicitly scoped descriptive fraction or a blocked/null result."""
    validate_survey_question_base(record)
    asked = record["asked_n"]
    valid = record["valid_response_n"]
    numerator = record["numerator_n"]
    policy = record["denominator_policy"]
    denominator = asked if policy == "all_asked" else valid
    denominator_unit = "respondents_asked_this_question" if policy == "all_asked" else "valid_substantive_responses"

    if record["invitation_status_unknown_n"] > 0:
        rate, status = None, "BLOCKED_INCOMPLETE_INVITATION_DISPOSITION"
    elif denominator == 0:
        rate, status = None, "NO_DENOMINATOR"
    else:
        rate, status = round(numerator / denominator, 6), "DESCRIPTIVE_UNWEIGHTED_QUESTION_FRACTION"

    return {
        "survey_ref": record["survey_ref"],
        "question_ref": record["question_ref"],
        "instrument_version": record["instrument_version"],
        "metric_type": "question_level_descriptive_fraction",
        "rate_status": status,
        "numerator": numerator,
        "denominator": denominator,
        "denominator_unit": denominator_unit,
        "denominator_policy": policy,
        "rate": rate,
        "question_dispositions": {
            "asked_n": asked,
            "not_asked_n": record["not_asked_n"],
            "invitation_status_unknown_n": record["invitation_status_unknown_n"],
            "valid_response_n": valid,
            "dont_know_n": record["dont_know_n"],
            "refused_n": record["refused_n"],
            "item_missing_n": record["item_missing_n"],
            "eligible_not_invited_n": record["eligible_n"] - record["invited_n"],
            "ineligible_n": record["ineligible_n"],
            "eligibility_unknown_n": record["eligibility_unknown_n"],
        },
        "sampling_method_declared": record["sampling_method_declared"],
        "sampling_method_evidence_status": "caller_declared_not_independently_verified",
        "estimate_type": "unweighted_question_specific_observed_sample_fraction",
        "estimate_scope": "this_question_and_recorded_asked_base_only",
        "weighting_status": "not_supplied",
        "design_variance_status": "not_supplied",
        "population_estimate_permitted": False,
        "confidence_interval_permitted": False,
        "aapor_response_rate_calculation_permitted": False,
        "public_release_permitted": False,
        "interpretation": (
            "This is a question-level descriptive fraction, not an AAPOR case-level response rate. "
            "Not-asked cases are outside the question denominator. Under all_asked, don't-know, refused "
            "and item-missing outcomes remain in the denominator; under valid_responses_only they are excluded. "
            "Unknown invitation/question disposition blocks the rate. No population inference is permitted."
        ),
    }
