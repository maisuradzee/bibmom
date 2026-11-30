from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_noema007_warning_accessibility import (
    DEFAULT_OUTPUT,
    DEFAULT_RECORD,
    build_derived,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "data/noema-007/warning-accessibility-assessment-derived.schema.json"


class Noema007WarningAccessibilityReproductionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DEFAULT_RECORD.read_text(encoding="utf-8"))
        cls.expected = json.loads(DEFAULT_OUTPUT.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_frozen_derived_result_reproduces(self):
        self.assertEqual(build_derived(self.record), self.expected)

    def test_frozen_result_matches_closed_schema(self):
        self.assertEqual(list(self.validator.iter_errors(self.expected)), [])

    def test_four_aggregate_presence_contexts_are_kept_separate(self):
        contexts = {cell["presence_context"] for cell in self.expected["cell_metrics"]}
        self.assertEqual(len(contexts), 4)
        self.assertFalse(self.expected["pooled_across_cells"])

    def test_synthetic_fixture_cannot_claim_georgian_pilot_or_personal_tracking(self):
        self.assertTrue(self.expected["synthetic_fixture_only"])
        self.assertFalse(self.expected["georgia_pilot_data_present"])
        self.assertFalse(self.expected["personal_mobility_status_collected"])
        self.assertFalse(self.expected["device_ids_collected"])
        self.assertFalse(self.expected["raw_device_logs_collected"])

    def test_delivery_receipt_and_action_are_distinct_endpoints(self):
        self.assertFalse(self.expected["endpoint_delivery_is_human_receipt"])
        for cell in self.expected["cell_metrics"]:
            self.assertIn("human_receipt", cell)
            self.assertIn("message_comprehension", cell)
            self.assertIn("action_feasibility", cell)


if __name__ == "__main__":
    unittest.main()
