"""Conservative freshness gate for the public WiseGeorgia C10 indicator metadata.

This module classifies the published indicator snapshot only. It does not infer
whether newer NEA/WIS datasets exist or whether the underlying monitoring
network continued to operate after the page's displayed data period.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date
from urllib.parse import urlsplit
from typing import Any


class HistoricalIndicatorError(ValueError):
    """Raised when the public indicator snapshot is malformed or unsafe."""


_ROOT = {"schema_version", "record_id", "as_of", "source", "coverage", "methodology", "privacy"}
_SOURCE = {"publisher", "title", "url", "publication_month", "last_updated_month", "related_indicator_listing_date", "related_indicator_listing_date_semantics", "declared_update_frequency", "accessed_at"}
_COVERAGE = {"parameters", "parameter_units", "period_start_year", "period_end_year", "river_count", "monitoring_point_count", "sampling_frequency_note"}
_METHODOLOGY = {"annual_station_aggregation", "basin_country_aggregation", "aggregate_series_selection", "gap_filling", "classification_window", "classification_inclusion_rule"}
_PRIVACY = {"personal_data_included", "precise_site_coordinates_included", "raw_station_rows_included", "restricted_attachment_bytes_included"}
_OPAQUE = re.compile(r"^opaque-[A-Za-z0-9_-]{3,56}$")
_MONTH = re.compile(r"^([0-9]{4})-(0[1-9]|1[0-2])$")


def _date(value: Any, field: str) -> date:
    if not isinstance(value, str):
        raise HistoricalIndicatorError(f"{field} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise HistoricalIndicatorError(f"{field} must be an ISO date string") from exc


def _month(value: Any, field: str) -> tuple[int, int]:
    if not isinstance(value, str):
        raise HistoricalIndicatorError(f"{field} must use YYYY-MM")
    match = _MONTH.fullmatch(value)
    if not match:
        raise HistoricalIndicatorError(f"{field} must use a valid YYYY-MM month")
    return int(match.group(1)), int(match.group(2))


def validate_indicator_snapshot(record: Mapping[str, Any]) -> None:
    """Validate public metadata and reject private/raw observations."""
    if not isinstance(record, Mapping) or set(record) != _ROOT:
        raise HistoricalIndicatorError("record has missing or unapproved fields")
    if type(record["schema_version"]) is not int or record["schema_version"] != 1:
        raise HistoricalIndicatorError("schema_version must be integer 1")
    if not isinstance(record["record_id"], str) or not _OPAQUE.fullmatch(record["record_id"]):
        raise HistoricalIndicatorError("record_id must be an opaque reference")
    as_of = _date(record["as_of"], "as_of")

    source = record["source"]
    if not isinstance(source, Mapping) or set(source) != _SOURCE:
        raise HistoricalIndicatorError("source has missing or unapproved fields")
    for field in ("publisher", "title"):
        if not isinstance(source[field], str) or len(source[field].strip()) < 5:
            raise HistoricalIndicatorError(f"source.{field} must be non-empty bounded text")
    url = source["url"]
    if not isinstance(url, str) or len(url) > 2048:
        raise HistoricalIndicatorError("source.url must be a bounded HTTPS URL")
    try:
        parsed = urlsplit(url)
        _ = parsed.port
    except ValueError as exc:
        raise HistoricalIndicatorError("source.url has an invalid authority") from exc
    if parsed.scheme.lower() != "https" or not parsed.hostname or parsed.username is not None or parsed.password is not None or parsed.fragment:
        raise HistoricalIndicatorError("source.url must be HTTPS without credentials or fragment")
    publication = _month(source["publication_month"], "source.publication_month")
    last_updated = _month(source["last_updated_month"], "source.last_updated_month")
    as_of_month = (as_of.year, as_of.month)
    if publication > last_updated or last_updated > as_of_month:
        raise HistoricalIndicatorError("source month ordering is invalid")
    if source["declared_update_frequency"] != "annual":
        raise HistoricalIndicatorError("declared_update_frequency must preserve the source's annual metadata")
    related_listing_date = _date(source["related_indicator_listing_date"], "source.related_indicator_listing_date")
    if related_listing_date > as_of:
        raise HistoricalIndicatorError("source.related_indicator_listing_date cannot be after as_of")
    if not isinstance(source["related_indicator_listing_date_semantics"], str) or len(source["related_indicator_listing_date_semantics"].strip()) < 30:
        raise HistoricalIndicatorError("related listing date semantics must remain explicitly unclassified")
    accessed_at = _date(source["accessed_at"], "source.accessed_at")
    if accessed_at > as_of:
        raise HistoricalIndicatorError("source.accessed_at cannot be after as_of")

    coverage = record["coverage"]
    if not isinstance(coverage, Mapping) or set(coverage) != _COVERAGE:
        raise HistoricalIndicatorError("coverage has missing or unapproved fields")
    if coverage["parameters"] != ["BOD5", "ammonium"]:
        raise HistoricalIndicatorError("parameters must match the C10 indicator scope")
    units = coverage["parameter_units"]
    if not isinstance(units, Mapping) or set(units) != {"BOD5", "ammonium"}:
        raise HistoricalIndicatorError("parameter_units must define only BOD5 and ammonium")
    if any(not isinstance(v, str) or len(v.strip()) < 5 for v in units.values()):
        raise HistoricalIndicatorError("parameter units must be non-empty")
    period_start_year = coverage["period_start_year"]
    period_end_year = coverage["period_end_year"]
    if type(period_start_year) is not int or type(period_end_year) is not int:
        raise HistoricalIndicatorError("coverage period must preserve source year precision as integers")
    if period_start_year < 1900 or period_start_year > period_end_year or period_end_year >= as_of.year:
        raise HistoricalIndicatorError("this snapshot must describe a completed historical year range")
    if type(coverage["river_count"]) is not int or coverage["river_count"] != 17:
        raise HistoricalIndicatorError("river_count must match the published C10 metadata")
    if type(coverage["monitoring_point_count"]) is not int or coverage["monitoring_point_count"] != 48:
        raise HistoricalIndicatorError("monitoring_point_count must match the published C10 metadata")
    if coverage["sampling_frequency_note"] != "mostly monthly":
        raise HistoricalIndicatorError("sampling_frequency_note must preserve the qualified source wording")

    methodology = record["methodology"]
    if not isinstance(methodology, Mapping) or set(methodology) != _METHODOLOGY:
        raise HistoricalIndicatorError("methodology has missing or unapproved fields")
    for field in _METHODOLOGY - {"classification_window"}:
        if not isinstance(methodology[field], str) or len(methodology[field].strip()) < 20:
            raise HistoricalIndicatorError(f"methodology.{field} must retain a substantive source description")
    if methodology["classification_window"] != "2016-2018":
        raise HistoricalIndicatorError("classification_window must match the published C10 analysis")

    privacy = record["privacy"]
    if not isinstance(privacy, Mapping) or set(privacy) != _PRIVACY:
        raise HistoricalIndicatorError("privacy has missing or unapproved fields")
    if any(type(privacy[key]) is not bool or privacy[key] for key in _PRIVACY):
        raise HistoricalIndicatorError("public snapshot must exclude personal, precise-location, raw and restricted data")


def assess_indicator_freshness(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return page-metadata freshness only; never infer network cessation or water safety."""
    validate_indicator_snapshot(record)
    as_of = _date(record["as_of"], "as_of")
    updated_year, updated_month = _month(record["source"]["last_updated_month"], "source.last_updated_month")
    metadata_age_months = (as_of.year - updated_year) * 12 + as_of.month - updated_month
    interval_exceeded = metadata_age_months > 12
    related_date = _date(record["source"]["related_indicator_listing_date"], "source.related_indicator_listing_date")
    related_date_age_months = (as_of.year - related_date.year) * 12 + as_of.month - related_date.month
    return {
        "data_period_status": "historical_only",
        "page_metadata_status": "explicit_last_update_older_than_declared_annual_interval_with_unlabelled_related_date" if interval_exceeded else "within_declared_annual_interval_with_unlabelled_related_date",
        "page_metadata_ambiguity": True,
        "metadata_age_months": metadata_age_months,
        "unlabelled_related_date_age_months": related_date_age_months,
        "current_operational_baseline_permitted": False,
        "inference_boundary": "This page snapshot does not establish whether newer NEA/WIS datasets exist or whether the underlying monitoring network continued to operate."
    }
