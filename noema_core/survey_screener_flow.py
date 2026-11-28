"""Aggregate-only disposition contract for screener-first two-phase surveys.

The model keeps screening and main-interview stages separate. It computes only
an unweighted question-level descriptive fraction among main-interview cases;
it is not an AAPOR RR1-RR6 calculator or a population estimator.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date
from typing import Any


class ScreenerFlowError(ValueError):
    """Raised when two-phase survey dispositions are incomplete or inconsistent."""


_OPAQUE = re.compile(r"^opaque-[A-Za-z0-9_-]{3,56}$")
_MAX_COUNT = 10**12
_REQUIRED_FIELDS = {
    "schema_version", "record_id", "as_of", "survey_ref", "question_ref",
    "instrument_version", "source_snapshot_ref", "sampling_method_declared",
    "denominator_policy", "frame_n", "selected_n", "not_selected_n",
    "selection_status_unknown_n", "screening_invited_n", "screening_completed_n",
    "screening_ineligible_n", "screening_refused_n", "screening_noncontact_n",
    "screening_other_nonresponse_n", "screening_unknown_eligibility_n",
    "eligible_after_screen_n", "ineligible_after_screen_n",
    "eligibility_unknown_after_screen_n", "main_invited_n", "asked_n",
    "not_asked_n", "invitation_status_unknown_n", "valid_response_n",
    "dont_know_n", "refused_n", "item_missing_n", "numerator_n",
}
_SAMPLING_METHODS = {"probability", "non_probability", "census", "unknown"}
_DENOMINATOR_POLICIES = {"all_asked", "valid_responses_only"}


def _count(record: Mapping[str, Any], field: str) -> int:
    value = record[field]
    if type(value) is not int or value < 0 or value > _MAX_COUNT:
        raise ScreenerFlowError(f"{field} must be a non-negative bounded integer")
    return value


def _opaque(value: Any, field: str) -> None:
    if not isinstance(value, str) or not _OPAQUE.fullmatch(value):
        raise ScreenerFlowError(f"{field} must be an opaque reference")


def validate_screener_flow(record: Mapping[str, Any]) -> None:
    """Validate mutually exclusive aggregate dispositions for both survey phases."""
    if not isinstance(record, Mapping) or set(record) != _REQUIRED_FIELDS:
        raise ScreenerFlowError("record has missing or unapproved fields")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise ScreenerFlowError("schema_version must be integer 1")
    for field in ("record_id", "survey_ref", "question_ref", "source_snapshot_ref"):
        _opaque(record[field], field)
    if not isinstance(record["instrument_version"], str) or not record["instrument_version"].strip():
        raise ScreenerFlowError("instrument_version must be non-empty text")
    if not isinstance(record["as_of"], str):
        raise ScreenerFlowError("as_of must be an ISO calendar date")
    try:
        date.fromisoformat(record["as_of"])
    except ValueError as exc:
        raise ScreenerFlowError("as_of must be an ISO calendar date") from exc
    if record["sampling_method_declared"] not in _SAMPLING_METHODS:
        raise ScreenerFlowError("sampling_method_declared is unsupported")
    if record["denominator_policy"] not in _DENOMINATOR_POLICIES:
        raise ScreenerFlowError("denominator_policy is unsupported")

    counts = {field: _count(record, field) for field in _REQUIRED_FIELDS if field.endswith("_n")}
    if counts["selected_n"] + counts["not_selected_n"] + counts["selection_status_unknown_n"] != counts["frame_n"]:
        raise ScreenerFlowError("frame selection dispositions must sum to frame_n")
    if counts["screening_invited_n"] > counts["selected_n"]:
        raise ScreenerFlowError("screening_invited_n cannot exceed selected_n")

    screening_dispositions = (
        counts["screening_completed_n"]
        + counts["screening_ineligible_n"]
        + counts["screening_refused_n"]
        + counts["screening_noncontact_n"]
        + counts["screening_other_nonresponse_n"]
        + counts["screening_unknown_eligibility_n"]
    )
    if screening_dispositions != counts["screening_invited_n"]:
        raise ScreenerFlowError("screening-phase final dispositions must sum to screening_invited_n")

    eligibility_dispositions = (
        counts["eligible_after_screen_n"]
        + counts["ineligible_after_screen_n"]
        + counts["eligibility_unknown_after_screen_n"]
    )
    if eligibility_dispositions != counts["screening_completed_n"]:
        raise ScreenerFlowError("post-screener eligibility dispositions must sum to screening_completed_n")
    if counts["main_invited_n"] > counts["eligible_after_screen_n"]:
        raise ScreenerFlowError("main_invited_n cannot exceed known eligible_after_screen_n")

    main_dispositions = (
        counts["asked_n"] + counts["not_asked_n"] + counts["invitation_status_unknown_n"]
    )
    if main_dispositions != counts["main_invited_n"]:
        raise ScreenerFlowError("main-interview invitation dispositions must sum to main_invited_n")

    item_dispositions = (
        counts["valid_response_n"] + counts["dont_know_n"]
        + counts["refused_n"] + counts["item_missing_n"]
    )
    if item_dispositions != counts["asked_n"]:
        raise ScreenerFlowError("item outcomes must sum to asked_n")
    if counts["numerator_n"] > counts["valid_response_n"]:
        raise ScreenerFlowError("numerator_n cannot exceed valid_response_n")


def evaluate_screener_flow(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return a descriptive question fraction without population or response-rate claims."""
    validate_screener_flow(record)
    asked = record["asked_n"]
    valid = record["valid_response_n"]
    numerator = record["numerator_n"]
    policy = record["denominator_policy"]

    if record["invitation_status_unknown_n"] > 0:
        denominator = None
        fraction = None
        rate_status = "blocked_unknown_invitation_disposition"
    else:
        denominator = asked if policy == "all_asked" else valid
        if denominator == 0:
            fraction = None
            rate_status = "zero_denominator"
        else:
            fraction = numerator / denominator
            rate_status = "descriptive_question_level_fraction"

    return {
        "record_id": record["record_id"],
        "screening_phase": {
            "invited_n": record["screening_invited_n"],
            "completed_n": record["screening_completed_n"],
            "ineligible_n": record["screening_ineligible_n"],
            "refused_n": record["screening_refused_n"],
            "noncontact_n": record["screening_noncontact_n"],
            "other_nonresponse_n": record["screening_other_nonresponse_n"],
            "unknown_eligibility_n": record["screening_unknown_eligibility_n"],
            "eligible_after_screen_n": record["eligible_after_screen_n"],
            "ineligible_after_screen_n": record["ineligible_after_screen_n"],
            "eligibility_unknown_after_screen_n": record["eligibility_unknown_after_screen_n"],
        },
        "main_phase": {
            "invited_n": record["main_invited_n"],
            "asked_n": asked,
            "not_asked_n": record["not_asked_n"],
            "invitation_status_unknown_n": record["invitation_status_unknown_n"],
            "valid_response_n": valid,
            "dont_know_n": record["dont_know_n"],
            "refused_n": record["refused_n"],
            "item_missing_n": record["item_missing_n"],
        },
        "numerator_n": numerator,
        "denominator_n": denominator,
        "denominator_policy": policy,
        "observed_fraction": fraction,
        "rate_status": rate_status,
        "estimand": "unweighted_question_level_fraction_among_main_interview_cases",
        "population_estimate_permitted": False,
        "confidence_interval_permitted": False,
        "aapor_response_rate_calculation_permitted": False,
        "nonresponse_subsampling_supported": False,
        "public_release_permitted": False,
    }
