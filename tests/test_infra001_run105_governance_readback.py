from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/infra-001/run105-governance-readback-2026-11-30.json"
SCHEMA = ROOT / "data/infra-001/run105-governance-readback-2026-11-30.schema.json"


class Infra001Run105GovernanceReadbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.snapshot))
        self.assertEqual(errors, [])

    def test_main_protection_is_directly_reported_unprotected(self):
        protection = self.snapshot["branch_protection"]
        self.assertFalse(protection["branch_api_protected"])
        self.assertFalse(protection["protection_enabled"])
        self.assertEqual(protection["required_status_checks_enforcement"], "off")
        self.assertEqual(protection["repository_rulesets_count"], 0)
        self.assertEqual(protection["detailed_classic_protection_endpoint"], "403")

    def test_pr429_exact_comparison_remains_unsafe_to_merge(self):
        pr = self.snapshot["pull_request"]
        self.assertEqual((pr["ahead_by"], pr["behind_by"]), (14, 471))
        self.assertEqual(pr["comparison_status"], "diverged")
        self.assertFalse(pr["mergeable"])
        self.assertEqual(pr["state"], "open")
        self.assertFalse(pr["merged"])
        self.assertEqual(self.snapshot["decision"], "keep_pr429_open_unmerged")

    def test_pages_deployment_is_verified_on_exact_main_sha(self):
        pages = self.snapshot["post_merge_ci"]["pages_deployment"]
        self.assertEqual(pages["head_sha"], self.snapshot["main"]["sha"])
        self.assertEqual(pages["conclusion"], "success")
        self.assertEqual(pages["build_job_conclusion"], "success")
        self.assertEqual(pages["deploy_job_conclusion"], "success")
        self.assertTrue(pages["verified"])

    def test_no_protection_mutation_or_production_restore(self):
        self.assertFalse(self.snapshot["settings_mutated"])
        assurance = self.snapshot["restore_assurance"]
        self.assertFalse(assurance["production_restore_performed"])
        self.assertFalse(assurance["clean_host_restore_drill_completed"])


if __name__ == "__main__":
    unittest.main()
