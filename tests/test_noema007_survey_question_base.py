from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from noema_core.survey_question_base import (
    SurveyQuestionBaseError,
    compute_survey_question_fraction,
    validate_survey_question_base,
)

ROOT = Path(__file__).resolve().parents[1]


def record(**changes):
    value = {
        "schema_version": 1,
        "survey_ref": "opaque-survey-001",
        "question_ref": "q-warning-001",
        "instrument_version": "warning-pilot-v1",
        "source_snapshot_ref": "opaque-snapshot-001",
        "sampling_method_declared": "probability",
        "denominator_policy": "all_asked",
        "recruitment_frame_n": 240,
        "eligible_n": 200,
        "ineligible_n": 30,
        "eligibility_unknown_n": 10,
        "invited_n": 150,
        "asked_n": 120,
        "not_asked_n": 30,
        "invitation_status_unknown_n": 0,
        "valid_response_n": 90,
        "dont_know_n": 10,
        "refused_n": 5,
        "item_missing_n": 15,
        "numerator_n": 60,
    }
    value.update(changes)
    return value


class SurveyQuestionBaseTests(unittest.TestCase):
    def test_all_asked_denominator_keeps_dk_refused_and_item_missing(self):
        result = compute_survey_question_fraction(record())
        self.assertEqual(result["denominator"], 120)
        self.assertEqual(result["denominator_unit"], "respondents_asked_this_question")
        self.assertEqual(result["rate"], 0.5)
        self.assertEqual(result["question_dispositions"]["dont_know_n"], 10)
        self.assertEqual(result["question_dispositions"]["refused_n"], 5)
        self.assertEqual(result["question_dispositions"]["item_missing_n"], 15)
        self.assertEqual(result["question_dispositions"]["not_asked_n"], 30)

    def test_valid_only_denominator_is_a_different_explicit_estimand(self):
        result = compute_survey_question_fraction(record(denominator_policy="valid_responses_only"))
        self.assertEqual(result["denominator"], 90)
        self.assertEqual(result["denominator_unit"], "valid_substantive_responses")
        self.assertEqual(result["rate"], 0.666667)

    def test_not_asked_is_never_reclassified_as_unwarned_or_negative(self):
        result = compute_survey_question_fraction(record())
        self.assertEqual(result["question_dispositions"]["not_asked_n"], 30)
        self.assertEqual(result["denominator"], 120)
        self.assertNotEqual(result["denominator"], 150)

    def test_unknown_invitation_disposition_blocks_rate(self):
        result = compute_survey_question_fraction(record(
            not_asked_n=20, invitation_status_unknown_n=10
        ))
        self.assertIsNone(result["rate"])
        self.assertEqual(result["rate_status"], "BLOCKED_INCOMPLETE_INVITATION_DISPOSITION")

    def test_frame_dispositions_must_be_exhaustive(self):
        with self.assertRaisesRegex(SurveyQuestionBaseError, "sum to recruitment_frame_n"):
            validate_survey_question_base(record(eligibility_unknown_n=9))

    def test_invitation_and_question_dispositions_must_be_exhaustive(self):
        with self.assertRaisesRegex(SurveyQuestionBaseError, "sum to invited_n"):
            validate_survey_question_base(record(not_asked_n=29))
        with self.assertRaisesRegex(SurveyQuestionBaseError, "sum to asked_n"):
            validate_survey_question_base(record(item_missing_n=14))

    def test_invited_count_cannot_exceed_known_eligible_count(self):
        with self.assertRaisesRegex(SurveyQuestionBaseError, "cannot exceed known eligible_n"):
            validate_survey_question_base(record(invited_n=201, asked_n=120, not_asked_n=81))

    def test_numerator_must_be_a_subset_of_valid_responses(self):
        with self.assertRaisesRegex(SurveyQuestionBaseError, "cannot exceed valid_response_n"):
            validate_survey_question_base(record(numerator_n=91))

    def test_boolean_float_negative_and_oversized_counts_are_rejected(self):
        for index, value in enumerate((True, 1.0, -1, 1_000_000_000_001)):
            with self.subTest(case=index), self.assertRaises(SurveyQuestionBaseError):
                validate_survey_question_base(record(numerator_n=value))

    def test_probability_label_does_not_enable_population_inference(self):
        result = compute_survey_question_fraction(record(sampling_method_declared="probability"))
        self.assertEqual(result["sampling_method_evidence_status"], "caller_declared_not_independently_verified")
        self.assertFalse(result["population_estimate_permitted"])
        self.assertFalse(result["confidence_interval_permitted"])
        self.assertFalse(result["aapor_response_rate_calculation_permitted"])

    def test_zero_denominator_returns_unknown_not_zero(self):
        result = compute_survey_question_fraction(record(
            invited_n=0, asked_n=0, not_asked_n=0,
            valid_response_n=0, dont_know_n=0, refused_n=0,
            item_missing_n=0, numerator_n=0,
        ))
        self.assertIsNone(result["rate"])
        self.assertEqual(result["rate_status"], "NO_DENOMINATOR")

    def test_unknown_fields_and_bad_sampling_labels_are_rejected(self):
        extra = record()
        extra["respondent_name"] = "Synthetic Person"
        with self.assertRaisesRegex(SurveyQuestionBaseError, "unapproved fields"):
            validate_survey_question_base(extra)
        with self.assertRaisesRegex(SurveyQuestionBaseError, "sampling_method_declared"):
            validate_survey_question_base(record(sampling_method_declared="probability_because_trusted"))

    def test_schema_is_closed_and_accepts_synthetic_question_base(self):
        schema=json.loads((ROOT/"data/noema-007/survey-question-base.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema)
        validator.validate(record())
        with self.assertRaises(ValidationError):
            validator.validate(record(extra_field="not allowed"))


if __name__ == "__main__":
    unittest.main()
