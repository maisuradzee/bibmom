from __future__ import annotations
import json, subprocess, sys, unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/infra001/run129-main-governance-readback-2026-11-30.json"
SCHEMA=ROOT/"data/infra001/run129-main-governance-readback-2026-11-30.schema.json"
SCRIPT=ROOT/"scripts/reproduce_infra001_run129_main_governance.py"
class Infra001Run129GovernanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record=json.loads(DATA.read_text(encoding="utf-8")); cls.schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
    def test_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(list(Draft202012Validator(self.schema,format_checker=FormatChecker()).iter_errors(self.record)),[])
    def test_frozen_readback_reproduces(self):
        r=subprocess.run([sys.executable,str(SCRIPT),"--check"],cwd=ROOT,check=True,capture_output=True,text=True,timeout=30)
        self.assertIn("INFRA-001 Run129 governance read-back reproduction OK",r.stdout)
    def test_held_prs_remain_diverged_and_unmerged(self):
        self.assertEqual({p["number"] for p in self.record["pull_requests"]},{429,358,558})
        self.assertTrue(all(p["state"]=="open" and not p["mergeable"] and p["merge_status"]=="diverged" for p in self.record["pull_requests"]))
        self.assertFalse(self.record["actions_taken"]["rebased"]); self.assertFalse(self.record["actions_taken"]["force_pushed"])
        self.assertFalse(self.record["actions_taken"]["merged_any_held_pr"])
    def test_comment_is_not_an_approval(self):
        p=next(x for x in self.record["pull_requests"] if x["number"]==558)
        self.assertEqual([x["state"] for x in p["reviews"]],["COMMENTED"])
        self.assertFalse(any(x["state"]=="APPROVED" for x in p["reviews"]))
    def test_main_protection_gap_is_explicit(self):
        m=self.record["main_branch"]
        self.assertFalse(m["protected"]); self.assertFalse(m["protection_enabled"])
        self.assertEqual(m["required_checks_enforcement"],"off"); self.assertEqual(m["repository_rulesets_count"],0)
        self.assertEqual(m["classic_protection_endpoint_access"],"forbidden_403")
if __name__=="__main__": unittest.main()
