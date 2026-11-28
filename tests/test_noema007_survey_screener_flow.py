from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.survey_screener_flow import (
    ScreenerFlowError,
    evaluate_screener_flow,
    validate_screener_flow,
)

ROOT = Path(__file__).resolve().parents[1]
RECORD_PATH = ROOT / "data/noema-007/survey-screener-flow-synthetic-2026-11-28.json"
SCHEMA_PATH = ROOT / "data/noema-007/survey-screener-flow.schema.json"


def record():
    return json.loads(RECORD_PATH.read_text(encoding="utf-8"))


class ScreenerFirstFlowTests(unittest.TestCase):
    def test_frozen_synthetic_record_matches_closed_schema(self):
        value = record()
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(value)
        validate_screener_flow(value)

    def test_all_asked_and_valid_response_denominators_are_distinct(self):
        value = record()
        result = evaluate_screener_flow(value)
        self.assertEqual(result["denominator_n"], 70)
        self.assertAlmostEqual(result["observed_fraction"], 0.5)

        value["denominator_policy"] = "valid_responses_only"
        result = evaluate_screener_flow(value)
        self.assertEqual(result["denominator_n"], 50)
        self.assertAlmostEqual(result["observed_fraction"], 0.7)

    def test_screening_and_main_phases_remain_separate(self):
        result = evaluate_screener_flow(record())
        self.assertEqual(result["screening_phase"]["invited_n"], 150)
        self.assertEqual(result["screening_phase"]["unknown_eligibility_n"], 5)
        self.assertEqual(result["main_phase"]["invited_n"], 80)
        self.assertEqual(result["main_phase"]["asked_n"], 70)

    def test_unknown_screening_eligibility_is_not_imputed_as_eligible(self):
        value = record()
        self.assertEqual(value["eligibility_unknown_after_screen_n"], 5)
        self.assertEqual(value["main_invited_n"], 80)
        self.assertLessEqual(value["main_invited_n"], value["eligible_after_screen_n"])
        self.assertFalse(evaluate_screener_flow(value)["population_estimate_permitted"])

    def test_frame_selection_dispositions_must_be_exhaustive(self):
        value = record()
        value["not_selected_n"] -= 1
        with self.assertRaisesRegex(ScreenerFlowError, "sum to frame_n"):
            validate_screener_flow(value)

    def test_screening_dispositions_must_be_exhaustive(self):
        value = record()
        value["screening_noncontact_n"] -= 1
        with self.assertRaisesRegex(ScreenerFlowError, "screening-phase"):
            validate_screener_flow(value)

    def test_post_screener_eligibility_dispositions_must_be_exhaustive(self):
        value = record()
        value["eligibility_unknown_after_screen_n"] -= 1
        with self.assertRaisesRegex(ScreenerFlowError, "post-screener"):
            validate_screener_flow(value)

    def test_main_invitation_dispositions_must_be_exhaustive(self):
        value = record()
        value["not_asked_n"] -= 1
        with self.assertRaisesRegex(ScreenerFlowError, "main-interview"):
            validate_screener_flow(value)

    def test_main_invitation_cannot_exceed_known_eligible_cases(self):
        value = record()
        value["main_invited_n"] = 95
        value["asked_n"] = 70
        value["not_asked_n"] = 25
        with self.assertRaisesRegex(ScreenerFlowError, "known eligible"):
            validate_screener_flow(value)

    def test_item_outcomes_must_sum_to_asked(self):
        value = record()
        value["item_missing_n"] += 1
        with self.assertRaisesRegex(ScreenerFlowError, "item outcomes"):
            validate_screener_flow(value)

    def test_unknown_main_invitation_status_blocks_fraction(self):
        value = record()
        value["invitation_status_unknown_n"] = 5
        value["not_asked_n"] = 5
        result = evaluate_screener_flow(value)
        self.assertIsNone(result["observed_fraction"])
        self.assertIsNone(result["denominator_n"])
        self.assertEqual(result["rate_status"], "blocked_unknown_invitation_disposition")

    def test_zero_denominator_returns_null(self):
        value = record()
        value.update({
            "main_invited_n": 0, "asked_n": 0, "not_asked_n": 0,
            "invitation_status_unknown_n": 0, "valid_response_n": 0,
            "dont_know_n": 0, "refused_n": 0, "item_missing_n": 0,
            "numerator_n": 0,
        })
        result = evaluate_screener_flow(value)
        self.assertIsNone(result["observed_fraction"])
        self.assertEqual(result["rate_status"], "zero_denominator")

    def test_bool_float_negative_and_oversized_counts_are_rejected(self):
        for bad in (True, 1.0, -1, 10**12 + 1):
            with self.subTest(value=bad):
                value = record()
                value["asked_n"] = bad
                with self.assertRaises(ScreenerFlowError):
                    validate_screener_flow(value)

    def test_numerator_cannot_exceed_valid_responses(self):
        value = record()
        value["numerator_n"] = value["valid_response_n"] + 1
        with self.assertRaisesRegex(ScreenerFlowError, "numerator_n"):
            validate_screener_flow(value)

    def test_extra_fields_are_rejected(self):
        value = record()
        value["respondent_email"] = "not allowed"
        with self.assertRaisesRegex(ScreenerFlowError, "unapproved fields"):
            validate_screener_flow(value)

    def test_non_population_and_non_release_boundaries_are_fixed(self):
        result = evaluate_screener_flow(record())
        self.assertFalse(result["population_estimate_permitted"])
        self.assertFalse(result["confidence_interval_permitted"])
        self.assertFalse(result["aapor_response_rate_calculation_permitted"])
        self.assertFalse(result["nonresponse_subsampling_supported"])
        self.assertFalse(result["public_release_permitted"])


if __name__ == "__main__":
    unittest.main()
