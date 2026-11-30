from __future__ import annotations

import json
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_infra001_run119_readback import SCHEMA, SNAPSHOT, reproduce


class Infra001Run119ReadbackTests(unittest.TestCase):
    def test_frozen_live_readback_reproduces(self):
        snapshot = reproduce()
        self.assertEqual(snapshot["main"]["sha"], "6f67885d333bb9d778746e695d77357d01e00f08")
        self.assertFalse(snapshot["main"]["protected"])
        self.assertEqual(snapshot["main"]["repository_ruleset_count"], 0)
        self.assertEqual(snapshot["open_pull_requests"]["429"]["behind_by"], 1154)
        self.assertEqual(snapshot["open_pull_requests"]["358"]["behind_by"], 1375)
        self.assertFalse(snapshot["decision"]["restore_certified"])

    def test_schema_is_valid(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(snapshot)

    def test_protection_403_is_not_misrepresented_as_no_protection_detail(self):
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        self.assertEqual(snapshot["main"]["classic_protection_endpoint_http_status"], 403)
        self.assertIn("hidden protection details are therefore unknown", " ".join(snapshot["evidence_boundary"]))

    def test_no_automatic_rebase_or_merge(self):
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        self.assertFalse(snapshot["decision"]["merge_pr429"])
        self.assertFalse(snapshot["decision"]["merge_pr358"])
        self.assertFalse(snapshot["decision"]["automatic_rebase"])
        self.assertFalse(snapshot["decision"]["force_push"])


if __name__ == "__main__":
    unittest.main()
