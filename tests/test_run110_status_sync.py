from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


class Run110StatusSyncTests(unittest.TestCase):
    def test_readme_status_and_audit_are_current(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        audit = (ROOT / "docs/run-audits/2026-11-30-run-110.md").read_text(encoding="utf-8")
        # Run110 is a historical section. Newer runs must appear first in README
        # without making the Run110 evidence disappear or freezing it in the top slice.
        self.assertIn("### Run113 — direct portal-history evidence", readme[:4000])
        self.assertIn("### Run110 — accessible emergency-contact scope", readme)
        self.assertTrue(readme.index("### Run113") < readme.index("### Run112") < readme.index("### Run110"))
        self.assertTrue(status.startswith("## Run110 — 2026-11-30"))
        self.assertIn("NOEMA-2026-077", audit)
        self.assertIn("NOEMA-2026-078", audit)
        self.assertIn("675 behind", audit)
        self.assertIn("32,000 measured configuration-runs", audit)

    def test_five_active_streams_and_68_preliminary_records(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        self.assertTrue(all(x["status"] == "active" for x in portfolio["streams"]))
        # Keep the Run110 baseline records present without freezing future catalogue growth.
        self.assertGreaterEqual(len(catalogue["research"]), 68)
        self.assertEqual(sum(x["status"] == "preliminary" for x in catalogue["research"]), len(catalogue["research"]))
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)
        by_id = {x["id"]: x for x in catalogue["research"]}
        self.assertEqual(by_id["NOEMA-2026-077"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-078"]["status"], "preliminary")

    def test_portfolio_streams_retain_required_research_fields(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        required = {
            "id", "title", "pillars", "stage", "problem", "research_question",
            "human_benefit", "hypothesis", "methodology", "sources", "data_needs",
            "risks", "blockers", "status", "status_detail", "next_step",
            "success_metrics", "last_reviewed",
        }
        for stream in portfolio["streams"]:
            self.assertTrue(required.issubset(stream), stream["id"])

    def test_governance_snapshot_matches_closed_schema_and_owner_blocker(self):
        data_path = ROOT / "data/infra-001/run110-governance-readback-2026-11-30.json"
        schema_path = ROOT / "data/infra-001/run110-governance-readback-2026-11-30.schema.json"
        data = json.loads(data_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)
        self.assertFalse(data["branch_protection"]["branch_api_protected"])
        self.assertEqual(data["branch_protection"]["repository_rulesets_count"], 0)
        self.assertEqual(data["pull_request_429"]["ahead_by"], 14)
        self.assertEqual(data["pull_request_429"]["behind_by"], 675)
        self.assertEqual(data["decision"], "keep_pr429_open_unmerged")
        self.assertTrue(all(x["merged"] for x in data["run110_pr_merges"]))
        self.assertTrue(data["status_sync_pr"]["merged"])
        self.assertTrue(data["main_ci"]["pages_deployment"]["verified"])
        self.assertFalse(data["settings_mutated"])

    def test_exact_main_sha_is_used_for_final_ci_and_pages(self):
        data = json.loads((ROOT / "data/infra-001/run110-governance-readback-2026-11-30.json").read_text(encoding="utf-8"))
        expected = "d70c7ee5d2f88b37ff6e16b195a70124ffd1570e"
        self.assertEqual(data["main"]["sha"], expected)
        for item in (data["main_ci"]["quality"], data["main_ci"]["wrp"], data["main_ci"]["pages_deployment"]):
            self.assertEqual(item["head_sha"], expected)
            self.assertEqual(item["conclusion"], "success")


if __name__ == "__main__":
    unittest.main()
