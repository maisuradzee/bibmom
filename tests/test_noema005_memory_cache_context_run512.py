from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_noema005_memory_cache_context_run512 import (
    DEFAULT_REPORT,
    DEFAULT_SUMMARY,
    build_summary,
    cpuset_count,
    parse_cache_size,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "data/noema-005/run112-memory-cache-context-2026-11-30-b.schema.json"


class Noema005MemoryCacheContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.expected = json.loads(DEFAULT_SUMMARY.read_text(encoding="utf-8"))
        cls.raw = DEFAULT_REPORT.read_bytes()
        cls.report = json.loads(cls.raw)
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_frozen_cache_context_reproduces_exactly(self):
        self.assertEqual(build_summary(self.report, self.raw), self.expected)

    def test_frozen_summary_matches_closed_schema(self):
        self.assertEqual(list(self.validator.iter_errors(self.expected)), [])

    def test_cache_size_parser_uses_binary_units(self):
        self.assertEqual(parse_cache_size("491520K"), 503316480)
        self.assertIsNone(parse_cache_size("unknown"))

    def test_cpu_set_parser_counts_ranges(self):
        self.assertEqual(cpuset_count("0-3"), 4)
        self.assertEqual(cpuset_count("0-2,5"), 4)
        self.assertIsNone(cpuset_count("bad"))

    def test_working_set_is_smaller_than_reported_l3(self):
        cache_bytes = parse_cache_size(self.report["provenance"]["l3_cache_size"])
        expected_ratio = self.report["input"]["bytes"] / cache_bytes
        self.assertEqual(self.expected["working_set_classification"], "smaller_than_reported_l3")
        self.assertAlmostEqual(self.expected["working_set_to_reported_l3_ratio"], expected_ratio)
        self.assertTrue(self.expected["cache_resident_possible"])
        self.assertIn(self.report["provenance"]["l3_cache_size"], self.expected["limitations"][0])

    def test_cache_limit_is_not_copied_from_the_first_runner(self):
        self.assertNotIn("480 MiB", self.expected["limitations"][0])
        self.assertIn("266240K", self.expected["limitations"][0])

    def test_no_dram_bandwidth_claim_is_permitted(self):
        self.assertFalse(self.expected["hardware_dram_bandwidth_claim_permitted"])
        self.assertTrue(any("not DRAM bandwidth" in x for x in self.expected["limitations"]))

    def test_eight_workers_are_marked_oversubscribed(self):
        self.assertTrue(self.expected["eight_worker_oversubscribed"])
        self.assertEqual(self.expected["effective_cpuset_cpu_count"], 4)


if __name__ == "__main__":
    unittest.main()
