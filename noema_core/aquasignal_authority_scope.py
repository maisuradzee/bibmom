"""Fail-closed routing contract for distinct Georgian water-data authorities.

This module checks statutory role alignment only. It does not decide disclosure,
authorize access, establish reuse rights, or replace legal review.
"""
from __future__ import annotations

from typing import Any


_EXPECTED_AUTHORITY = {
    "state_water_resource_monitoring": "NEA",
    "drinking_water_quality_state_control": "NFA",
}


def evaluate_authority_scope(purpose: str, authority: str) -> dict[str, Any]:
    """Check whether a request is directed to the authority named in the law.

    A role match is deliberately not an access decision. Every outcome keeps
    data release blocked until access, privacy, confidentiality and reuse terms
    are separately reviewed.
    """
    expected = _EXPECTED_AUTHORITY.get(purpose)
    if expected is None:
        status = "legal_scope_review_required"
    elif authority != expected:
        status = "authority_scope_mismatch"
    else:
        status = "statutory_role_match"

    return {
        "status": status,
        "expected_authority": expected,
        "data_release_authorized": False,
        "access_and_reuse_review_required": True,
    }
