from __future__ import annotations

import copy
import json

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_aquasignal_wisgeorgia_quality_catalogue import (
    SCHEMA, SNAPSHOT, reproduce, validate_snapshot,
)


def test_wisgeorgia_quality_catalogue_snapshot_reproduces():
    result = reproduce()
    assert result["access_status"] == "html_table_visible"
    assert result["reuse_permission_status"] == "not_verified"
    assert result["river_table_period"] == [2004, 2018]
    assert result["groundwater_table_period"] == [2016, 2017]
    assert result["unresolved_reconciliation_count"] == 2
    assert result["raw_rows_published"] is False
    assert result["current_2026_baseline"] is False


def test_snapshot_schema_is_valid():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)


def test_all_rights_reserved_blocks_unverified_reuse():
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    changed = copy.deepcopy(snapshot)
    changed["source"]["reuse_notice"] = "OPEN DATA"
    with pytest.raises(Exception):
        validate_snapshot(changed, schema)


def test_groundwater_nitrate_basis_conflict_cannot_be_silently_resolved():
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    changed = copy.deepcopy(snapshot)
    changed["indicator_crosswalk"]["C11"]["groundwater_nitrate_basis_status"] = "resolved"
    with pytest.raises(Exception):
        validate_snapshot(changed, schema)


def test_raw_observations_or_coordinates_cannot_be_added():
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    changed = copy.deepcopy(snapshot)
    changed["privacy"]["raw_station_rows_included"] = True
    with pytest.raises(Exception):
        validate_snapshot(changed, schema)
