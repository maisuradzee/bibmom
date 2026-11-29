from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/nfa-2025-monitoring-violations-source-lead.json"
SCHEMA = ROOT / "data/noema-006/nfa-2025-monitoring-violations-source-lead.schema.json"


class AquaSignalNFA2025SourceLeadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])

    def test_554_is_operator_count_not_water_sample_count(self):
        claims = self.record["source"]["claims"]
        self.assertEqual(claims["critical_nonconformity_business_operators"], 554)
        self.assertIn("business operators", self.record["source"]["scope_note"])
        self.assertIn("not a count of water samples", self.record["source"]["scope_note"])
        self.assertFalse(any("water_samples" in key or "drinking_water_failures" in key for key in claims))

    def test_workbook_payload_is_explicitly_unretrieved(self):
        workbook = self.record["linked_workbook"]
        self.assertEqual(workbook["payload_status"], "not_retrieved")
        self.assertIsNone(workbook["sha256"])
        self.assertEqual(workbook["reuse_license"], "not_stated_on_source_page")
        self.assertEqual(workbook["privacy_review"], "pending")
        self.assertIn("No file bytes were downloaded", workbook["retrieval_observation"])

    def test_matrix_and_denominator_constraints_are_preserved(self):
        constraints = " ".join(self.record["analysis_constraints"]).casefold()
        self.assertIn("food and drinking-water matrices separate", constraints)
        self.assertIn("sample, test, analyte, and operator denominators distinct", constraints)
        self.assertIn("do not calculate a rate or denominator", constraints)


if __name__ == "__main__":
    unittest.main()
