from __future__ import annotations
import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Run129StatusSyncTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.readme=(ROOT/"README.md").read_text(encoding="utf-8")
  cls.status=(ROOT/"docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
  cls.audit=(ROOT/"docs/run-audits/2026-11-30-run-129.md").read_text(encoding="utf-8")
  cls.portfolio=json.loads((ROOT/"data/research-portfolio.json").read_text(encoding="utf-8"))
  cls.catalogue=json.loads((ROOT/"data/research.json").read_text(encoding="utf-8"))
  cls.infra=json.loads((ROOT/"data/infra001/run129-main-governance-readback-2026-11-30.json").read_text(encoding="utf-8"))
  cls.aqua=json.loads((ROOT/"data/noema-006/nea-2021-2025-report-publication-access-2026-11-30.json").read_text(encoding="utf-8"))
  cls.noema005=json.loads((ROOT/"data/noema-005/c-python-all-exponent-differential-run129-2026-11-30.json").read_text(encoding="utf-8"))
 def test_run129_main_sha_and_prs(self):
  for c in (self.readme,self.status,self.audit):
   self.assertIn("Run129",c); self.assertIn("046d2b8a90246a26ddb7accf7d6b61cc400395ef",c)
   self.assertIn("PR #575",c); self.assertIn("PR #576",c)
 def test_catalogue_and_portfolio(self):
  records=self.catalogue["research"]
  self.assertEqual(len(records),80)
  self.assertEqual(sum(x["status"]=="preliminary" for x in records),80)
  self.assertEqual(sum(x["status"]=="published" for x in records),0)
  self.assertEqual(next(x for x in records if x["id"]=="NOEMA-2026-091")["status"],"preliminary")
  self.assertEqual(len(self.portfolio["streams"]),5)
  self.assertTrue(all(x["status"]=="active" for x in self.portfolio["streams"]))
 def test_aquasignal_access_is_not_overstated(self):
  self.assertEqual(self.aqua["evidence_status"],"official_link_verified_payload_unretrieved")
  self.assertTrue(self.aqua["archive"]["linked_from_official_page"])
  self.assertFalse(self.aqua["archive"]["payload_retrieved"])
  self.assertIsNone(self.aqua["archive"]["sha256"])
  self.assertFalse(self.aqua["archive"]["reuse_terms_verified"])
 def test_noema005_is_hosted_correctness_only(self):
  self.assertEqual(self.noema005["corpus"]["finite_exponent_field_count"],2047)
  self.assertEqual(self.noema005["corpus"]["total_input_arrays"],146)
  self.assertEqual(self.noema005["corpus"]["partition_executions_per_architecture"],1168)
  self.assertEqual(self.noema005["result"]["exact_accumulator_state_mismatches"],0)
  self.assertFalse(self.noema005["claims"]["physical_bare_metal_replication_claimed"])
  self.assertFalse(self.noema005["claims"]["performance_speedup_claimed"])
 def test_infra_owner_blocker_and_pages_are_explicit(self):
  self.assertEqual(self.infra["main_sha"],"046d2b8a90246a26ddb7accf7d6b61cc400395ef")
  self.assertFalse(self.infra["main_branch"]["protected"])
  self.assertEqual(self.infra["main_branch"]["repository_rulesets_count"],0)
  self.assertEqual(self.infra["conclusion"],"owner_action_required")
  self.assertIn("46449681579",self.audit)
  self.assertIn("No new Supabase project",self.audit)
  self.assertIn("No private backups",self.audit)
if __name__=="__main__": unittest.main()
