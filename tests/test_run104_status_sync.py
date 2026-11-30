from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from noema_core.aquasignal_plan_evidence import evaluate_plan_evidence
import reproduce_noema005_superaccumulator as accumulator_repro


class Run104StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        cls.portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        cls.plan = json.loads((ROOT / "data/noema-006/decree447-2027-plan-evidence.json").read_text(encoding="utf-8"))
        cls.plan_schema = json.loads((ROOT / "data/noema-006/decree447-2027-plan-evidence.schema.json").read_text(encoding="utf-8"))
        cls.accumulator = json.loads((ROOT / "data/noema-005/fixed-point-superaccumulator-prototype-2026-11-30.json").read_text(encoding="utf-8"))
        cls.accumulator_schema = json.loads((ROOT / "data/noema-005/fixed-point-superaccumulator-prototype-2026-11-30.schema.json").read_text(encoding="utf-8"))
        cls.infra = json.loads((ROOT / "data/infra-001/run104-postmerge-pr429-audit.json").read_text(encoding="utf-8"))
        cls.infra_schema = json.loads((ROOT / "data/infra-001/run104-postmerge-pr429-audit.schema.json").read_text(encoding="utf-8"))

    def test_readme_and_project_status_identify_run104_and_exact_main(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        # This test protects the historical Run104 record. Newer run reports
        # are intentionally prepended, so the historical entry must be found
        # rather than required to remain the first document heading.
        self.assertIn("## Run104 archive — 2026-11-30", readme)
        self.assertIn("## Run104 archive — 2026-11-30", status)
        self.assertIn("## Run108 — 2026-11-30", status)
        self.assertIn("## Run105 — 2026-11-30", status)
        for text in (readme, status):
            self.assertIn("c4506de40cb33c8096549c49902b06bc9b1e2338", text)
            self.assertIn("Run103 archive", text)
            self.assertIn("Run102 archive", text)
            self.assertIn("NOEMA-2026-071", text)
            self.assertIn("NOEMA-2026-072", text)
            self.assertIn("Pages", text)
        self.assertIn("#486", readme)
        self.assertIn("#487", readme)
        self.assertIn("#488", readme)

    def test_portfolio_remains_five_streams_and_catalogue_is_append_only(self):
        streams = self.portfolio["streams"]
        self.assertEqual(len(streams), 5)
        records = self.catalogue["research"]
        by_id = {x["id"]: x for x in records}
        # The catalogue is append-only; future studies must not invalidate
        # the historical Run104 status assertions by changing a frozen total.
        self.assertEqual(len(records), len(by_id))
        self.assertGreaterEqual(len(records), 62)
        self.assertEqual(sum(x["status"] == "preliminary" for x in records), len(records))
        self.assertEqual(sum(x["status"] == "published" for x in records), 0)
        self.assertEqual(by_id["NOEMA-2026-071"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-072"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-074"]["status"], "preliminary")
        if "NOEMA-2026-073" in by_id:
            self.assertEqual(by_id["NOEMA-2026-073"]["status"], "preliminary")
        self.assertEqual({x["id"] for x in streams}, {
            "NOEMA-2026-006", "NOEMA-2026-005", "NOEMA-2026-007",
            "NOEMA-INFRA-001", "NOEMA-2026-009"
        })

    def test_decree447_plan_evidence_snapshot_and_deadline_boundary(self):
        jsonschema.validate(self.plan, self.plan_schema)
        result = evaluate_plan_evidence(self.plan, "2026-11-30")
        self.assertEqual(result["deadline_state"], "upcoming")
        self.assertEqual(result["submission_result"], "submission_unverified_deadline_upcoming")
        self.assertFalse(result["non_submission_inferred"])
        self.assertEqual(set(result["milestone_states"].values()), {"unverified"})

    def test_fixed_point_accumulator_frozen_result_reproduces(self):
        jsonschema.validate(self.accumulator, self.accumulator_schema)
        self.assertEqual(accumulator_repro.reproduce(), self.accumulator)
        self.assertEqual(self.accumulator["cancellation_fixture"]["permutations"], 24)
        self.assertEqual(self.accumulator["deterministic_fraction_comparisons"]["exact_matches"], 500)
        self.assertFalse(self.accumulator["performance_benchmarked"])
        self.assertFalse(self.accumulator["bare_metal_benchmarked"])

    def test_infra001_pr429_current_main_snapshot_is_exact_and_unmergeable(self):
        jsonschema.validate(self.infra, self.infra_schema)
        self.assertEqual(self.infra["main_sha"], "c4506de40cb33c8096549c49902b06bc9b1e2338")
        pr = self.infra["pull_request"]
        self.assertEqual((pr["ahead_by"], pr["behind_by"]), (14, 453))
        self.assertEqual(pr["head_sha"], "0b2116c3c6109b398ac5ee450e8ae32dd79c5039")
        self.assertEqual(pr["merge_base_sha"], "50aac5e905fcf09b13c433acd82824d56c5d9231")
        self.assertFalse(pr["mergeable"])
        self.assertFalse(self.infra["branch_protection"]["current_owner_readback_available"])
        self.assertEqual(self.infra["decision"], "keep_open_unmerged")

    def test_run104_audit_preserves_evidence_classes_and_pages_boundary(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-104.md").read_text(encoding="utf-8")
        for label in ("FACT", "REPRODUCED RESULT", "INFERENCE", "HYPOTHESIS", "UNTESTED IDEA"):
            self.assertIn(label, audit)
        self.assertIn("Pages", audit)
        self.assertIn("not claimed updated", audit)
        self.assertIn("14 ahead / 453 behind", audit)
        self.assertIn("HYPOTHESIS", audit)
        self.assertIn("UNTESTED IDEA", audit)

    def test_ci_requires_run104_artifacts_and_focused_test(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        for path in (
            "docs/run-audits/2026-11-30-run-104.md",
            "data/infra-001/run104-pr429-audit.json",
            "data/infra-001/run104-postmerge-pr429-audit.json",
            "data/infra-001/run104-postmerge-pr429-audit.schema.json",
            "docs/run-audits/2026-11-30-run-104-infra001-postmerge.md",
            "data/noema-006/decree447-2027-plan-evidence.json",
            "data/noema-005/fixed-point-superaccumulator-prototype-2026-11-30.json",
            "tests/test_run104_status_sync.py",
        ):
            self.assertIn(path, workflow)
        self.assertIn("test_run104_status_sync.py", workflow)


if __name__ == "__main__":
    unittest.main()
