from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.warning_timing import (
    WarningTimingValidationError,
    compute_warning_timing_metrics,
    validate_warning_timing_record,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = ROOT / "data/noema-007/warning-timing-synthetic.json"
SCHEMA_PATH = ROOT / "data/noema-007/warning-timing.schema.json"
FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


class Noema007WarningTimingTests(unittest.TestCase):
    def test_schema_and_fixture_are_valid(self):
        Draft202012Validator.check_schema(SCHEMA)
        errors = list(Draft202012Validator(SCHEMA, format_checker=FormatChecker()).iter_errors(FIXTURE["record"]))
        self.assertEqual(errors, [])

    def test_frozen_synthetic_result_reproduces_exactly(self):
        self.assertEqual(compute_warning_timing_metrics(FIXTURE["record"]), FIXTURE["expected"])

    def test_device_delivery_is_not_human_receipt(self):
        result = compute_warning_timing_metrics(FIXTURE["record"])
        self.assertEqual(result["receipt_to_impact"]["metric_label"], "device_delivery_to_impact_not_human_receipt")
        self.assertFalse(result["human_receipt_claimed_by_record"])
        self.assertFalse(result["human_receipt_inferred_from_device_delivery"])
        self.assertFalse(result["human_receipt_independently_authenticated"])
        self.assertEqual(result["clock_synchronization_evidence_status"], "caller_declared_not_independently_authenticated")

    def test_human_acknowledgement_has_distinct_metric_label(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["warning"]["receipt_basis"] = "human_acknowledged"
        result = compute_warning_timing_metrics(record)
        self.assertEqual(result["receipt_to_impact"]["metric_label"], "human_acknowledgement_to_impact")
        self.assertTrue(result["human_receipt_claimed_by_record"])
        self.assertFalse(result["human_receipt_independently_authenticated"])
        self.assertEqual(result["receipt_to_impact"]["receipt_evidence_status"], "caller_declared_not_independently_authenticated")

    def test_operator_recorded_receipt_is_not_direct_human_acknowledgement(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["warning"]["receipt_basis"] = "operator_recorded"
        result = compute_warning_timing_metrics(record)
        self.assertEqual(result["receipt_to_impact"]["metric_label"], "operator_recorded_receipt_to_impact")
        self.assertFalse(result["human_receipt_claimed_by_record"])

    def test_respondent_recall_is_labelled_self_reported(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["warning"]["receipt_basis"] = "respondent_recall"
        result = compute_warning_timing_metrics(record)
        self.assertEqual(result["receipt_to_impact"]["metric_label"], "self_reported_receipt_to_impact")
        self.assertFalse(result["human_receipt_claimed_by_record"])

    def test_missing_receipt_produces_issuance_only_not_human_lead_time(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["warning"]["receipt_at_utc"] = None
        record["warning"]["receipt_basis"] = "unknown"
        record["warning"]["receipt_uncertainty_seconds"] = 0
        result = compute_warning_timing_metrics(record)
        self.assertEqual(result["status"], "estimable")
        self.assertIsNotNone(result["issue_to_impact"])
        self.assertIsNone(result["receipt_to_impact"])
        self.assertFalse(result["human_receipt_claimed_by_record"])

    def test_forecast_window_is_not_relabelled_observed_onset(self):
        result = compute_warning_timing_metrics(FIXTURE["record"])
        self.assertEqual(result["impact_basis"], "forecast_window")

    def test_unknown_impact_is_not_estimable(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["impact"] = {"basis": "unknown", "earliest_at_utc": None, "latest_at_utc": None}
        result = compute_warning_timing_metrics(record)
        self.assertEqual(result["status"], "not_estimable_impact_time_unknown")
        self.assertIsNone(result["issue_to_impact"])

    def test_unverified_clock_sync_fails_closed(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["clock"]["synchronization_status"] = "unverified"
        result = compute_warning_timing_metrics(record)
        self.assertEqual(result["status"], "not_estimable_clock_synchronization_unverified")
        self.assertIsNone(result["receipt_to_impact"])
        self.assertFalse(result["human_receipt_independently_authenticated"])
        self.assertEqual(result["clock_synchronization_evidence_status"], "caller_declared_not_independently_authenticated")

    def test_interval_crossing_zero_is_indeterminate(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["impact"]["earliest_at_utc"] = "2026-11-28T10:04:00Z"
        record["impact"]["latest_at_utc"] = "2026-11-28T10:06:00Z"
        result = compute_warning_timing_metrics(record)
        self.assertEqual(result["receipt_to_impact"]["status"], "indeterminate_interval_crosses_zero")

    def test_negative_lead_time_is_not_clamped_to_zero(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["impact"]["earliest_at_utc"] = "2026-11-28T10:01:00Z"
        record["impact"]["latest_at_utc"] = "2026-11-28T10:02:00Z"
        result = compute_warning_timing_metrics(record)
        self.assertEqual(result["receipt_to_impact"]["status"], "reference_after_impact")
        self.assertLess(result["receipt_to_impact"]["upper_seconds"], 0)

    def test_receipt_before_issue_is_rejected(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["warning"]["receipt_at_utc"] = "2026-11-28T09:59:00Z"
        with self.assertRaises(WarningTimingValidationError):
            validate_warning_timing_record(record)

    def test_unknown_receipt_basis_cannot_have_receipt_time(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["warning"]["receipt_basis"] = "unknown"
        with self.assertRaises(WarningTimingValidationError):
            validate_warning_timing_record(record)

    def test_raw_device_logs_are_rejected(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["privacy"]["raw_device_logs_included"] = True
        with self.assertRaises(WarningTimingValidationError):
            validate_warning_timing_record(record)

    def test_unhashable_hazard_is_rejected_cleanly(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["hazard"] = []
        with self.assertRaises(WarningTimingValidationError):
            validate_warning_timing_record(record)

    def test_unknown_root_field_is_rejected(self):
        record = copy.deepcopy(FIXTURE["record"])
        record["person_id"] = "not-public"
        with self.assertRaises(WarningTimingValidationError):
            validate_warning_timing_record(record)



    def _record_with_source_url(self, url: str):
        record = copy.deepcopy(FIXTURE["record"])
        record["evidence_sources"][0]["url"] = url
        return record

    def test_rejects_credential_like_public_source_query_names(self):
        for key in ("token", "api_key", "client-secret", "password", "signature", "X-Amz-Signature"):
            with self.subTest(key=key), self.assertRaises(WarningTimingValidationError):
                validate_warning_timing_record(self._record_with_source_url(f"https://example.org/source?{key}=redacted"))

    def test_rejects_percent_encoded_and_nested_encoded_credential_names(self):
        for key in ("api%5Fkey", "%2574oken", "client%252Dsecret"):
            with self.subTest(key=key), self.assertRaises(WarningTimingValidationError):
                validate_warning_timing_record(self._record_with_source_url(f"https://example.org/source?{key}=redacted"))

    def test_allows_noncredential_version_query_parameters(self):
        record = self._record_with_source_url("https://example.org/source.pdf?sfvrsn=abc123&version=2026")
        validate_warning_timing_record(record)

    def test_rejects_more_than_64_query_fields(self):
        query = "&".join(f"field{i}=value" for i in range(65))
        with self.assertRaises(WarningTimingValidationError):
            validate_warning_timing_record(self._record_with_source_url(f"https://example.org/source?{query}"))

    def test_rejects_userinfo_invalid_port_fragment_and_control_characters(self):
        invalid = (
            "https://user:pass@example.org/source",
            "https://example.org:99999/source",
            "https://example.org/source#private",
            "https://example.org/source\n?version=1",
        )
        for url in invalid:
            with self.subTest(url=url), self.assertRaises(WarningTimingValidationError):
                validate_warning_timing_record(self._record_with_source_url(url))


if __name__ == "__main__":
    unittest.main()
