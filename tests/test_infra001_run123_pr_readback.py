from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from scripts.reproduce_infra001_run123_pr_readback import SCHEMA, SNAPSHOT, reproduce
from jsonschema import Draft202012Validator, FormatChecker, ValidationError


class Infra001Run123ReadbackTests(unittest.TestCase):
    def test_frozen_readback_reproduces_exact_pr_comparisons(self):
        result = reproduce()
        self.assertEqual(result["main_sha"], "eef9b6c8bbe2606af7b02241f356b469603a84fb")
        self.assertEqual(result["prs"]["429"]["ahead_by"], 14)
        self.assertEqual(result["prs"]["429"]["behind_by"], 1266)
        self.assertEqual(result["prs"]["358"]["ahead_by"], 6)
        self.assertEqual(result["prs"]["358"]["behind_by"], 1487)
        self.assertEqual(result["branch_protection"], "not_observed")

    def test_schema_rejects_inferred_disabled_protection(self):
        data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)
        data["repository_governance"]["main_branch_protection_status"] = "disabled"
        with self.assertRaises(Exception):
            Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)

    def test_schema_rejects_merge_decision_for_diverged_pr(self):
        data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        data["pull_requests"][0]["decision"] = "merge"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValidationError):
                reproduce(path)

    def test_schema_rejects_stale_or_missing_review_count(self):
        data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        data["pull_requests"][1]["submitted_review_count"] = 1
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                reproduce(path)


if __name__ == "__main__":
    unittest.main()
