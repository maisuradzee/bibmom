from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from noema_core.chemical_measurement import (
    ChemicalMeasurementError,
    classify_chemical_measurement,
    measurement_series_comparability,
    validate_chemical_measurement,
)

ROOT = Path(__file__).resolve().parents[1]


def measurement(**changes):
    record = {
        "schema_version": 1,
        "measurement_id": "m-result-0001",
        "supply_ref": "opaque-supply-001",
        "sample_ref": "opaque-sample-001",
        "sampled_at": "2026-11-28T10:00:00+04:00",
        "matrix": "drinking_water",
        "measurement_domain": "chemical_concentration",
        "analyte_code": "nitrate_as_no3",
        "reported_value": 0.2,
        "unit": "mg/L",
        "qualifier": "quantified",
        "reporting_limit_value": 0.01,
        "reporting_limit_kind": "MDL",
        "method_id": "method-ic-001",
        "method_version": "2025-01",
        "laboratory_ref": "opaque-lab-001",
        "qa_qc_status": "passed",
        "source_record_ref": "opaque-source-001",
    }
    record.update(changes)
    return record


class ChemicalMeasurementTests(unittest.TestCase):
    def test_quantified_chemical_result_is_only_a_measurement_not_a_safety_verdict(self):
        result = classify_chemical_measurement(measurement())
        self.assertEqual(result["evidence_state"], "QUANTIFIED_QA_PASSED")
        self.assertTrue(result["exact_numeric_value_eligible"])
        self.assertFalse(result["potability_decision_permitted"])
        self.assertFalse(result["legal_compliance_decision_permitted"])
        self.assertFalse(result["automated_public_alert_permitted"])

    def test_left_censored_result_keeps_null_and_never_becomes_zero(self):
        result = classify_chemical_measurement(
            measurement(qualifier="less_than", reported_value=None)
        )
        self.assertEqual(result["evidence_state"], "LEFT_CENSORED_BELOW_REPORTING_LIMIT")
        self.assertIsNone(result["reported_value"])
        self.assertFalse(result["exact_numeric_value_eligible"])

    def test_right_censored_result_is_preserved(self):
        result = classify_chemical_measurement(
            measurement(qualifier="greater_than", reported_value=None)
        )
        self.assertEqual(result["evidence_state"], "RIGHT_CENSORED_ABOVE_REPORTING_LIMIT")
        self.assertIsNone(result["reported_value"])

    def test_substituting_zero_for_a_less_than_result_is_rejected(self):
        record = measurement(qualifier="less_than", reported_value=0)
        with self.assertRaisesRegex(ChemicalMeasurementError, "must preserve reported_value as null"):
            validate_chemical_measurement(record)

    def test_estimated_result_is_not_treated_as_exact(self):
        result = classify_chemical_measurement(
            measurement(qualifier="estimated", reported_value=0.008)
        )
        self.assertEqual(result["evidence_state"], "ESTIMATED_VALUE_REQUIRES_METHOD_REVIEW")
        self.assertFalse(result["exact_numeric_value_eligible"])
        self.assertFalse(result["trend_comparison_eligible"])

    def test_quantified_value_below_declared_reporting_limit_is_rejected(self):
        with self.assertRaisesRegex(ChemicalMeasurementError, "below its declared reporting limit"):
            validate_chemical_measurement(measurement(reported_value=0.005))

    def test_failed_or_missing_qa_qc_is_held(self):
        for qa in ("failed", "not_recorded"):
            result = classify_chemical_measurement(measurement(qa_qc_status=qa))
            self.assertEqual(result["evidence_state"], "QUALITY_HOLD")
            self.assertFalse(result["exact_numeric_value_eligible"])

    def test_boolean_nan_and_infinity_are_not_numbers(self):
        for value in (True, float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value), self.assertRaises(ChemicalMeasurementError):
                validate_chemical_measurement(measurement(reported_value=value))

    def test_unhashable_matrix_and_extreme_integer_are_rejected_cleanly(self):
        with self.assertRaises(ChemicalMeasurementError):
            validate_chemical_measurement(measurement(matrix=[]))
        with self.assertRaises(ChemicalMeasurementError):
            validate_chemical_measurement(measurement(reported_value=10**10000))

    def test_timezone_is_required(self):
        with self.assertRaisesRegex(ChemicalMeasurementError, "timezone offset"):
            validate_chemical_measurement(measurement(sampled_at="2026-11-28T10:00:00"))

    def test_personal_and_precise_location_fields_are_rejected(self):
        record = measurement()
        record["coordinates"] = [44.8, 41.7]
        with self.assertRaisesRegex(ChemicalMeasurementError, "unapproved fields"):
            validate_chemical_measurement(record)

    def test_microbiological_enumeration_is_outside_this_contract(self):
        with self.assertRaisesRegex(ChemicalMeasurementError, "microbial enumeration"):
            validate_chemical_measurement(
                measurement(measurement_domain="microbial_enumeration")
            )

    def test_series_comparison_requires_matching_units_methods_and_limits(self):
        first = measurement()
        second = measurement(
            measurement_id="m-result-0002",
            sample_ref="opaque-sample-002",
            sampled_at="2026-11-29T10:00:00+04:00",
        )
        self.assertTrue(
            measurement_series_comparability([first, second])["eligible_for_basic_series_comparison"]
        )
        second["unit"] = "ug/L"
        result = measurement_series_comparability([first, second])
        self.assertFalse(result["eligible_for_basic_series_comparison"])
        self.assertIn("inconsistent_unit", result["reasons"])

    def test_changed_reporting_limit_or_method_blocks_basic_series_comparison(self):
        first = measurement()
        second = measurement(
            measurement_id="m-result-0002",
            sample_ref="opaque-sample-002",
            reporting_limit_value=0.02,
        )
        result = measurement_series_comparability([first, second])
        self.assertIn("inconsistent_reporting_limit_value", result["reasons"])
        second["reporting_limit_value"] = 0.01
        second["method_version"] = "2026-01"
        result = measurement_series_comparability([first, second])
        self.assertIn("inconsistent_method_version", result["reasons"])

    def test_censored_series_requires_a_censoring_aware_statistical_method(self):
        first = measurement()
        second = measurement(
            measurement_id="m-result-0002",
            sample_ref="opaque-sample-002",
            qualifier="less_than",
            reported_value=None,
        )
        result = measurement_series_comparability([first, second])
        self.assertFalse(result["eligible_for_basic_series_comparison"])
        self.assertIn(
            "censored_estimated_or_rejected_results_need_a_censoring_aware_statistical_method",
            result["reasons"],
        )

    def test_schema_is_closed_and_accepts_synthetic_quantified_and_censored_records(self):
        schema = json.loads(
            (ROOT / "data/noema-006/chemical-measurement.schema.json").read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        validator.validate(measurement())
        validator.validate(measurement(qualifier="less_than", reported_value=None))
        with self.assertRaises(ValidationError):
            validator.validate(measurement(coordinates=[44.8, 41.7]))


if __name__ == "__main__":
    unittest.main()
