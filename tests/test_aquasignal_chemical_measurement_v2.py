from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from noema_core.chemical_measurement_v2 import (
    ChemicalMeasurementV2Error,
    classify_chemical_measurement_v2,
    measurement_series_comparability_v2,
    validate_chemical_measurement_v2,
)

ROOT = Path(__file__).resolve().parents[1]


def measurement(**changes):
    record = {
        "schema_version": 2,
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
        "reporting_limits": [{"kind": "LT_MDL", "value": 0.005}, {"kind": "LRL", "value": 0.01}],
        "censoring_limit_kind": None,
        "estimated_interval": None,
        "method_id": "method-ic-001",
        "method_version": "2025-01",
        "laboratory_ref": "opaque-lab-001",
        "qa_qc_status": "passed",
        "source_record_ref": "opaque-source-001",
    }
    record.update(changes)
    return record


class ChemicalMeasurementV2Tests(unittest.TestCase):
    def test_estimated_value_between_two_method_limits_is_preserved(self):
        record = measurement(
            qualifier="estimated",
            reported_value=0.007,
            estimated_interval={"lower_limit_kind": "LT_MDL", "upper_limit_kind": "LRL"},
        )
        result = classify_chemical_measurement_v2(record)
        self.assertEqual(result["evidence_state"], "ESTIMATED_BETWEEN_DECLARED_LIMITS_REQUIRES_METHOD_REVIEW")
        self.assertEqual(result["reported_value"], 0.007)
        self.assertEqual(result["reporting_limits"], record["reporting_limits"])
        self.assertFalse(result["exact_numeric_value_eligible"])
        self.assertFalse(result["potability_decision_permitted"])

    def test_estimated_without_interval_is_held_for_method_review(self):
        result = classify_chemical_measurement_v2(measurement(qualifier="estimated"))
        self.assertEqual(result["evidence_state"], "ESTIMATED_VALUE_REQUIRES_METHOD_REVIEW")
        self.assertFalse(result["trend_comparison_eligible"])

    def test_estimated_interval_must_reference_two_declared_distinct_limits(self):
        bad = measurement(
            qualifier="estimated", reported_value=0.007,
            estimated_interval={"lower_limit_kind": "LT_MDL", "upper_limit_kind": "PQL"},
        )
        with self.assertRaisesRegex(ChemicalMeasurementV2Error, "reference two distinct declared limits"):
            validate_chemical_measurement_v2(bad)

    def test_estimated_interval_requires_ordered_limits_and_value_inside_half_open_interval(self):
        record = measurement(
            qualifier="estimated", reported_value=0.01,
            estimated_interval={"lower_limit_kind": "LT_MDL", "upper_limit_kind": "LRL"},
        )
        with self.assertRaisesRegex(ChemicalMeasurementV2Error, r"within \[lower_limit, upper_limit\)"):
            validate_chemical_measurement_v2(record)
        record["reported_value"] = 0.007
        record["reporting_limits"] = [{"kind":"LT_MDL","value":0.02},{"kind":"LRL","value":0.01}]
        with self.assertRaisesRegex(ChemicalMeasurementV2Error, "lower limit must be below upper limit"):
            validate_chemical_measurement_v2(record)

    def test_unhashable_estimated_limit_references_fail_with_domain_error(self):
        record = measurement(
            qualifier="estimated", reported_value=0.007,
            estimated_interval={"lower_limit_kind": [], "upper_limit_kind": "LRL"},
        )
        with self.assertRaisesRegex(ChemicalMeasurementV2Error, "limit kinds must be strings"):
            validate_chemical_measurement_v2(record)

    def test_left_and_right_censoring_reference_the_specific_limit(self):
        for qualifier in ("less_than", "greater_than"):
            record = measurement(qualifier=qualifier, reported_value=None, censoring_limit_kind="LRL")
            result = classify_chemical_measurement_v2(record)
            self.assertIsNone(result["reported_value"])
            self.assertEqual(result["censoring_limit_kind"], "LRL")
        record = measurement(qualifier="less_than", reported_value=None, censoring_limit_kind="PQL")
        with self.assertRaisesRegex(ChemicalMeasurementV2Error, "reference a declared reporting limit"):
            validate_chemical_measurement_v2(record)

    def test_censored_result_cannot_be_substituted_with_zero(self):
        with self.assertRaisesRegex(ChemicalMeasurementV2Error, "preserve reported_value as null"):
            validate_chemical_measurement_v2(measurement(qualifier="less_than", reported_value=0, censoring_limit_kind="LRL"))

    def test_duplicate_limit_kinds_are_rejected_even_if_values_differ(self):
        record = measurement(reporting_limits=[{"kind":"LRL","value":0.01},{"kind":"LRL","value":0.02}])
        with self.assertRaisesRegex(ChemicalMeasurementV2Error, "duplicate reporting limit kind"):
            validate_chemical_measurement_v2(record)

    def test_rejected_result_cannot_carry_value_or_qualifier(self):
        validate_chemical_measurement_v2(measurement(qualifier="rejected", reported_value=None, reporting_limits=[], censoring_limit_kind=None))
        with self.assertRaises(ChemicalMeasurementV2Error):
            validate_chemical_measurement_v2(measurement(qualifier="rejected", reported_value=0.1))

    def test_boolean_nonfinite_and_overflow_numbers_are_rejected(self):
        cases = (True, float("nan"), float("inf"), float("-inf"), 10**10000)
        for index, value in enumerate(cases):
            with self.subTest(case=index), self.assertRaises(ChemicalMeasurementV2Error):
                validate_chemical_measurement_v2(measurement(reported_value=value))

    def test_unapproved_personal_and_precise_location_fields_are_rejected(self):
        for field, value in (("owner_name","Synthetic Person"),("coordinates",[44.8,41.7]),("cadastre_id","123")):
            record=measurement()
            record[field]=value
            with self.subTest(field=field), self.assertRaisesRegex(ChemicalMeasurementV2Error,"unapproved fields"):
                validate_chemical_measurement_v2(record)

    def test_microbiological_enumeration_is_outside_the_contract(self):
        with self.assertRaisesRegex(ChemicalMeasurementV2Error,"chemical concentrations only"):
            validate_chemical_measurement_v2(measurement(measurement_domain="microbial_enumeration"))

    def test_comparability_compares_the_complete_limit_set(self):
        first=measurement()
        second=measurement(measurement_id="m-result-0002",sample_ref="opaque-sample-002",sampled_at="2026-11-29T10:00:00+04:00")
        self.assertTrue(measurement_series_comparability_v2([first,second])["eligible_for_basic_series_comparison"])
        second["reporting_limits"]=[{"kind":"LT_MDL","value":0.005},{"kind":"LRL","value":0.02}]
        result=measurement_series_comparability_v2([first,second])
        self.assertFalse(result["eligible_for_basic_series_comparison"])
        self.assertIn("inconsistent_reporting_limits",result["reasons"])

    def test_censored_or_estimated_series_is_not_basic_comparable(self):
        first=measurement()
        second=measurement(measurement_id="m-result-0002",sample_ref="opaque-sample-002",qualifier="estimated",reported_value=0.007,estimated_interval={"lower_limit_kind":"LT_MDL","upper_limit_kind":"LRL"})
        result=measurement_series_comparability_v2([first,second])
        self.assertFalse(result["eligible_for_basic_series_comparison"])
        self.assertIn("censored_estimated_or_rejected_results_need_a_censoring_aware_method",result["reasons"])

    def test_schema_is_closed_and_accepts_multi_limit_estimated_record(self):
        schema=json.loads((ROOT/"data/noema-006/chemical-measurement-v2.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema,format_checker=FormatChecker())
        record=measurement(qualifier="estimated",reported_value=0.007,estimated_interval={"lower_limit_kind":"LT_MDL","upper_limit_kind":"LRL"})
        validator.validate(record)
        with self.assertRaises(ValidationError):
            validator.validate(measurement(extra_field="not allowed"))


if __name__ == "__main__":
    unittest.main()
