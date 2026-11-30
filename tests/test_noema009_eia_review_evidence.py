from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.eia_review_evidence import EIAEvidenceError, validate_eia_review_record

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/bakuriani-didi-mitarbi-eia-review-2026-11-30.json"
SCHEMA = ROOT / "data/noema-009/bakuriani-didi-mitarbi-eia-review-2026-11-30.schema.json"
DERIVED = ROOT / "data/noema-009/bakuriani-didi-mitarbi-eia-review-derived-2026-11-30.json"
DERIVED_SCHEMA = ROOT / "data/noema-009/bakuriani-didi-mitarbi-eia-review-derived.schema.json"


class Noema009EIAReviewEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.derived = json.loads(DERIVED.read_text(encoding="utf-8"))
        cls.derived_schema = json.loads(DERIVED_SCHEMA.read_text(encoding="utf-8"))

    def test_record_and_frozen_summary_validate(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.record)
        Draft202012Validator.check_schema(self.derived_schema)
        Draft202012Validator(self.derived_schema, format_checker=FormatChecker()).validate(self.derived)
        self.assertEqual(validate_eia_review_record(self.record), self.derived)

    def test_metadata_only_portal_readback_does_not_imply_report_retrieval(self):
        self.assertEqual(self.record["notice"]["portal_record_retrieval"], "retrieved_metadata_only")
        self.assertFalse(self.record["verification"]["eia_report_retrieved"])
        self.assertIsNone(self.record["verification"]["eia_report_sha256"])
        self.assertIsNone(self.record["verification"]["portal_publication_date"])
        self.assertEqual(validate_eia_review_record(self.record), self.derived)

    def test_procedure_start_date_is_not_promoted_to_publication_date(self):
        candidate = copy.deepcopy(self.record)
        candidate["notice"]["notice_publication_date"] = candidate["notice"]["notice_start_date"]
        with self.assertRaisesRegex(EIAEvidenceError, "not be silently promoted"):
            validate_eia_review_record(candidate)

    def test_calendar_days_are_not_substituted_for_working_days(self):
        candidate = copy.deepcopy(self.record)
        candidate["legal_timing"]["article_3_day_definition"] = "calendar_day"
        with self.assertRaisesRegex(EIAEvidenceError, "working day"):
            validate_eia_review_record(candidate)

    def test_complete_clock_inputs_require_independent_legal_review_not_auto_compliance(self):
        candidate = copy.deepcopy(self.record)
        candidate["verification"]["portal_publication_date"] = "2026-11-19"
        candidate["verification"]["hearing_notice_publication_timestamp"] = "2026-12-09T12:00:00+04:00"
        candidate["verification"]["official_working_day_calendar_source"] = "https://example.org/official-working-day-calendar"
        with self.assertRaisesRegex(EIAEvidenceError, "timeline status"):
            validate_eia_review_record(candidate)

    def test_legal_compliance_cannot_be_claimed_from_notice_metadata(self):
        candidate = copy.deepcopy(self.record)
        candidate["verification"]["legal_compliance_claim"] = True
        with self.assertRaisesRegex(EIAEvidenceError, "cannot make a legal-compliance"):
            validate_eia_review_record(candidate)

    def test_unretrieved_eia_report_cannot_have_reviewed_sections(self):
        candidate = copy.deepcopy(self.record)
        candidate["review_matrix"][0]["status"] = "reviewed"
        candidate["review_matrix"][0]["evidence_ref"] = {"source_url":"https://example.org/eia.pdf","page_or_section":"p. 1","sha256":"a"*64}
        with self.assertRaisesRegex(EIAEvidenceError, "before the report is retrieved"):
            validate_eia_review_record(candidate)

    def test_hearing_must_precede_or_equal_comment_deadline(self):
        candidate = copy.deepcopy(self.record)
        candidate["notice"]["written_comment_deadline"] = "2026-12-01"
        with self.assertRaisesRegex(EIAEvidenceError, "order is invalid"):
            validate_eia_review_record(candidate)


if __name__ == "__main__":
    unittest.main()
