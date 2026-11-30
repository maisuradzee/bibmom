from __future__ import annotations
import copy
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-protocol-run130-2026-11-30.json"
SCHEMA = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-protocol-run130-2026-11-30.schema.json"

class Noema005MantissaTieProtocolSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_schema_is_valid_and_record_conforms(self):
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(list(self.validator.iter_errors(self.record)), [])

    def test_protocol_rejects_changed_partition_count(self):
        changed = copy.deepcopy(self.record)
        changed["execution"]["partition_executions_per_architecture"] += 1
        self.assertTrue(list(self.validator.iter_errors(changed)))

    def test_protocol_rejects_claims_of_performance_or_bare_metal(self):
        changed = copy.deepcopy(self.record)
        changed["acceptance"]["performance_claim_allowed"] = True
        self.assertTrue(list(self.validator.iter_errors(changed)))
        changed = copy.deepcopy(self.record)
        changed["acceptance"]["physical_host_claim_allowed"] = True
        self.assertTrue(list(self.validator.iter_errors(changed)))

    def test_protocol_rejects_unbounded_additional_fields(self):
        changed = copy.deepcopy(self.record)
        changed["unexpected"] = "not allowed"
        self.assertTrue(list(self.validator.iter_errors(changed)))

if __name__ == "__main__":
    unittest.main()
