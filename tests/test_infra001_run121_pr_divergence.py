from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_infra001_run121_pr_divergence import DATA, SCHEMA, reproduce


class Infra001Run121DivergenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_frozen_exact_head_comparisons_reproduce(self):
        result = reproduce()
        self.assertEqual(result["main_sha"], "d553c9e0fa367bc7b15f9db2322ce08e81137cee")
        self.assertEqual(result["result"], "PASS: frozen Run121 PR divergence and governance read-back reproduced")

    def test_pr358_mergeable_flag_does_not_override_1431_commits_behind(self):
        item = next(x for x in self.snapshot["comparisons"] if x["pr_number"] == 358)
        self.assertTrue(item["mergeable"])
        self.assertEqual(item["behind_current_main"], 1431)
        self.assertEqual(item["merge_decision"], "blocked")

    def test_pr429_is_diverged_and_unmergeable(self):
        item = next(x for x in self.snapshot["comparisons"] if x["pr_number"] == 429)
        self.assertFalse(item["mergeable"])
        self.assertEqual(item["ahead_of_current_main"], 14)
        self.assertEqual(item["behind_current_main"], 1210)
        self.assertEqual(item["submitted_review_count"], 0)

    def test_governance_readback_distinguishes_metadata_from_forbidden_detail(self):
        result = self.snapshot["protection_readback"]
        self.assertFalse(result["branch_metadata_protected"])
        self.assertEqual(result["required_status_checks_enforcement"], "off")
        self.assertEqual(result["repository_rulesets_count"], 0)
        self.assertEqual(result["classic_protection_endpoint_status"], "forbidden")
        self.assertIsNone(result["classic_protection_detail"])

    def test_schema_and_publication_privacy_boundary(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.snapshot)
        self.assertTrue(all(value is False for value in self.snapshot["privacy"].values()))

    def test_stale_mergeable_pr_cannot_be_marked_eligible(self):
        mutated = copy.deepcopy(self.snapshot)
        item = next(x for x in mutated["comparisons"] if x["pr_number"] == 358)
        item["merge_decision"] = "eligible_for_review"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.json"
            path.write_text(json.dumps(mutated), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "cannot be merge-eligible"):
                reproduce(path, SCHEMA)


if __name__ == "__main__":
    unittest.main()
