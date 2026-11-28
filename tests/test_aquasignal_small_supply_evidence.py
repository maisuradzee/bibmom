from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

from noema_core.small_supply_evidence import (
    SmallSupplyEvidenceError,
    classify_small_supply_evidence,
)


def base(kind: str) -> dict:
    return {
        "event_kind": kind,
        "supply_ref": "opaque-supply-001",
        "observed_at": "2026-11-28T10:00:00+04:00",
        "source_url": "https://example.org/public-method",
        "method_id": "WHO-SI-PACKAGE-2024",
    }


class SmallSupplyEvidenceTests(unittest.TestCase):
    def test_sanitary_inspection_risk_triggers_follow_up_not_a_safety_verdict(self):
        event = base("sanitary_inspection")
        event["priority_risk_observed"] = True
        result = classify_small_supply_evidence(event)
        self.assertEqual(result["follow_up_state"], "FOLLOW_UP_REQUIRED")
        self.assertTrue(result["requires_laboratory_confirmation"])
        self.assertFalse(result["potability_decision_permitted"])
        self.assertFalse(result["legal_compliance_decision_permitted"])
        self.assertFalse(result["automated_public_alert_permitted"])

    def test_no_risk_observed_does_not_mean_safe_or_potable(self):
        event = base("sanitary_inspection")
        event["priority_risk_observed"] = False
        result = classify_small_supply_evidence(event)
        self.assertEqual(result["follow_up_state"], "NO_PRIORITY_RISK_OBSERVED_IN_INSPECTION")
        self.assertFalse(result["potability_decision_permitted"])

    def test_failed_or_missing_lab_qa_qc_is_held(self):
        for qa in ("failed", "not_recorded"):
            event = base("laboratory_result")
            event["qa_qc_status"] = qa
            self.assertEqual(classify_small_supply_evidence(event)["follow_up_state"], "LAB_RESULT_QUALITY_HOLD")

    def test_passed_lab_qa_qc_still_requires_review(self):
        event = base("laboratory_result")
        event["qa_qc_status"] = "passed"
        result = classify_small_supply_evidence(event)
        self.assertEqual(result["follow_up_state"], "LAB_RESULT_REVIEW_REQUIRED")
        self.assertFalse(result["legal_compliance_decision_permitted"])

    def test_stale_or_uncalibrated_sensor_is_held(self):
        event = base("sensor_observation")
        event.update(calibration_status="invalid", freshness_status="current", site_limit_crossed=True)
        self.assertEqual(classify_small_supply_evidence(event)["follow_up_state"], "DATA_QUALITY_HOLD")

    def test_current_calibrated_crossing_requires_operator_review(self):
        event = base("sensor_observation")
        event.update(calibration_status="valid", freshness_status="current", site_limit_crossed=True)
        self.assertEqual(classify_small_supply_evidence(event)["follow_up_state"], "OPERATOR_REVIEW_REQUIRED")

    def test_plan_review_and_operator_action_remain_distinct(self):
        plan = base("water_safety_plan_review")
        plan["review_status"] = "overdue"
        self.assertEqual(classify_small_supply_evidence(plan)["follow_up_state"], "PLAN_REVIEW_REQUIRED")
        action = base("operator_action")
        action["action_ref"] = "action-opaque-001"
        self.assertEqual(classify_small_supply_evidence(action)["follow_up_state"], "ACTION_RECORDED_EFFECTIVENESS_UNVERIFIED")

    def test_timezone_is_required(self):
        event = base("sanitary_inspection")
        event["observed_at"] = "2026-11-28T10:00:00"
        event["priority_risk_observed"] = True
        with self.assertRaisesRegex(SmallSupplyEvidenceError, "timezone"):
            classify_small_supply_evidence(event)

    def test_personal_and_precise_location_fields_are_rejected(self):
        event = base("sanitary_inspection")
        event["priority_risk_observed"] = True
        event["coordinates"] = [44.8, 41.7]
        with self.assertRaisesRegex(SmallSupplyEvidenceError, "precise-location"):
            classify_small_supply_evidence(event)

    def test_who_source_snapshot_passes_closed_schema(self):
        snapshot = json.loads((ROOT / "data/noema-006/who-small-water-supplies-2026-snapshot.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/noema-006/who-small-water-supplies-2026-snapshot.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)

    def test_supply_reference_must_be_opaque(self):
        event = base("sanitary_inspection")
        event["supply_ref"] = "41.7151,44.8271"
        event["priority_risk_observed"] = True
        with self.assertRaisesRegex(SmallSupplyEvidenceError, "opaque"):
            classify_small_supply_evidence(event)

    def test_unknown_or_unhashable_event_kind_is_rejected(self):
        event = base("sanitary_inspection")
        event["event_kind"] = []
        event["priority_risk_observed"] = True
        with self.assertRaisesRegex(SmallSupplyEvidenceError, "event_kind"):
            classify_small_supply_evidence(event)
    def test_boolean_is_not_accepted_as_sensor_state(self):
        event = base("sensor_observation")
        event.update(calibration_status="valid", freshness_status="current", site_limit_crossed=1)
        with self.assertRaisesRegex(SmallSupplyEvidenceError, "must be boolean"):
            classify_small_supply_evidence(event)


if __name__ == "__main__":
    unittest.main()
