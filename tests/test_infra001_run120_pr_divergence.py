from __future__ import annotations

import copy
import json
import unittest

from scripts.reproduce_infra001_run120_pr_divergence import DATA, SCHEMA, reproduce
from jsonschema import Draft202012Validator, FormatChecker


class Infra001Run120DivergenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_frozen_pr_comparisons_reproduce(self):
        result = reproduce()
        self.assertEqual(result["main_sha"], "d33519eb03f1fd8a27d169709ae1172bfd3b9974")
        self.assertEqual(result["result"], "PASS: frozen PR divergence and merge-gate snapshot reproduced")

    def test_pr358_mergeable_flag_does_not_override_1423_commits_behind(self):
        item = next(x for x in self.snapshot["comparisons"] if x["pr_number"] == 358)
        self.assertTrue(item["mergeable"])
        self.assertEqual(item["behind_current_main"], 1423)
        self.assertEqual(item["merge_decision"], "blocked")

    def test_pr429_is_diverged_and_unmergeable(self):
        item = next(x for x in self.snapshot["comparisons"] if x["pr_number"] == 429)
        self.assertFalse(item["mergeable"])
        self.assertEqual(item["ahead_of_current_main"], 14)
        self.assertEqual(item["behind_current_main"], 1202)
        self.assertEqual(item["submitted_review_count"], 0)

    def test_unknown_branch_protection_is_not_encoded_as_disabled(self):
        protection = self.snapshot["protection_readback"]
        self.assertEqual(protection["status"], "not_read_in_run")
        self.assertIsNone(protection["current_classic_protection"])
        self.assertIsNone(protection["current_rulesets"])

    def test_schema_and_privacy_boundary(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.snapshot)
        self.assertTrue(all(value is False for value in self.snapshot["privacy"].values()))

    def test_stale_pr_cannot_be_marked_merge_eligible(self):
        mutated = copy.deepcopy(self.snapshot)
        mutated["comparisons"][1]["merge_decision"] = "eligible_for_review"
        with self.assertRaisesRegex(ValueError, "cannot be merge-eligible"):
            from scripts.reproduce_infra001_run120_pr_divergence import reproduce
            # Use a temporary file so the semantic gate is exercised on mutated frozen data.
            import tempfile
            from pathlib import Path
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "snapshot.json"
                path.write_text(json.dumps(mutated), encoding="utf-8")
                reproduce(path, SCHEMA)


if __name__ == "__main__":
    unittest.main()
