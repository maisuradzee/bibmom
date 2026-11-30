from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_aquasignal_wis_portal_access import DATA, SCHEMA, reproduce


class WISGeorgiaPortalAccessTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(DATA.read_text(encoding="utf-8"))
        self.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def validate(self, record):
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(record)

    def test_frozen_landing_page_observation_reproduces_without_verifying_milestones(self):
        result = reproduce(DATA, SCHEMA)
        self.assertEqual(result["portal_observation"], "landing_page_only")
        self.assertFalse(result["freshwater_data_view_retrieved"])
        self.assertFalse(result["plan_submission_verified"])
        self.assertEqual(result["legal_compliance_conclusion"], "not_assessed")

    def test_landing_page_cannot_verify_submission_without_official_evidence(self):
        mutated = copy.deepcopy(self.record)
        mutated["milestones"]["submission"]["status"] = "verified"
        with self.assertRaises(Exception):
            self.validate(mutated)

    def test_portal_observation_must_list_what_it_does_not_establish(self):
        mutated = copy.deepcopy(self.record)
        mutated["source_access"]["wis_georgia_portal"]["does_not_establish"] = []
        with self.assertRaises(Exception):
            self.validate(mutated)

    def test_landing_page_does_not_establish_data_access(self):
        mutated = copy.deepcopy(self.record)
        mutated["milestones"]["data_access"]["status"] = "verified"
        with self.assertRaises(Exception):
            self.validate(mutated)

    def test_snapshot_date_and_deadline_are_not_retroactively_changed(self):
        mutated = copy.deepcopy(self.record)
        mutated["deadline"] = "2026-11-30"
        with self.assertRaises(Exception):
            self.validate(mutated)


if __name__ == "__main__":
    unittest.main()
