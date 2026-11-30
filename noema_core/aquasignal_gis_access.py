from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any
from urllib.parse import urlsplit


AuthorizationVerifier = Callable[[Mapping[str, Any]], bool]


def _is_public_https_reference(value: Any) -> bool:
    """Validate URL shape only; this never authenticates its issuer or contents."""
    if not isinstance(value, str) or len(value) > 2048:
        return False
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme == "https"
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
            and not any(ord(char) < 0x20 or char.isspace() for char in value)
        )
    except ValueError:
        return False


def classify_catalogue_access(
    record: Mapping[str, Any],
    *,
    authorization_verifier: AuthorizationVerifier | None = None,
) -> str:
    """Classify evidence without treating a URL or caller flags as authorization.

    The verifier is an explicit trusted boundary supplied by the integrating
    application. This module does not authenticate a regulator, validate a
    signature, establish a data licence, or retrieve a payload. With no
    verifier, ingestion remains blocked even when all metadata flags are true.
    """
    metadata_complete = (
        record.get("payload_retrieved") is True
        and record.get("data_dictionary_verified") is True
        and record.get("reuse_terms_verified") is True
        and _is_public_https_reference(record.get("authorized_access_reference"))
    )
    if not metadata_complete:
        if (
            record.get("sharing_type") == "public"
            and record.get("price") == "free"
            and record.get("payload_retrieved") is False
        ):
            return "public_catalog_metadata_only"
        if record.get("payload_retrieved") is True:
            return "payload_received_but_schema_or_reuse_unverified"
        return "access_unverified"

    if authorization_verifier is None:
        return "authorization_review_required"
    try:
        verified = authorization_verifier(record) is True
    except Exception:
        verified = False
    return "ingestion_eligible" if verified else "authorization_not_verified"


def ingestion_eligible(
    record: Mapping[str, Any],
    *,
    authorization_verifier: AuthorizationVerifier | None = None,
) -> bool:
    """Return true only after an explicit trusted verifier accepts the evidence."""
    return (
        classify_catalogue_access(
            record, authorization_verifier=authorization_verifier
        )
        == "ingestion_eligible"
    )
