from __future__ import annotations

import copy
import json
import unittest
from datetime import date, datetime
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from noema_core.annual_plan_lifecycle import (
    AnnualPlanLifecycleError,
    assess_annual_plan_lifecycle,
    validate_annual_plan_lifecycle,
)

ROOT = Path(__file__).resolve().parents[1]
RECORD_PATH = ROOT / "data/noema-006/annual-plan-lifecycle-2026-11-30.json"
SCHEMA_PATH = ROOT / "data/noema-006/annual-plan-lifecycle-2026-11-30.schema.json"


def raw_record():
    return json.loads(RECORD_PATH.read_text(encoding="utf-8"))


def record():
    value = raw_record()
    value["as_of"] = date.fromisoformat(value["as_of"])
    value["due_date"] = date.fromisoformat(value["due_date"])
    for item in value["milestones"].values():
        if item["event_date"] is not None:
            item["event_date"] = date.fromisoformat(item["event_date"])
    return value


def milestone(status="reported", event_date="2026-11-27", evidence_ref="opaque-evidence-001",
              source_sha256=None, authority_name=None):
    return {
        "status": status,
        "event_date": date.fromisoformat(event_date) if event_date else None,
        "evidence_ref": evidence_ref,
        "source_sha256": source_sha256,
        "authority_name": authority_name,
    }


class AnnualPlanLifecycleTests(unittest.TestCase):
    def test_frozen_snapshot_is_schema_valid_and_submission_is_upcoming(self):
        raw = raw_record()
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        validator.validate(raw)
        frozen = record()
        validate_annual_plan_lifecycle(frozen)
        result = assess_annual_plan_lifecycle(frozen)
        self.assertEqual(result["submission_deadline_status"], "upcoming")
        self.assertEqual(result["legal_compliance_conclusion"], "not_assessed")

    def test_past_deadline_without_submission_evidence_is_unverified_not_breach(self):
        frozen = record()
        frozen["as_of"] = date(2026, 12, 2)
        frozen["due_date"] = date(2026, 12, 1)
        result = assess_annual_plan_lifecycle(frozen)
        self.assertEqual(result["submission_deadline_status"], "deadline_passed_status_unverified")
        self.assertFalse(result["legal_compliance_determination_permitted"])

    def test_reported_submission_on_time_and_late_are_timing_only(self):
        on_time = record()
        on_time["as_of"] = date(2026, 12, 2)
        on_time["due_date"] = date(2026, 12, 1)
        on_time["milestones"]["submission"] = milestone(event_date="2026-12-01")
        result = assess_annual_plan_lifecycle(on_time)
        self.assertEqual(result["submission_deadline_status"], "submission_reported_on_time")
        self.assertEqual(result["legal_compliance_conclusion"], "not_assessed")

        late = record()
        late["as_of"] = date(2026, 12, 4)
        late["due_date"] = date(2026, 12, 1)
        late["milestones"]["submission"] = milestone(event_date="2026-12-03")
        self.assertEqual(
            assess_annual_plan_lifecycle(late)["submission_deadline_status"],
            "submission_reported_after_deadline",
        )

    def test_approval_does_not_imply_submission_or_publication(self):
        value = record()
        value["milestones"]["ministerial_approval"] = milestone(
            status="document_reviewed", event_date="2026-11-27",
            evidence_ref="opaque-approval-001", source_sha256="a" * 64
        )
        result = assess_annual_plan_lifecycle(value)
        self.assertEqual(result["submission_deadline_status"], "upcoming")
        self.assertEqual(result["milestone_evidence_statuses"]["public_release"], "not_verified")
        self.assertTrue(result["public_release_is_separate_from_approval"])

    def test_publication_does_not_imply_implementation_or_data_access(self):
        value = record()
        value["milestones"]["public_release"] = milestone(
            status="document_reviewed", event_date="2026-11-27",
            evidence_ref="opaque-publication-001", source_sha256="b" * 64
        )
        result = assess_annual_plan_lifecycle(value)
        self.assertEqual(result["milestone_evidence_statuses"]["implementation"], "not_verified")
        self.assertEqual(result["milestone_evidence_statuses"]["monitoring_data_access"], "not_verified")

    def test_document_review_requires_a_source_hash(self):
        value = record()
        value["milestones"]["submission"] = milestone(
            status="document_reviewed", source_sha256=None
        )
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "requires a source_sha256"):
            validate_annual_plan_lifecycle(value)

    def test_authority_confirmation_requires_authority_and_hash(self):
        value = record()
        value["milestones"]["submission"] = milestone(
            status="authority_confirmed", source_sha256="c" * 64,
            authority_name=None
        )
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "requires authority_name"):
            validate_annual_plan_lifecycle(value)

    def test_future_milestone_is_rejected(self):
        value = record()
        value["milestones"]["submission"] = milestone(event_date="2026-12-01")
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "cannot be after as_of"):
            validate_annual_plan_lifecycle(value)

    def test_datetime_is_not_accepted_as_calendar_date(self):
        value = record()
        value["as_of"] = datetime(2026, 11, 28)
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "calendar date"):
            validate_annual_plan_lifecycle(value)

    def test_public_release_deadline_cannot_be_invented(self):
        value = record()
        value["public_release_deadline"] = date(2026, 12, 2)
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "not specified"):
            validate_annual_plan_lifecycle(value)

    def test_unretrieved_annex_never_claims_a_hash(self):
        value = record()
        value["source"]["annex_sha256"] = "d" * 64
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "must not claim"):
            validate_annual_plan_lifecycle(value)

    def test_unsafe_source_url_is_rejected(self):
        value = record()
        value["source"]["url"] = "https://user:pass@matsne.gov.ge/act"
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "HTTPS"):
            validate_annual_plan_lifecycle(value)

    def test_unknown_status_and_extra_fields_fail_closed(self):
        value = record()
        value["milestones"]["submission"]["status"] = "compliant"
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "status is unsupported"):
            validate_annual_plan_lifecycle(value)
        value = record()
        value["milestones"]["submission"]["owner_name"] = "not allowed"
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "unapproved fields"):
            validate_annual_plan_lifecycle(value)

    def test_snapshot_excludes_personal_location_and_sample_data(self):
        value = record()
        self.assertEqual(value["privacy"], {
            "personal_data_included": False,
            "exact_site_coordinates_included": False,
            "raw_sample_records_included": False,
        })
        value["privacy"]["personal_data_included"] = True
        with self.assertRaisesRegex(AnnualPlanLifecycleError, "must exclude"):
            validate_annual_plan_lifecycle(value)



    def test_november_30_snapshot_keeps_december_1_deadline_upcoming(self):
        frozen = record()
        self.assertEqual(frozen["as_of"], date(2026, 11, 30))
        self.assertEqual(frozen["due_date"], date(2026, 12, 1))
        result = assess_annual_plan_lifecycle(frozen)
        self.assertEqual(result["submission_deadline_status"], "upcoming")
        self.assertEqual(result["legal_compliance_conclusion"], "not_assessed")
        self.assertEqual(frozen["milestones"]["submission"]["status"], "not_verified")
        self.assertTrue(any("not evidence of non-submission" in item for item in frozen["interpretation_limits"]))

if __name__ == "__main__":
    unittest.main()
