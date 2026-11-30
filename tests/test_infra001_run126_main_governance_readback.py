from __future__ import annotations
import copy
import unittest
from jsonschema import Draft202012Validator
from scripts.reproduce_infra001_run126_main_governance_readback import load_snapshot, reproduce

class Run126GovernanceReadbackTests(unittest.TestCase):
    def test_frozen_snapshot_reproduces_exact_comparisons(self):
        result = reproduce()
        self.assertTrue(result["result"].startswith("PASS:"))
        self.assertEqual(result["main_sha"], "51a15957b1a5bf8b2821945bfd913c2173d09014")
        self.assertEqual(result["pull_requests"][429]["behind"], 1318)
        self.assertEqual(result["pull_requests"][358]["behind"], 1539)
        self.assertEqual(result["pull_requests"][558]["behind"], 116)

    def test_mergeable_false_and_divergence_keep_all_prs_held(self):
        snapshot, _ = load_snapshot()
        for item in snapshot["pull_requests"]:
            self.assertEqual(item["compare"]["status"], "diverged")
            self.assertFalse(item["mergeable"])
            self.assertEqual(item["decision"], "hold_unmerged")

    def test_main_protection_gap_is_explicit(self):
        snapshot, _ = load_snapshot()
        self.assertFalse(snapshot["main_branch"]["protected"])
        self.assertFalse(snapshot["main_branch"]["protection_enabled"])
        self.assertEqual(snapshot["main_branch"]["required_status_checks_enforcement"], "off")
        self.assertEqual(snapshot["main_branch"]["rulesets_count"], 0)
        self.assertEqual(snapshot["main_branch"]["detailed_classic_protection_endpoint_http_status"], 403)

    def test_mutating_any_diverged_pr_to_merge_is_rejected_by_schema(self):
        snapshot, schema = load_snapshot()
        mutated = copy.deepcopy(snapshot)
        mutated["pull_requests"][1]["decision"] = "merge"
        with self.assertRaises(Exception):
            Draft202012Validator(schema).validate(mutated)

if __name__ == "__main__":
    unittest.main()
