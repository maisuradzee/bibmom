"""Validate WHO/UNICEF JMP service-ladder arithmetic without causal inference."""
from __future__ import annotations


def _percent(value: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 100


def _gap(at_least_basic, safely_managed):
    if not _percent(safely_managed):
        raise ValueError("safely-managed value must be an integer percentage")
    if isinstance(at_least_basic, dict):
        if at_least_basic.get("operator") != ">" or not _percent(at_least_basic.get("value")):
            raise ValueError("censored at-least-basic value must use a > integer bound")
        if at_least_basic["value"] < safely_managed:
            raise ValueError("at-least-basic lower bound cannot be below safely managed")
        return {"operator": ">", "value": at_least_basic["value"] - safely_managed}
    if not _percent(at_least_basic):
        raise ValueError("at-least-basic value must be an integer percentage")
    if at_least_basic < safely_managed:
        raise ValueError("at-least-basic coverage cannot be below safely managed coverage")
    return {"operator": "=", "value": at_least_basic - safely_managed}


def summarize_drinking_water_geography(row: dict) -> dict:
    """Return service-ladder gap and minimum component; never estimate people or causes."""
    safe = row["safely_managed"]
    components = row["components"]
    for name, value in components.items():
        if not _percent(value):
            raise ValueError(f"{name} must be an integer percentage")
    if not _percent(safe):
        raise ValueError("safely_managed must be an integer percentage")
    minimum = min(components.values())
    if safe != minimum:
        raise ValueError("safely_managed must equal the minimum published component")
    gap = _gap(row["at_least_basic"], safe)
    binding = sorted(name for name, value in components.items() if value == minimum)
    return {
        "basic_not_safely_managed_gap_pp": gap,
        "minimum_component_value": minimum,
        "binding_components": binding,
    }


def rural_urban_gap(rural: int, urban: int) -> int:
    """Return the source-rounded urban-minus-rural percentage-point gap."""
    if not _percent(rural) or not _percent(urban):
        raise ValueError("rural and urban values must be integer percentages")
    return urban - rural
