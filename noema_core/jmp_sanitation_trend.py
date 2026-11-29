"""Conservative arithmetic for source-rounded JMP country trend tables."""
from __future__ import annotations


def _percentage(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 100


def analyze_series(series: dict) -> dict:
    """Compare two source-reported years without assigning causal attribution."""
    if not isinstance(series, dict):
        raise ValueError("series must be an object")
    if not isinstance(series.get("indicator_code"), str) or not series["indicator_code"].strip():
        raise ValueError("indicator_code is required")
    if series.get("unit") != "percent_of_population":
        raise ValueError("only percent_of_population series are supported")
    years = series.get("years")
    if not isinstance(years, list) or len(years) != 2:
        raise ValueError("exactly two source years are required")
    first, second = years
    if not isinstance(first, dict) or not isinstance(second, dict):
        raise ValueError("each year must be an object")
    for row in (first, second):
        year = row.get("year")
        if not isinstance(year, int) or isinstance(year, bool):
            raise ValueError("year must be an integer")
        if set(row) != {"year", "rural", "urban", "total"}:
            raise ValueError("each year must contain exactly rural, urban and total values")
        for residence in ("rural", "urban", "total"):
            if not _percentage(row[residence]):
                raise ValueError(f"{residence} must be an integer percentage from 0 to 100")
    if first["year"] >= second["year"]:
        raise ValueError("years must be strictly increasing")
    changes = {
        residence: second[residence] - first[residence]
        for residence in ("rural", "urban", "total")
    }
    first_gap = first["urban"] - first["rural"]
    second_gap = second["urban"] - second["rural"]
    reversed_order = (first_gap < 0 < second_gap) or (first_gap > 0 > second_gap)
    reported = series.get("reported_total_change_pp")
    if reported is not None and reported != changes["total"]:
        raise ValueError("reported total change does not match source-rounded arithmetic")
    return {
        "indicator_code": series["indicator_code"],
        "from_year": first["year"],
        "to_year": second["year"],
        "change_pp": changes,
        "urban_minus_rural_pp": {
            str(first["year"]): first_gap,
            str(second["year"]): second_gap,
        },
        "urban_rural_order_reversed": reversed_order,
        "urban_rural_gap_shift_pp": second_gap - first_gap,
        "causal_attribution": "not_established",
    }


def analyze_snapshot(snapshot: dict) -> dict:
    """Analyze all series while preserving the source's own total values."""
    if not isinstance(snapshot, dict) or not isinstance(snapshot.get("series"), list):
        raise ValueError("snapshot must contain a series array")
    results = {}
    for series in snapshot["series"]:
        code = series.get("indicator_code")
        if code in results:
            raise ValueError("duplicate indicator_code")
        results[code] = analyze_series(series)
    return results
