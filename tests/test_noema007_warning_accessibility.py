from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

import jsonschema

from noema_core.warning_accessibility import (
    WarningAccessibilityValidationError,
    compute_warning_accessibility_metrics,
    validate_warning_accessibility_record,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-007/warning-accessibility-assessment-synthetic.json"
SCHEMA = ROOT / "data/noema-007/warning-accessibility-assessment.schema.json"


class WarningAccessibilityAssessmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_synthetic_fixture_matches_closed_schema_and_validator(self):
        jsonschema.Draft202012Validator.check_schema(self.schema)
        jsonschema.validate(self.record, self.schema)
        validate_warning_accessibility_record(self.record)

    def test_metrics_keep_receipt_comprehension_and_feasibility_denominators_separate(self):
        result = compute_warning_accessibility_metrics(self.record)
        self.assertEqual(result["evidence_status"], "synthetic_fixture")
        self.assertTrue(self.record["event"]["warning_reference"].startswith("SYNTH-"))
        self.assertEqual(self.record["scope"]["area_code"], "GE-TEST-AREA")
        self.assertFalse(result["pooled_across_cells"])
        self.assertFalse(result["causal_effect_estimated"])
        first = result["cell_metrics"][0]
        self.assertEqual(first["human_receipt"]["denominator"], 90)
        self.assertEqual(first["human_receipt"]["denominator_unit"], "respondents_assessed_for_warning_receipt")
        self.assertEqual(first["message_comprehension"]["denominator"], 70)
        self.assertEqual(first["message_comprehension"]["denominator_unit"], "respondents_assessed_for_comprehension")
        self.assertEqual(first["action_feasibility"]["denominator"], 90)
        self.assertEqual(first["action_feasibility"]["denominator_unit"], "respondents_assessed_for_action_feasibility")

    def test_person_level_or_sensitive_attributes_are_rejected_at_all_levels(self):
        record = copy.deepcopy(self.record)
        record["person_name"] = "not allowed"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "unapproved"):
            validate_warning_accessibility_record(record)
        record = copy.deepcopy(self.record)
        record["cells"][0]["person_name"] = "not allowed"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "cell 0 fields"):
            validate_warning_accessibility_record(record)
        record = copy.deepcopy(self.record)
        record["privacy"]["disability_or_mobility_status_included"] = True
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "must be false"):
            validate_warning_accessibility_record(record)

    def test_small_cells_are_rejected(self):
        record = copy.deepcopy(self.record)
        record["cells"][0]["completed_n"] = 9
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "small-cell suppression"):
            validate_warning_accessibility_record(record)

    def test_small_nonzero_numerators_are_rejected_even_when_cell_size_is_large(self):
        record = copy.deepcopy(self.record)
        record["cells"][0]["comprehension_correct_n"] = 9
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "non-zero count below"):
            validate_warning_accessibility_record(record)

    def test_count_hierarchy_is_enforced(self):
        mutations = [
            ("invited_n", 201, "invited_n cannot exceed frame_n"),
            ("received_n", 91, "received_n cannot exceed receipt_assessed_n"),
            ("comprehension_correct_n", 71, "comprehension_correct_n cannot exceed"),
            ("action_feasible_n", 91, "action_feasible_n cannot exceed"),
        ]
        for field, value, message in mutations:
            record = copy.deepcopy(self.record)
            record["cells"][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(WarningAccessibilityValidationError, message):
                validate_warning_accessibility_record(record)

    def test_duplicate_channel_language_format_presence_context_cells_are_rejected(self):
        record = copy.deepcopy(self.record)
        record["cells"].append(copy.deepcopy(record["cells"][0]))
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "duplicate channel-language-format-presence-context"):
            validate_warning_accessibility_record(record)

    def test_same_channel_language_format_can_be_assessed_in_distinct_presence_contexts(self):
        record = copy.deepcopy(self.record)
        cell = copy.deepcopy(record["cells"][0])
        cell["presence_context"] = "temporary_presence"
        cell["presence_context_source_ref"] = "SYNTH-PRES-009"
        record["cells"].append(cell)
        validate_warning_accessibility_record(record)
        self.assertFalse(compute_warning_accessibility_metrics(record)["pooled_across_cells"])

    def test_presence_context_is_aggregate_and_source_attributed(self):
        result = compute_warning_accessibility_metrics(self.record)
        contexts = {cell["presence_context"] for cell in result["cell_metrics"]}
        self.assertTrue({"usual_resident_presence", "not_assessed", "temporary_presence", "transit_or_service_hub_presence"}.issubset(contexts))
        self.assertTrue(all(cell["presence_context"] != "movement_constraint_accessibility" for cell in result["cell_metrics"]))
        self.assertTrue(all(
            (cell["presence_context_basis"] == "not_assessed" and cell["presence_context_source_ref"].startswith("NOT-"))
            or (cell["presence_context_basis"] == "synthetic" and cell["presence_context_source_ref"].startswith("SYNTH-"))
            for cell in result["cell_metrics"]
        ))

    def test_synthetic_not_assessed_presence_context_is_valid(self):
        record = copy.deepcopy(self.record)
        cell = record["cells"][1]
        cell["presence_context"] = "not_assessed"
        cell["presence_context_basis"] = "not_assessed"
        cell["presence_context_source_ref"] = "NOT-PRES-002"
        validate_warning_accessibility_record(record)
        result = compute_warning_accessibility_metrics(record)
        self.assertEqual(result["cell_metrics"][1]["presence_context"], "not_assessed")

    def test_not_assessed_context_cannot_claim_a_synthetic_or_observed_basis(self):
        for basis, source_ref in (("synthetic", "SYNTH-PRES-002"), ("official_aggregate", "SRC-NEA-002")):
            record = copy.deepcopy(self.record)
            cell = record["cells"][1]
            cell["presence_context"] = "not_assessed"
            cell["presence_context_basis"] = basis
            cell["presence_context_source_ref"] = source_ref
            with self.subTest(basis=basis), self.assertRaisesRegex(WarningAccessibilityValidationError, "not_assessed presence context"):
                validate_warning_accessibility_record(record)

    def test_movement_constraint_is_not_a_presence_context(self):
        record = copy.deepcopy(self.record)
        record["cells"][1]["presence_context"] = "movement_constraint_accessibility"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "presence_context is not supported"):
            validate_warning_accessibility_record(record)

    def test_synthetic_presence_context_cannot_claim_observed_source(self):
        record = copy.deepcopy(self.record)
        record["cells"][0]["presence_context_basis"] = "official_aggregate"
        record["cells"][0]["presence_context_source_ref"] = "SRC-NEA-001"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "synthetic fixture presence context"):
            validate_warning_accessibility_record(record)

    def test_observed_not_assessed_presence_context_is_valid(self):
        record = copy.deepcopy(self.record)
        record["record_type"] = "observed_aggregate"
        record["privacy"]["data_controller_approved"] = True
        record["privacy"]["privacy_reviewer_approved"] = True
        record["privacy"]["approval_date_utc"] = "2026-11-30T08:00:00Z"
        cell = copy.deepcopy(record["cells"][1])
        cell["presence_context"] = "not_assessed"
        cell["presence_context_basis"] = "not_assessed"
        cell["presence_context_source_ref"] = "NOT-PRES-002"
        record["cells"] = [cell]
        validate_warning_accessibility_record(record)
        self.assertEqual(compute_warning_accessibility_metrics(record)["cell_metrics"][0]["presence_context"], "not_assessed")

    def test_observed_presence_context_cannot_use_synthetic_source(self):
        record = copy.deepcopy(self.record)
        record["record_type"] = "observed_aggregate"
        record["privacy"]["data_controller_approved"] = True
        record["privacy"]["privacy_reviewer_approved"] = True
        record["privacy"]["approval_date_utc"] = "2026-11-30T08:00:00Z"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "observed aggregate presence context"):
            validate_warning_accessibility_record(record)

    def test_device_ids_and_raw_device_logs_are_rejected(self):
        for field in ("device_ids_included", "raw_device_logs_included"):
            record = copy.deepcopy(self.record)
            record["privacy"][field] = True
            with self.subTest(field=field), self.assertRaisesRegex(WarningAccessibilityValidationError, "must be false"):
                validate_warning_accessibility_record(record)

    def test_personal_mobility_status_field_is_rejected(self):
        record = copy.deepcopy(self.record)
        record["cells"][0]["mobility_status"] = "displaced"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "unapproved"):
            validate_warning_accessibility_record(record)

    def test_observed_aggregates_require_real_privacy_approvals(self):
        record = copy.deepcopy(self.record)
        record["record_type"] = "observed_aggregate"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "require data-controller"):
            validate_warning_accessibility_record(record)

    def test_synthetic_fixture_cannot_claim_privacy_approval(self):
        record = copy.deepcopy(self.record)
        record["privacy"]["privacy_reviewer_approved"] = True
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "synthetic fixtures cannot claim"):
            validate_warning_accessibility_record(record)

    def test_utc_and_chronological_timestamps_are_required(self):
        record = copy.deepcopy(self.record)
        record["event"]["issued_at_utc"] = "2026-11-25T08:00:00+04:00"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "ending in Z"):
            validate_warning_accessibility_record(record)
        record = copy.deepcopy(self.record)
        record["event"]["action_deadline_utc"] = "2026-11-25T07:00:00Z"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "cannot precede"):
            validate_warning_accessibility_record(record)

    def test_source_url_rejects_credentials(self):
        record = copy.deepcopy(self.record)
        record["event"]["source_url"] = "https://user:password@example.org/warning"
        with self.assertRaisesRegex(WarningAccessibilityValidationError, "without user-info credentials"):
            validate_warning_accessibility_record(record)

    def test_endpoint_delivery_is_not_treated_as_human_receipt(self):
        result = compute_warning_accessibility_metrics(self.record)
        self.assertFalse(result["endpoint_delivery_is_human_receipt"])


if __name__ == "__main__":
    unittest.main()
