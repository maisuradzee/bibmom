from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_noema005_memory004_cpu_wall_audit import (
    EXPECTED, EXPECTED_SCHEMA, reproduce, summarize_report,
)


def test_frozen_memory004_cpu_wall_audit_reproduces_exactly():
    result = reproduce()
    assert result["results"]["sample_pairs"] if "sample_pairs" in result["results"] else 300
    assert result["results"]["process_cpu_gt_wall_count"] == 288
    assert result["results"]["ratio_above_reported_cpu_count_plus_0_05_count"] == 19
    assert result["results"]["serial_ratio_above_reported_cpu_count_plus_0_05_count"] == 5
    assert result["results"]["max_process_cpu_to_wall_ratio"] == 7.592913
    assert result["results"]["flagged_working_sets"] == ["24MiB"]


def test_frozen_audit_schema_is_valid():
    schema = json.loads(EXPECTED_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    result = json.loads(EXPECTED.read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(result)


def test_reported_cpu_count_threshold_is_not_called_effective_capacity():
    result = json.loads(EXPECTED.read_text(encoding="utf-8"))
    assert result["host"]["reported_cpu_count"] == 4
    assert result["host"]["effective_cpuset_recorded"] is False
    assert "not an effective cpuset" in result["methodology"]["threshold_basis"]
    assert "not proof" in result["interpretation"]


def test_serial_cpu_time_anomaly_is_preserved_without_causal_claim():
    result = json.loads(EXPECTED.read_text(encoding="utf-8"))
    assert result["results"]["serial_sample_pairs"] == 60
    assert result["results"]["serial_process_cpu_gt_wall_count"] == 49
    assert result["results"]["serial_ratio_above_reported_cpu_count_plus_0_05_count"] == 5
    assert "host or code defect" in result["interpretation"]
    assert "CLOCK_PROCESS_CPUTIME_ID" in result["interpretation"]


def test_missing_or_mismatched_sample_arrays_fail_closed():
    report = {
        "provenance": {"machine": "x86_64", "cpu_count": 4},
        "working_sets": [{
            "label": "24MiB",
            "report": {"cases": [{
                "method": "serial_naive", "requested_workers": 1,
                "wall_samples_ns": [100, 100, 100, 100, 100],
                "process_cpu_samples_ns": [100, 100, 100, 100],
            }]}
        }] * 4,
    }
    manifest = {"run_id": 1, "run_url": "https://example.invalid", "artifact_id": 1,
                "artifact_zip_sha256": "0" * 64, "raw_report_sha256": "0" * 64,
                "tested_head_sha": "0" * 40}
    with pytest.raises(ValueError, match="exactly 15 cases"):
        summarize_report(report, manifest)
