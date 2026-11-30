from __future__ import annotations
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CATALOGUE=ROOT/"data/research.json"
PORTFOLIO=ROOT/"data/research-portfolio.json"
README=ROOT/"README.md"
STATUS=ROOT/"docs/PROJECT_STATUS.md"
AUDIT=ROOT/"docs/run-audits/2026-11-30-run-116.md"
AQUA=ROOT/"data/aquasignal/monitoring-plan-2027-decree447-2026-11-30.json"
ORDER=ROOT/"data/noema-005/memory-working-set-order-protocol-2026-11-30.json"
WASH=ROOT/"data/noema-009/wash-fit-2025-systematic-review-evidence.json"

class Run116StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue=json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.portfolio=json.loads(PORTFOLIO.read_text(encoding="utf-8"))
        cls.aqua=json.loads(AQUA.read_text(encoding="utf-8"))
        cls.order=json.loads(ORDER.read_text(encoding="utf-8"))
        cls.wash=json.loads(WASH.read_text(encoding="utf-8"))
        cls.readme=README.read_text(encoding="utf-8")
        cls.status=STATUS.read_text(encoding="utf-8")
        cls.audit=AUDIT.read_text(encoding="utf-8")

    def test_catalogue_remains_preliminary_and_none_published(self):
        records=self.catalogue["research"]
        self.assertGreaterEqual(len(records),76)
        self.assertEqual(sum(x["status"]=="preliminary" for x in records),len(records))
        self.assertEqual(sum(x["status"]=="published" for x in records),0)

    def test_three_new_studies_are_catalogued(self):
        ids={x["id"] for x in self.catalogue["research"]}
        self.assertTrue({"NOEMA-2026-080","NOEMA-2026-081","NOEMA-2026-082","NOEMA-2026-083"}.issubset(ids))

    def test_five_active_portfolio_streams(self):
        streams=self.portfolio["streams"]
        self.assertEqual(len(streams),5)
        self.assertTrue(all(s["status"]=="active" for s in streams))
        self.assertTrue(all(s["last_reviewed"]=="2026-11-30" for s in streams))

    def test_aquasignal_deadline_is_not_yet_due_and_unverified(self):
        plan=self.aqua["annual_plan"]
        self.assertEqual(plan["submission_deadline"],"2026-12-01")
        self.assertEqual(plan["deadline_state"],"not_yet_due")
        self.assertEqual(plan["submission_status"],"not_verified")
        self.assertEqual(plan["ministerial_approval_status"],"not_verified")
        self.assertEqual(plan["publication_status"],"not_verified")
        self.assertEqual(plan["implementation_status"],"not_verified")

    def test_noema005_scheduler_is_integrated_but_not_performance_benchmarked(self):
        implementation=self.order["implementation_status"]
        self.assertEqual(implementation["native_c_runner_integration"],"implemented_and_smoke_tested")
        self.assertEqual(implementation["benchmark_execution"],"native_smoke_test_only")
        self.assertFalse(self.order["interpretation"]["causal_or_performance_claim_permitted"])

    def test_wash_fit_evidence_boundary_is_preserved(self):
        evidence=self.wash["review"]["evidence_reporting"]
        self.assertEqual(evidence["directly_measured_impacts"],0)
        self.assertEqual(evidence["rigorous_control_groups"],0)
        self.assertFalse(self.wash["interpretation"]["causal_effect_claim_permitted"])

    def test_readme_and_project_status_include_run116(self):
        for content in (self.readme,self.status):
            self.assertIn("Run116",content)
            self.assertIn("NOEMA-2026-080",content)
            self.assertIn("NOEMA-2026-081",content)
            self.assertIn("NOEMA-2026-082",content)
            self.assertIn("72 Preliminary",content)

    def test_audit_records_merged_prs_ci_and_governance_blocker(self):
        for token in ("PR #535","PR #538","PR #539","46370803547","46370803560","mergeable=false","protected=false","PR #87"):
            self.assertIn(token,self.audit)

if __name__=="__main__":
    unittest.main()
