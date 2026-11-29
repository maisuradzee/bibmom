"""Deterministic validation for public AquaSignal regulatory milestone snapshots."""
from __future__ import annotations

from datetime import date
from typing import Any

_ALLOWED_STATUSES = {
    "in_force",
    "in_force_scope_limited",
    "due_soon",
    "future_due",
    "overdue_unverified",
}


def validate_regulatory_milestones(record: dict[str, Any], *, as_of: str | date) -> tuple[str, ...]:
    """Return validation errors without inferring legal non-compliance from missing evidence."""
    current = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of
    errors: list[str] = []
    sources = record.get("sources", [])
    source_ids = [source.get("id") for source in sources if isinstance(source, dict)]
    if len(source_ids) != len(set(source_ids)):
        errors.append("source ids must be unique")
    source_id_set = set(source_ids)
    milestones = record.get("milestones", [])
    milestone_ids = [item.get("id") for item in milestones if isinstance(item, dict)]
    if len(milestone_ids) != len(set(milestone_ids)):
        errors.append("milestone ids must be unique")
    for item in milestones:
        if not isinstance(item, dict):
            errors.append("milestone entries must be objects")
            continue
        milestone_id = item.get("id", "<missing-id>")
        status = item.get("status")
        if status not in _ALLOWED_STATUSES:
            errors.append(f"{milestone_id}: unsupported status")
        missing_sources = set(item.get("source_ids", [])) - source_id_set
        if missing_sources:
            errors.append(f"{milestone_id}: unknown source ids {sorted(missing_sources)}")
        deadline_text = item.get("deadline")
        if deadline_text:
            try:
                deadline = date.fromisoformat(deadline_text)
            except ValueError:
                errors.append(f"{milestone_id}: invalid deadline")
                continue
            days = (deadline - current).days
            if status == "due_soon" and not 0 <= days <= 7:
                errors.append(f"{milestone_id}: due_soon must be within 0-7 days")
            elif status == "future_due" and days <= 7:
                errors.append(f"{milestone_id}: future_due must be more than 7 days away")
            elif status == "overdue_unverified" and days >= 0:
                errors.append(f"{milestone_id}: overdue_unverified requires a past deadline")
        if status in {"in_force", "in_force_scope_limited"}:
            effective_text = item.get("effective_from")
            if not effective_text:
                errors.append(f"{milestone_id}: in-force milestone requires effective_from")
            else:
                try:
                    effective = date.fromisoformat(effective_text)
                    if effective > current:
                        errors.append(f"{milestone_id}: effective_from is in the future")
                except ValueError:
                    errors.append(f"{milestone_id}: invalid effective_from")
        if status == "in_force_scope_limited" and not item.get("scope_limitations"):
            errors.append(f"{milestone_id}: scope-limited status requires scope_limitations")
        if milestone_id == "GE-NEW-DRINKING-WELL-REGISTRY":
            if not item.get("privacy_boundary") or not item.get("data_quality_limits"):
                errors.append(f"{milestone_id}: privacy and sampling limits must be explicit")
    return tuple(errors)
