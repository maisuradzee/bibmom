from __future__ import annotations

from collections.abc import Iterable

FIELD_CLASSIFICATION = {
    "municipality_or_self_governing_city": "location_context",
    "settlement_or_address": "restricted_location",
    "cadastral_code": "restricted_geospatial_identifier",
    "coordinates_utm_wgs84": "restricted_exact_coordinates",
    "owner_name_or_legal_entity": "personal_or_legal_identity",
    "owner_personal_number_or_tax_id": "direct_identifier",
    "owner_phone": "contact_data",
    "owner_email": "contact_data",
    "drilling_start_and_completion_dates": "operational_metadata",
    "driller_name_or_legal_entity": "personal_or_legal_identity",
    "driller_personal_number_or_tax_id": "direct_identifier",
    "driller_legal_and_actual_address": "restricted_location",
    "driller_phone": "contact_data",
    "driller_email": "contact_data",
    "well_depth": "controlled_technical",
    "wellhead_elevation": "restricted_geospatial",
    "casing_construction_and_diameters": "controlled_technical",
    "filter_intervals_and_lengths": "controlled_technical",
    "filter_type_and_dimensions": "controlled_technical",
    "geological_log": "controlled_technical",
    "aquifer_intervals_and_thickness": "controlled_technical",
    "static_and_dynamic_water_levels": "controlled_technical",
    "specific_yield_or_discharge": "controlled_technical",
    "pump_type_and_capacity": "controlled_technical",
    "field_sampling_status_and_results": "controlled_water_quality",
    "laboratory_sampling_status_and_results": "controlled_water_quality",
}

PUBLIC_AGGREGATE_CANDIDATES = frozenset({
    "reporting_year", "municipality_code", "depth_band", "aquifer_unit_class",
    "registered_well_count", "sampling_status_count", "laboratory_result_availability_count",
})


def classify_annex_field(field_id: str) -> str:
    """Return the conservative disclosure class for a Decree 424 or aggregate field."""
    if field_id in PUBLIC_AGGREGATE_CANDIDATES:
        return "aggregate_candidate"
    return FIELD_CLASSIFICATION.get(field_id, "unknown_requires_review")


def public_field_selection_status(field_ids: Iterable[str]) -> str:
    """Never approves release; only distinguishes blocked from reviewable aggregates."""
    fields = tuple(field_ids)
    if not fields:
        return "blocked_empty_selection"
    classes = tuple(classify_annex_field(field_id) for field_id in fields)
    if any(value == "unknown_requires_review" for value in classes):
        return "blocked_unknown_field"
    if any(field_id not in PUBLIC_AGGREGATE_CANDIDATES for field_id in fields):
        return "blocked_non_aggregate_or_restricted_field"
    return "requires_independent_disclosure_review"
