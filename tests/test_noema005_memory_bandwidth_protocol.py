from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "data/noema-005/memory-bandwidth-local-kvm-protocol-2026-11-27.schema.json"
DATA = ROOT / "data/noema-005/memory-bandwidth-local-kvm-protocol-2026-11-27.json"


class LocalKvmProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.instance = json.loads(DATA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_protocol_matches_closed_schema(self):
        self.assertEqual(list(self.validator.iter_errors(self.instance)), [])

    def test_protocol_keeps_virtualized_and_oversubscribed_limits_explicit(self):
        self.assertIn("KVM", self.instance["environment"]["execution_environment"])
        self.assertIn("4 CPUs", self.instance["environment"]["cgroup_cpu_quota"])
        self.assertTrue(any("not independent-host replication" in x for x in self.instance["limitations"]))

    def test_reports_are_two_separate_runs_not_two_hosts(self):
        self.assertEqual([x["run"] for x in self.instance["reports"]], ["A", "B"])
        self.assertEqual(len({self.instance["environment"]["execution_environment"]}), 1)


if __name__ == "__main__":
    unittest.main()
