from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.warning_channel_scope import (
    WarningChannelScopeError,
    classify_112_service_for_warning_metrics,
    validate_112_emergency_contact_record,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-007/georgia-112-emergency-contact-scope-2026-11-30.json"
SCHEMA = ROOT / "data/noema-007/georgia-112-emergency-contact-scope-2026-11-30.schema.json"
FROZEN = ROOT / "data/noema-007/georgia-112-emergency-contact-scope-derived-2026-11-30.json"
FROZEN_SCHEMA = ROOT / "data/noema-007/georgia-112-emergency-contact-scope-derived.schema.json"


class Georgia112EmergencyContactScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
        cls.frozen_schema = json.loads(FROZEN_SCHEMA.read_text(encoding="utf-8"))

    def test_source_snapshot_and_frozen_result_match_closed_schemas(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.record)
        Draft202012Validator.check_schema(self.frozen_schema)
        Draft202012Validator(self.frozen_schema, format_checker=FormatChecker()).validate(self.frozen)
        validate_112_emergency_contact_record(self.record)

    def test_emergency_contact_is_never_counted_as_mass_warning_or_human_receipt(self):
        result = classify_112_service_for_warning_metrics(self.record)
        self.assertEqual(result, self.frozen)
        self.assertEqual(result["classification"], "user_initiated_emergency_contact")
        self.assertFalse(result["can_count_as_mass_warning_delivery"])
        self.assertFalse(result["can_count_as_human_warning_receipt"])
        self.assertTrue(result["requires_pre_registration"])

    def test_mass_warning_reclassification_is_rejected(self):
        candidate = copy.deepcopy(self.record)
        candidate["service"]["supports_mass_warning"] = True
        with self.assertRaisesRegex(WarningChannelScopeError, "cannot be reclassified as mass warning"):
            validate_112_emergency_contact_record(candidate)

    def test_direction_cannot_be_reversed_into_authority_to_public_delivery(self):
        candidate = copy.deepcopy(self.record)
        candidate["service"]["direction"] = "authority_to_affected_public"
        with self.assertRaisesRegex(WarningChannelScopeError, "user-initiated and inbound"):
            validate_112_emergency_contact_record(candidate)

    def test_missing_pre_registration_requirement_is_rejected(self):
        candidate = copy.deepcopy(self.record)
        candidate["service"]["pre_registration_required"] = False
        with self.assertRaisesRegex(WarningChannelScopeError, "requires prior registration"):
            validate_112_emergency_contact_record(candidate)

    def test_downloads_are_not_warning_or_action_outcomes(self):
        metrics = self.record["app"]["download_metrics"]
        self.assertEqual(metrics["downloads_during_report_year"], 13907)
        self.assertEqual(metrics["cumulative_downloads_lower_bound"], 88500)
        self.assertEqual(metrics["cumulative_relation"], "greater_than")
        self.assertIn("not_unique_active_users_warning_receipts_comprehension_or_action_outcomes", metrics["interpretation"])

    def test_gps_location_sharing_remains_conditional_on_activation(self):
        gps = self.record["app"]["gps_location_sharing"]
        self.assertTrue(gps["conditional_on_gps_activation"])
        self.assertTrue(gps["initiator_may_share_coordinates_during_conversation"])

    def test_unapproved_personal_fields_are_rejected(self):
        candidate = copy.deepcopy(self.record)
        candidate["service"]["phone_number"] = "not allowed"
        with self.assertRaisesRegex(WarningChannelScopeError, "closed contract"):
            validate_112_emergency_contact_record(candidate)


if __name__ == "__main__":
    unittest.main()
