from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/pr87-readback-run115-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/pr87-readback-run115-2026-11-30.schema.json"


class NOEMA005PR87ReadbackRun115Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])

    def test_compare_is_pinned_to_exact_current_main(self):
        self.assertEqual(self.record["main_sha"], "27b9b9e6269789197f1309fb024c706739b8252c")
        self.assertEqual(self.record["compare"]["base_sha"], self.record["main_sha"])
        self.assertEqual(self.record["compare"]["head_sha"], self.record["pull_request"]["head_sha"])
        self.assertEqual(self.record["compare"]["merge_base_sha"], "8a69e6d91a6151f61ace784e1d3161833ce4c94b")

    def test_diverged_draft_without_reviews_fails_closed(self):
        pr = self.record["pull_request"]
        self.assertTrue(pr["draft"])
        self.assertFalse(pr["merged"])
        self.assertFalse(pr["mergeable"])
        self.assertEqual(pr["submitted_reviews"], 0)
        self.assertEqual((self.record["compare"]["ahead_by"], self.record["compare"]["behind_by"]), (25, 1747))
        self.assertEqual(self.record["decision"], "do_not_merge_or_rebase")

    def test_no_binary_payload_or_benchmark_result_is_claimed(self):
        boundary = self.record["evidence_boundary"].lower()
        self.assertIn("binary artifact contents", boundary)
        self.assertIn("numerical correctness", boundary)


if __name__ == "__main__":
    unittest.main()
