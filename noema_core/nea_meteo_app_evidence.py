"""Deterministic evidence guard for the public NEA meteo.gov.ge app snapshot."""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP


def derive_assessment(snapshot: dict) -> dict:
    global_context = snapshot["global_context"]
    total = global_context["reporting_countries"]
    all_four = global_context["countries_reporting_all_four_pillars"]
    if not isinstance(total, int) or not isinstance(all_four, int) or total <= 0 or not 0 <= all_four <= total:
        raise ValueError("invalid country-count denominator")

    share = (Decimal(all_four) * Decimal(100) / Decimal(total)).quantize(
        Decimal("0.0001"), rounding=ROUND_HALF_UP
    )
    android = snapshot["platform_listings"]["google_play"]
    apple = snapshot["platform_listings"]["apple_app_store"]
    notice = snapshot["agency_privacy_notice"]

    android_types = set(android["declared_data_types"])
    notice_types = set(notice["data_may_be_used"])
    ios_declares_none = apple["developer_privacy_declaration"] == "data_not_collected"
    notice_mentions_processing = bool(notice_types)
    explicitly_named_device_identifiers = {"device_id", "device_identifier", "device_or_other_ids"}
    android_device_id_not_named = (
        "device_or_other_ids" in android_types
        and not bool(explicitly_named_device_identifiers.intersection(notice_types))
    )
    android_encryption_not_specified = (
        android["declared_data_encrypted"] is False
        and notice["encryption_specifics"] == "not_stated"
    )

    return {
        "all_four_pillar_share_percent": float(share),
        "countries_not_reporting_all_four": total - all_four,
        "platform_privacy_disclosure_requires_reconciliation": bool(
            (ios_declares_none and notice_mentions_processing)
            or android_device_id_not_named
            or android_encryption_not_specified
        ),
        "ios_data_not_collected_declaration_differs_from_privacy_notice_data_categories": bool(
            ios_declares_none and notice_mentions_processing
        ),
        "android_device_identifier_category_not_explicit_in_privacy_notice": android_device_id_not_named,
        "android_encryption_declaration_not_specified_in_privacy_notice": android_encryption_not_specified,
        "android_download_band_is_not_population_reach": True,
        "apple_rating_count_is_not_representative_survey": True,
        "accessibility_not_indicated_is_not_proof_of_absence": (
            apple["accessibility_features_status"] == "not_indicated"
        ),
        "end_to_end_warning_effectiveness_measured": False,
        "product_name_relationship": snapshot["app_identity"]["relationship_to_undp_project_names"],
        "mortality_association_not_causal": global_context["association_not_causal"],
    }
