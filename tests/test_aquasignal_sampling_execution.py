from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.aquasignal_sampling_execution import (
    SamplingExecutionError,
    assess_sampling_execution,
    calculate_noncompliance_percentage,
    validate_sampling_execution_record,
)

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "data/noema-006/nfa-2026-sampling-execution-snapshot-2026-11-29.json"
SCHEMA = ROOT / "data/noema-006/nfa-2026-sampling-execution-snapshot.schema.json"


def record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


class AquaSignalSamplingExecutionTests(unittest.TestCase):
    def test_frozen_plan_only_snapshot_matches_closed_schema(self):
        value = record()
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(value)
        validate_sampling_execution_record(value)
        assessment = assess_sampling_execution(value)
        self.assertEqual(assessment["status"], "plan_only_no_execution_evidence")
        self.assertFalse(assessment["execution_counts_present"])
        self.assertFalse(assessment["prevalence_denominator_available"])

    def test_750_is_a_plan_total_not_an_actual_denominator(self):
        value = record()
        self.assertEqual(value["reported_total_planned_count"], 750)
        with self.assertRaisesRegex(SamplingExecutionError, "valid tested samples"):
            calculate_noncompliance_percentage(
                numerator=40,
                denominator=750,
                denominator_basis="planned_samples",
                matrix="drinking_water",
                analyte="E. coli",
                evidence_ref="opaque-synthetic-plan-only-001",
                source_sha256="b" * 64,
            )

    def test_valid_analyte_and_matrix_specific_denominator_is_descriptive_only(self):
        result = calculate_noncompliance_percentage(
            numerator=2,
            denominator=10,
            denominator_basis="valid_tested_samples_for_same_analyte_and_matrix",
            matrix="bottled_water",
            analyte="nitrate",
            evidence_ref="opaque-synthetic-result-001",
            source_sha256="a" * 64,
        )
        self.assertEqual(result["percentage"], 20.0)
        self.assertIn("not_a_legal_compliance", result["interpretation"])

    def test_calculation_requires_traceable_evidence_reference_and_digest(self):
        with self.assertRaisesRegex(SamplingExecutionError, "evidence_ref"):
            calculate_noncompliance_percentage(
                numerator=1,
                denominator=10,
                denominator_basis="valid_tested_samples_for_same_analyte_and_matrix",
                matrix="drinking_water",
                analyte="E. coli",
                evidence_ref="bad",
                source_sha256="a" * 64,
            )

    def test_fixed_and_estimated_plan_groups_remain_separate(self):
        groups = record()["planned_groups"]
        self.assertEqual([(item["matrix"], item["planned_count"], item["planned_count_kind"]) for item in groups], [
            ("drinking_water", 550, "fixed"),
            ("bottled_water", 200, "estimate"),
        ])

    def test_downstream_counts_require_a_complete_monotone_chain(self):
        value = record()
        execution = value["planned_groups"][0]["execution"]
        execution.update({
            "status": "reported",
            "collected_count": 100,
            "received_count": 98,
            "valid_count": 97,
            "tested_count": 96,
            "reported_count": 96,
            "evidence_ref": "opaque-nfa-execution-001",
        })
        validate_sampling_execution_record(value)
        execution["tested_count"] = 99
        with self.assertRaisesRegex(SamplingExecutionError, "cannot exceed"):
            validate_sampling_execution_record(value)

    def test_later_stage_without_intermediate_count_is_rejected(self):
        value = record()
        execution = value["planned_groups"][0]["execution"]
        execution.update({
            "status": "reported",
            "collected_count": 100,
            "received_count": 98,
            "valid_count": None,
            "tested_count": 90,
            "evidence_ref": "opaque-nfa-execution-002",
        })
        with self.assertRaisesRegex(SamplingExecutionError, "missing valid_count"):
            validate_sampling_execution_record(value)

    def test_boolean_is_not_accepted_as_a_sample_count(self):
        value = record()
        execution = value["planned_groups"][0]["execution"]
        execution.update({
            "status": "reported",
            "collected_count": True,
            "evidence_ref": "opaque-nfa-execution-003",
        })
        with self.assertRaisesRegex(SamplingExecutionError, "non-negative integer"):
            validate_sampling_execution_record(value)

    def test_not_retrieved_group_cannot_carry_counts(self):
        value = record()
        value["planned_groups"][0]["execution"]["collected_count"] = 1
        with self.assertRaisesRegex(SamplingExecutionError, "not_retrieved execution"):
            validate_sampling_execution_record(value)

    def test_over_collection_is_not_rejected_as_a_plan_violation(self):
        value = record()
        execution = value["planned_groups"][0]["execution"]
        execution.update({
            "status": "reported",
            "collected_count": 560,
            "evidence_ref": "opaque-nfa-execution-004",
        })
        validate_sampling_execution_record(value)

    def test_group_matrix_mismatch_is_rejected(self):
        value = record()
        value["planned_groups"][0]["matrix"] = "bottled_water"
        with self.assertRaisesRegex(SamplingExecutionError, "do not match"):
            validate_sampling_execution_record(value)


if __name__ == "__main__":
    unittest.main()
