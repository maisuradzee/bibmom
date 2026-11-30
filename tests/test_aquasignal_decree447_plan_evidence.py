from __future__ import annotations

import json
import unittest
from datetime import date
from pathlib import Path

import jsonschema

from noema_core.aquasignal_plan_evidence import evaluate_plan_evidence

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-006"


class AquaSignalDecree447PlanEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((DATA / "decree447-2027-plan-evidence.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((DATA / "decree447-2027-plan-evidence.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        jsonschema.validate(self.snapshot, self.schema)


    def test_official_groundwater_archive_is_not_ingested_without_bytes_hash_and_reuse_terms(self):
        archive = self.snapshot["source_access"]["groundwater_report_archive"]
        self.assertEqual(archive["listed_on"], "2026-11-26")
        self.assertEqual(archive["retrieval_status"], "not_retrieved")
        self.assertIsNone(archive["archive_bytes"])
        self.assertIsNone(archive["sha256"])
        self.assertEqual(archive["reuse_licence_status"], "not_established")
        self.assertEqual(archive["ingestion_decision"], "blocked")
        self.assertEqual(archive["evidence_status"], "FACT")

    def test_archive_gate_rejects_unverified_ingestion_claim(self):
        candidate = json.loads(json.dumps(self.snapshot))
        candidate["source_access"]["groundwater_report_archive"]["ingestion_decision"] = "allowed"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(candidate, self.schema)

    def test_deadline_is_upcoming_on_2026_11_30(self):
        result = evaluate_plan_evidence(self.snapshot, "2026-11-30")
        self.assertEqual(result["deadline_state"], "upcoming")
        self.assertEqual(result["submission_result"], "submission_unverified_deadline_upcoming")

    def test_missing_public_copy_never_infers_non_submission(self):
        result = evaluate_plan_evidence(self.snapshot, "2026-11-30")
        self.assertFalse(result["non_submission_inferred"])
        self.assertFalse(result["legal_compliance_determined"])

    def test_elapsed_deadline_without_evidence_remains_unverified(self):
        result = evaluate_plan_evidence(self.snapshot, "2026-12-02")
        self.assertEqual(result["deadline_state"], "elapsed")
        self.assertEqual(result["submission_result"], "deadline_elapsed_submission_unverified")
        self.assertFalse(result["non_submission_inferred"])

    def test_due_date_is_inclusive_for_submission_timing(self):
        candidate = json.loads(json.dumps(self.snapshot))
        candidate["milestones"]["submission"] = {
            "status": "verified",
            "evidence": {
                "source_url": "https://nea.gov.ge/synthetic/receipt",
                "source_type": "official_receipt",
                "document_date": "2026-12-01",
                "accessed_at": "2026-12-01",
                "sha256": "a" * 64,
                "review_note": "Synthetic test fixture; no real submission is asserted."
            }
        }
        result = evaluate_plan_evidence(candidate, "2026-12-02")
        self.assertEqual(result["submission_result"], "verified_submitted_by_deadline")

    def test_later_document_date_is_not_silently_treated_as_on_time(self):
        candidate = json.loads(json.dumps(self.snapshot))
        candidate["milestones"]["submission"] = {
            "status": "verified",
            "evidence": {
                "source_url": "https://nea.gov.ge/synthetic/receipt",
                "source_type": "official_receipt",
                "document_date": "2026-12-02",
                "accessed_at": "2026-12-02",
                "sha256": "b" * 64,
                "review_note": "Synthetic test fixture; legal consequences are not assessed."
            }
        }
        result = evaluate_plan_evidence(candidate, "2026-12-03")
        self.assertEqual(result["submission_result"], "verified_submission_after_deadline")
        self.assertFalse(result["legal_compliance_determined"])

    def test_approval_publication_implementation_and_access_are_independent(self):
        result = evaluate_plan_evidence(self.snapshot, "2026-11-30")
        self.assertEqual(
            result["milestone_states"],
            {
                "submission": "unverified",
                "ministerial_approval": "unverified",
                "public_release": "unverified",
                "implementation": "unverified",
                "data_access": "unverified",
            },
        )
        self.assertFalse(result["approval_inferred_from_submission"])
        self.assertFalse(result["publication_inferred_from_approval"])
        self.assertFalse(result["implementation_inferred_from_publication"])
        self.assertFalse(result["data_access_inferred_from_publication"])

    def test_candidate_evidence_is_not_promoted_to_verified(self):
        candidate = json.loads(json.dumps(self.snapshot))
        candidate["milestones"]["submission"] = {
            "status": "candidate",
            "evidence": {
                "source_url": "https://nea.gov.ge/synthetic/plan",
                "source_type": "official_plan",
                "document_date": "2026-11-30",
                "accessed_at": "2026-11-30"
            }
        }
        result = evaluate_plan_evidence(candidate, "2026-11-30")
        self.assertEqual(result["submission_result"], "candidate_submission_evidence_requires_review")

    def test_rejects_non_official_host_and_credentials(self):
        for url in (
            "https://example.com/plan",
            "https://user:pass@nea.gov.ge/plan",
            "http://nea.gov.ge/plan",
            "https://nea.gov.ge/plan?token=secret",
        ):
            candidate = json.loads(json.dumps(self.snapshot))
            candidate["milestones"]["submission"] = {
                "status": "candidate",
                "evidence": {
                    "source_url": url,
                    "source_type": "official_plan",
                    "document_date": "2026-11-30",
                    "accessed_at": "2026-11-30"
                }
            }
            with self.subTest(url=url), self.assertRaises(ValueError):
                evaluate_plan_evidence(candidate, "2026-11-30")

    def test_verified_evidence_requires_sha256_and_human_review_note(self):
        candidate = json.loads(json.dumps(self.snapshot))
        candidate["milestones"]["submission"] = {
            "status": "verified",
            "evidence": {
                "source_url": "https://nea.gov.ge/synthetic/plan",
                "source_type": "official_plan",
                "document_date": "2026-11-30",
                "accessed_at": "2026-11-30"
            }
        }
        with self.assertRaises(ValueError):
            evaluate_plan_evidence(candidate, "2026-11-30")

    def test_invalid_dates_fail_closed(self):
        with self.assertRaises(ValueError):
            evaluate_plan_evidence(self.snapshot, "not-a-date")


if __name__ == "__main__":
    unittest.main()
