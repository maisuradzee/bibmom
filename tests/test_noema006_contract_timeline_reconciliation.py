from __future__ import annotations

import json
import unittest
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-006" / "nea-2021-2025-contract-timeline-2026-11-29.json"
SCHEMA = ROOT / "data" / "noema-006" / "nea-2021-2025-contract-timeline-2026-11-29.schema.json"


class AquaSignalContractTimelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_schema_and_record_validate(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])

    def test_contract_dates_and_due_date_arithmetic(self):
        signed = date.fromisoformat(self.record["source_contract"]["signed_date"])
        due = date.fromisoformat(self.record["contract_terms"]["computed_delivery_due_date"])
        notice = date.fromisoformat(self.record["nea_announcement"]["publication_date"])
        self.assertEqual((due - signed).days, 20)
        self.assertEqual((notice - due).days, 28)
        self.assertEqual(self.record["timeline_reconciliation"]["days_from_computed_delivery_due_date_to_announcement"], 28)

    def test_interactive_pdf_and_cd_are_deliverables_not_public_access_proof(self):
        terms = self.record["contract_terms"]
        self.assertTrue(terms["report_interactive_pdf_required"])
        self.assertEqual(terms["cd_copies"], 50)
        self.assertFalse(self.record["timeline_reconciliation"]["final_electronic_report_observed"])
        self.assertFalse(self.record["timeline_reconciliation"]["cd_contents_inspected"])

    def test_no_contract_breach_or_acceptance_is_inferred(self):
        timeline = self.record["timeline_reconciliation"]
        self.assertFalse(timeline["acceptance_or_delivery_act_observed"])
        self.assertFalse(timeline["contract_amendment_or_extension_observed"])
        self.assertIn("not proof of late delivery or breach", timeline["interpretation"])

    def test_rar_and_reuse_rights_remain_unverified(self):
        timeline = self.record["timeline_reconciliation"]
        self.assertFalse(timeline["reuse_terms_verified"])
        self.assertFalse(timeline["final_electronic_report_observed"])

    def test_public_record_excludes_sensitive_contract_fields(self):
        encoded = json.dumps(self.record, ensure_ascii=False).lower()
        for forbidden in ('"phone":', '"email":', '"bank_account":', '"iban":', '"signature":', '"personal_id":'):
            self.assertNotIn(forbidden, encoded)
        self.assertTrue(self.record["privacy"]["personal_fields_observed_but_not_reproduced"])


if __name__ == "__main__":
    unittest.main()
