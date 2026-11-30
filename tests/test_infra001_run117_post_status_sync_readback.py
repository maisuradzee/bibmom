from __future__ import annotations

import copy
import json
import unittest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from scripts.reproduce_infra001_run117_post_status_sync_readback import DATA, SCHEMA, reproduce


class Infra001Run117PostStatusSyncReadbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_current_main_comparison_is_exact_and_diverged(self):
        compare = self.record["compare"]
        self.assertEqual(compare["base_sha"], "bca080ae8b620bfee83537b09bfa2dd3a722bb0e")
        self.assertEqual(compare["ahead_by"], 14)
        self.assertEqual(compare["behind_by"], 1055)
        self.assertEqual(compare["status"], "diverged")

    def test_pr_is_open_unmerged_and_not_mergeable(self):
        pr = self.record["pull_request"]
        self.assertEqual(pr["state"], "open")
        self.assertFalse(pr["merged"])
        self.assertFalse(pr["mergeable"])
        self.assertEqual(pr["submitted_reviews"], 0)

    def test_old_protection_readback_is_not_promoted_to_current(self):
        protection = self.record["branch_protection"]
        self.assertIsNone(protection["main_protected"])
        self.assertIsNone(protection["repository_rulesets"])
        self.assertFalse(protection["last_known_snapshot"]["is_current"])

    def test_frozen_readback_reproduces(self):
        result = reproduce()
        self.assertEqual(result["behind_by"], 1055)
        self.assertEqual(result["decision"], "do_not_merge_or_rebase")
        self.assertFalse(result["last_known_protection_is_current"])

    def test_schema_rejects_historical_protection_as_current(self):
        changed = copy.deepcopy(self.record)
        changed["branch_protection"]["last_known_snapshot"]["is_current"] = True
        with self.assertRaises(ValidationError):
            self.validator.validate(changed)

    def test_schema_rejects_mergeable_or_clean_state(self):
        changed = copy.deepcopy(self.record)
        changed["pull_request"]["mergeable"] = True
        with self.assertRaises(ValidationError):
            self.validator.validate(changed)
        changed = copy.deepcopy(self.record)
        changed["compare"]["status"] = "ahead"
        with self.assertRaises(ValidationError):
            self.validator.validate(changed)


if __name__ == "__main__":
    unittest.main()
