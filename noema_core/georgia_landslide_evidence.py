"""Evidence crosswalk for Georgia landslide monitoring and warning-to-action claims."""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from datetime import date
from typing import Any
from urllib.parse import urlsplit


class GeorgiaLandslideEvidenceError(ValueError):
    """Raised when a public landslide-evidence record is ambiguous or unsafe."""


_SOURCE_FIELDS = {
    "source_id", "title", "publisher", "publication_date", "source_type",
    "url", "accessed_at", "note",
}
_OBSERVATION_FIELDS = {
    "observation_id", "source_id", "metric", "value", "unit",
    "geographic_scope", "reference_period", "definition", "evidence_stage",
}
_ROOT_FIELDS = {
    "schema_version", "record_id", "study_id", "as_of", "sources",
    "observations", "observed_stages", "interpretation_limits", "privacy",
}
_ALLOWED_SOURCE_TYPES = {
    "primary_agency_page", "primary_implementer_page", "peer_reviewed_review",
}
_ALLOWED_UNITS = {
    "hydrometeorological_station", "mixed_observation_station",
    "landslide_body", "landslide_prone_location", "information_platform",
}
_ALLOWED_STAGES = {
    "monitoring_installed", "telemetry_integrated", "target_only",
    "platform_deployed", "warning_dissemination_capability",
    "forecast_or_threshold", "warning_issued", "delivery_verified",
    "human_receipt_verified", "protective_action_verified", "impact_evaluated",
    "data_sharing_protocol_agreed", "public_data_access_confirmed",
}
_COMPARE_FIELDS = ("metric", "unit", "geographic_scope", "reference_period", "definition")
_CLAIM_REQUIREMENTS = {
    "monitoring_assets_reported": {"monitoring_installed"},
    "server_integrated_monitoring": {"monitoring_installed", "telemetry_integrated"},
    "warning_dissemination_capability": {"warning_dissemination_capability"},
    "operational_warning": {
        "monitoring_installed", "warning_dissemination_capability",
        "forecast_or_threshold", "warning_issued", "delivery_verified",
    },
    "human_protective_action": {
        "monitoring_installed", "warning_dissemination_capability",
        "forecast_or_threshold", "warning_issued", "delivery_verified",
        "human_receipt_verified", "protective_action_verified",
    },
    "impact_reduction": {
        "monitoring_installed", "warning_dissemination_capability",
        "forecast_or_threshold", "warning_issued", "delivery_verified",
        "human_receipt_verified", "protective_action_verified", "impact_evaluated",
    },
    "public_risk_data_access": {
        "platform_deployed", "data_sharing_protocol_agreed", "public_data_access_confirmed",
    },
}
_ID = re.compile(r"^[a-z0-9_]{3,64}$")


