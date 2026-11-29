from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

_SHA1 = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REQUIRED = (
    "source_id",
    "noema_record_blob_sha1",
    "source_url",
    "publication_date",
    "accessed_at",
    "unit_of_analysis",
    "aggregation_level",
    "country_level_derived_rows_available",
    "country_key",
    "country_set_sha256",
    "reference_period_label",
    "hazard_scope",
    "population_frame",
    "denominator_definition",
    "aggregation_method",
    "uncertainty_method",
)


def evaluate_bridge(mhews: Mapping[str, Any], wrp: Mapping[str, Any]) -> dict[str, Any]:
    """Fail-closed metadata gate for a country-capability / survey-action comparison.

    A passing result only authorizes a descriptive country-level association
    candidate. It never authorizes causal or individual-level ecological claims.
    """
    sources = (("mhews", mhews), ("wrp", wrp))
    reasons: list[str] = []

    for _name, source in sources:
        if not isinstance(source, Mapping):
            reasons.append("SOURCE_METADATA_INVALID")
            continue
        nullable_until_country_rows = {"country_key", "country_set_sha256"}
        if any(key not in source or (key not in nullable_until_country_rows and (source[key] is None or source[key] == "")) for key in _REQUIRED):
            reasons.append("SOURCE_METADATA_INCOMPLETE")
        if not _SHA1.fullmatch(str(source.get("noema_record_blob_sha1", ""))):
            reasons.append("SOURCE_RECORD_PROVENANCE_INVALID")
        if not str(source.get("source_url", "")).startswith("https://"):
            reasons.append("SOURCE_URL_NOT_HTTPS")
        if source.get("unit_of_analysis") != "country":
            reasons.append("NON_COUNTRY_ANALYSIS_UNIT")
        if source.get("aggregation_level") != "country_rows":
            reasons.append("AGGREGATION_LEVEL_NOT_COUNTRY_ROWS")
        if source.get("country_level_derived_rows_available") is not True:
            reasons.append("COUNTRY_LEVEL_ROWS_UNAVAILABLE")
        if source.get("country_key") != "ISO3":
            reasons.append("COUNTRY_KEY_UNVERIFIED")
        if not _SHA256.fullmatch(str(source.get("country_set_sha256") or "")):
            reasons.append("COUNTRY_SET_FINGERPRINT_UNVERIFIED")
        for key, reason in (
            ("reference_period_label", "REFERENCE_PERIOD_MISSING"),
            ("hazard_scope", "HAZARD_SCOPE_MISSING"),
            ("population_frame", "POPULATION_FRAME_MISSING"),
            ("denominator_definition", "DENOMINATOR_MISSING"),
            ("aggregation_method", "AGGREGATION_METHOD_MISSING"),
            ("uncertainty_method", "UNCERTAINTY_METHOD_MISSING"),
        ):
            if not str(source.get(key, "")).strip():
                reasons.append(reason)

    if isinstance(mhews, Mapping) and isinstance(wrp, Mapping):
        if mhews.get("unit_of_analysis") != wrp.get("unit_of_analysis"):
            reasons.append("UNIT_OF_ANALYSIS_MISMATCH")
        if mhews.get("aggregation_level") != wrp.get("aggregation_level"):
            reasons.append("AGGREGATION_LEVEL_MISMATCH")
        if mhews.get("country_key") != wrp.get("country_key"):
            reasons.append("COUNTRY_KEY_MISMATCH")
        if mhews.get("country_set_sha256") != wrp.get("country_set_sha256"):
            reasons.append("COUNTRY_SET_MISMATCH")
        if mhews.get("reference_period_label") != wrp.get("reference_period_label"):
            reasons.append("REFERENCE_PERIOD_MISMATCH")
        if mhews.get("hazard_scope") != wrp.get("hazard_scope"):
            reasons.append("HAZARD_SCOPE_MISMATCH")

    # Preserve deterministic order while removing duplicate reason codes.
    reason_codes = list(dict.fromkeys(reasons))
    population_frames_differ = (
        isinstance(mhews, Mapping)
        and isinstance(wrp, Mapping)
        and mhews.get("population_frame") != wrp.get("population_frame")
    )
    allowed = not reason_codes
    return {
        "status": "descriptive_country_level_candidate" if allowed else "blocked_noncomparable",
        "join_allowed": allowed,
        "causal_claim_allowed": False,
        "ecological_inference_allowed": False,
        "claim_ceiling": "DESCRIPTIVE_ASSOCIATION_ONLY" if allowed else "NO_CROSS_SOURCE_ASSOCIATION",
        "population_frames_differ": population_frames_differ,
        "reason_codes": reason_codes,
    }
