"""Explicit missingness semantics for published monitoring-report cells."""
from __future__ import annotations

import math
from typing import Any


def classify_reported_cell(value: Any) -> str:
    """Distinguish a reported zero from a blank/not-reported cell.

    This classifies the representation supplied by a source; it does not infer
    why a value is missing or whether a reported result is scientifically valid.
    """
    if value is None or (isinstance(value, str) and not value.strip()):
        return "not_reported"
    if isinstance(value, bool):
        raise ValueError("boolean is not a valid numeric reporting cell")
    if isinstance(value, (int, float)):
        if not math.isfinite(value):
            raise ValueError("non-finite numeric reporting cell is invalid")
        return "reported_zero" if value == 0 else "reported_value"
    if isinstance(value, str):
        return "reported_text"
    raise TypeError("reporting cell must be null, text or a finite number")