def _https_url(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value or len(value) > 2048:
        raise GeorgiaLandslideEvidenceError(f"{field} must be a bounded HTTPS URL")
    try:
        parsed = urlsplit(value)
        _ = parsed.port
    except ValueError as exc:
        raise GeorgiaLandslideEvidenceError(f"{field} is malformed") from exc
    if (
        parsed.scheme.lower() != "https" or not parsed.hostname
        or parsed.username is not None or parsed.password is not None
        or parsed.query or parsed.fragment
    ):
        raise GeorgiaLandslideEvidenceError(f"{field} must be HTTPS without credentials, query or fragment")


def _iso_date(value: Any, field: str) -> date:
    if not isinstance(value, str):
        raise GeorgiaLandslideEvidenceError(f"{field} must be an ISO date")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise GeorgiaLandslideEvidenceError(f"{field} must be an ISO date") from exc
    if parsed.isoformat() != value:
        raise GeorgiaLandslideEvidenceError(f"{field} must use canonical YYYY-MM-DD")
    return parsed


def validate_georgia_landslide_evidence_record(record: Mapping[str, Any]) -> None:
    """Validate the source crosswalk and its public-data boundary."""
    if not isinstance(record, Mapping) or set(record) != _ROOT_FIELDS:
        raise GeorgiaLandslideEvidenceError("record has missing or unapproved fields")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise GeorgiaLandslideEvidenceError("schema_version must be integer 1")
    if record["record_id"] != "NOEMA-007-GEORGIA-LANDSLIDE-EVIDENCE-2026-11-29":
        raise GeorgiaLandslideEvidenceError("record_id is not the approved snapshot")
    if record["study_id"] != "NOEMA-2026-007":
        raise GeorgiaLandslideEvidenceError("study_id must identify NOEMA-2026-007")
    as_of = _iso_date(record["as_of"], "as_of")

    sources = record["sources"]
    if not isinstance(sources, list) or len(sources) < 3:
        raise GeorgiaLandslideEvidenceError("at least three source records are required")
    source_ids: set[str] = set()
    for source in sources:
        if not isinstance(source, Mapping) or set(source) != _SOURCE_FIELDS:
            raise GeorgiaLandslideEvidenceError("source has missing or unapproved fields")
        source_id = source["source_id"]
        if not isinstance(source_id, str) or not _ID.fullmatch(source_id) or source_id in source_ids:
            raise GeorgiaLandslideEvidenceError("source_id must be unique bounded lowercase text")
        source_ids.add(source_id)
        for field in ("title", "publisher", "note"):
            if not isinstance(source[field], str) or len(source[field].strip()) < 10:
                raise GeorgiaLandslideEvidenceError(f"source.{field} must be meaningful text")
        if not isinstance(source["source_type"], str) or source["source_type"] not in _ALLOWED_SOURCE_TYPES:
            raise GeorgiaLandslideEvidenceError("source_type is not approved")
        if source["publication_date"] != "undated":
            _iso_date(source["publication_date"], "source.publication_date")
        accessed = _iso_date(source["accessed_at"], "source.accessed_at")
        if accessed > as_of:
            raise GeorgiaLandslideEvidenceError("source access date cannot be after as_of")
        _https_url(source["url"], "source.url")

    observations = record["observations"]
    if not isinstance(observations, list) or len(observations) < 7:
        raise GeorgiaLandslideEvidenceError("at least seven source-linked observations are required")
    observation_ids: set[str] = set()
    observed_stages: set[str] = set()
    for observation in observations:
        if not isinstance(observation, Mapping) or set(observation) != _OBSERVATION_FIELDS:
            raise GeorgiaLandslideEvidenceError("observation has missing or unapproved fields")
        observation_id = observation["observation_id"]
        if not isinstance(observation_id, str) or not _ID.fullmatch(observation_id) or observation_id in observation_ids:
            raise GeorgiaLandslideEvidenceError("observation_id must be unique bounded lowercase text")
        observation_ids.add(observation_id)
        if not isinstance(observation["source_id"], str) or observation["source_id"] not in source_ids:
            raise GeorgiaLandslideEvidenceError("observation references an unknown source_id")
        if not isinstance(observation["metric"], str) or len(observation["metric"].strip()) < 3:
            raise GeorgiaLandslideEvidenceError("metric must be non-empty text")
        value = observation["value"]
        if type(value) is not int or value < 0:
            raise GeorgiaLandslideEvidenceError("observation value must be a non-negative integer")
        if not isinstance(observation["unit"], str) or observation["unit"] not in _ALLOWED_UNITS:
            raise GeorgiaLandslideEvidenceError("observation unit is not approved")
        if observation["geographic_scope"] != "Georgia":
            raise GeorgiaLandslideEvidenceError("geographic_scope must be Georgia")
        if not isinstance(observation["reference_period"], str) or len(observation["reference_period"].strip()) < 5:
            raise GeorgiaLandslideEvidenceError("reference_period must be explicit")
        if not isinstance(observation["definition"], str) or len(observation["definition"].strip()) < 20:
            raise GeorgiaLandslideEvidenceError("definition must explain the reported measure")
        stage = observation["evidence_stage"]
        if not isinstance(stage, str) or stage not in _ALLOWED_STAGES:
            raise GeorgiaLandslideEvidenceError("evidence_stage is not approved")
        observed_stages.add(stage)

    stages = record["observed_stages"]
    if not isinstance(stages, list):
        raise GeorgiaLandslideEvidenceError("observed_stages must be a list")
    if any(not isinstance(stage, str) or stage not in _ALLOWED_STAGES for stage in stages):
        raise GeorgiaLandslideEvidenceError("observed_stages contains an unknown stage")
    if len(stages) != len(set(stages)):
        raise GeorgiaLandslideEvidenceError("observed_stages must be a unique list")
    if set(stages) != observed_stages:
        raise GeorgiaLandslideEvidenceError("observed_stages must exactly match source-linked observations")

    limits = record["interpretation_limits"]
    if not isinstance(limits, list) or len(limits) < 6 or any(
        not isinstance(item, str) or len(item.strip()) < 30 for item in limits
    ):
        raise GeorgiaLandslideEvidenceError("at least six explicit interpretation limits are required")
    privacy = record["privacy"]
    expected_privacy = {
        "personal_data_included", "exact_site_coordinates_included",
        "raw_sensor_telemetry_included", "community_participant_records_included",
    }
    if not isinstance(privacy, Mapping) or set(privacy) != expected_privacy:
        raise GeorgiaLandslideEvidenceError("privacy has missing or unapproved fields")
    if any(type(privacy[field]) is not bool or privacy[field] for field in expected_privacy):
        raise GeorgiaLandslideEvidenceError("public evidence crosswalk must exclude private and raw data")


def compare_observations(left: Mapping[str, Any], right: Mapping[str, Any]) -> dict[str, Any]:
    """Allow count comparison only when metric, unit, scope, period and definition match."""
    if not isinstance(left, Mapping) or not isinstance(right, Mapping):
        raise GeorgiaLandslideEvidenceError("both observations must be mappings")
    reasons: list[str] = []
    for field in _COMPARE_FIELDS:
        left_value = left.get(field)
        right_value = right.get(field)
        if (
            not isinstance(left_value, str) or not left_value.strip()
            or not isinstance(right_value, str) or not right_value.strip()
        ):
            reasons.append(f"{field}:unknown")
        elif left_value != right_value:
            reasons.append(f"{field}:mismatch")
    return {"comparable": not reasons, "reasons": reasons}


def assess_claim(observed_stages: Iterable[str], claim_type: str) -> dict[str, Any]:
    """Return 'not_established' rather than false when required evidence is absent."""
    if not isinstance(claim_type, str) or claim_type not in _CLAIM_REQUIREMENTS:
        raise GeorgiaLandslideEvidenceError("unknown claim_type")
    if isinstance(observed_stages, (str, bytes)) or not isinstance(observed_stages, Iterable):
        raise GeorgiaLandslideEvidenceError("observed_stages must be an iterable of stage names")
    stages: set[str] = set()
    for stage in observed_stages:
        if not isinstance(stage, str) or stage not in _ALLOWED_STAGES:
            raise GeorgiaLandslideEvidenceError("observed_stages contains an unknown stage")
        stages.add(stage)
    missing = sorted(_CLAIM_REQUIREMENTS[claim_type] - stages)
    return {
        "claim_type": claim_type,
        "status": "supported_by_snapshot" if not missing else "not_established_by_snapshot",
        "missing_evidence_stages": missing,
    }
