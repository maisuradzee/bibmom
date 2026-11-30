from __future__ import annotations
import copy
import unittest
from jsonschema import Draft202012Validator
from scripts.reproduce_infra001_run128_main_governance_readback import load_snapshot, reproduce
class Run128GovernanceReadbackTests(unittest.TestCase):
    def test_frozen_snapshot_reproduces_exact_live_readback(self):
        result = reproduce()
        self.assertEqual(result["status"], "REPRODUCED_RESULT")
        self.assertEqual(result["main_sha"], "625274fd0b38765f8aced22ae1a300ae59a27010")
        self.assertEqual(result["pull_requests"][429]["behind"], 1380)
        self.assertEqual(result["pull_requests"][358]["behind"], 1601)
        self.assertEqual(result["pull_requests"][558]["behind"], 178)
    def test_main_pr_only_protection_is_not_enabled(self):
        snapshot, _ = load_snapshot()
        main = snapshot["main_branch"]
        self.assertFalse(main["protected"])
        self.assertFalse(main["protection_enabled"])
        self.assertEqual(main["required_status_checks_enforcement"], "off")
        self.assertEqual(main["rulesets_count"], 0)
    def test_mergeable_true_does_not_override_stale_draft_policy(self):
        snapshot, _ = load_snapshot()
        pr = next(p for p in snapshot["pull_requests"] if p["number"] == 358)
        self.assertTrue(pr["mergeable"])
        self.assertTrue(pr["draft"])
        self.assertEqual(pr["compare"]["status"], "diverged")
        self.assertEqual(pr["decision"], "hold_unmerged")
    def test_comment_review_is_not_an_approval(self):
        snapshot, _ = load_snapshot()
        pr = next(p for p in snapshot["pull_requests"] if p["number"] == 558)
        self.assertEqual([r["state"] for r in pr["submitted_reviews"]], ["COMMENTED"])
        self.assertEqual(pr["decision"], "hold_unmerged")
    def test_schema_rejects_any_merge_decision_for_diverged_snapshot(self):
        snapshot, schema = load_snapshot()
        changed = copy.deepcopy(snapshot)
        changed["pull_requests"][1]["decision"] = "merge"
        with self.assertRaises(Exception):
            Draft202012Validator(schema).validate(changed)
if __name__ == "__main__":
    unittest.main()
