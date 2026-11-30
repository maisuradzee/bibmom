from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def classify_catalogue_access(record: Mapping[str, Any]) -> str:
    """Fail-closed access classification for a catalogue metadata record."""
    verified = (
        record.get("payload_retrieved") is True
        and record.get("data_dictionary_verified") is True
        and record.get("reuse_terms_verified") is True
        and isinstance(record.get("authorized_access_reference"), str)
        and record["authorized_access_reference"].startswith("https://")
    )
    if verified:
        return "ingestion_eligible"
    if (
        record.get("sharing_type") == "public"
        and record.get("price") == "free"
        and record.get("payload_retrieved") is False
    ):
        return "public_catalog_metadata_only"
    if record.get("payload_retrieved") is True:
        return "payload_received_but_schema_or_reuse_unverified"
    return "access_unverified"


def ingestion_eligible(record: Mapping[str, Any]) -> bool:
    """Public/free labels alone never authorise AquaSignal data ingestion."""
    return classify_catalogue_access(record) == "ingestion_eligible"
