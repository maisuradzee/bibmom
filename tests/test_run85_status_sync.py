from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Run85StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = (ROOT / "docs/run-audits/2026-11-29-run-85.md").read_text(encoding="utf-8")
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.project_status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        cls.portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        cls.portfolio_schema = json.loads((ROOT / "data/research-portfolio.schema.json").read_text(encoding="utf-8"))
        cls.catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        cls.streams = {item["id"]: item for item in cls.portfolio["streams"]}

    def test_portfolio_schema_preserves_original_streams_and_allows_new_discovery(self):
        Draft202012Validator(self.portfolio_schema).validate(self.portfolio)
        original_streams = {"NOEMA-2026-006", "NOEMA-2026-005", "NOEMA-2026-007", "NOEMA-INFRA-001"}
        self.assertTrue(original_streams.issubset(set(self.streams)))
        self.assertGreaterEqual(len(self.streams), 4)
        self.assertLessEqual(len(self.streams), 5)
        self.assertTrue(all(item["status"] == "active" for item in self.portfolio["streams"]))

    def test_catalogue_remains_preliminary_until_independent_review(self):
        records = self.catalogue["research"]
        self.assertGreaterEqual(len(records), 42)
        self.assertTrue(all(record["status"] == "preliminary" for record in records))
        record_ids = {record["id"] for record in records}
        self.assertTrue({"NOEMA-2026-046", "NOEMA-2026-047"}.issubset(record_ids))
        accessible = next(record for record in records if record["id"] == "NOEMA-2026-047")
        self.assertIn("6,342", accessible["summary"])
        self.assertIn("არა საქართველოს შეფასება", accessible["summary"])

    def test_run85_sha_and_exact_head_checks_are_recorded(self):
        for document in (self.audit, self.readme, self.project_status):
            self.assertIn("70be78de875a5330224eb82d1bfbc1630ea9f616", document)
        self.assertIn("d5ab79246084692a1cfeaa32e112d521618ccb19", document)
        self.assertIn("a0a1f2e0bcd5586f8d6958158719cd59741f78a2", self.audit)
        self.assertIn("46244421699", self.audit)
        self.assertIn("46244421737", self.audit)
        self.assertIn("46244421656", self.audit)

    def test_aquasignal_historical_denominators_and_evidence_boundary_are_preserved(self):
        detail = self.streams["NOEMA-2026-006"]["status_detail"].casefold()
        self.assertIn("750", detail)
        self.assertIn("694", detail)
        self.assertIn("129", detail)
        self.assertIn("not laboratory", detail)
        self.assertIn("self-reported", detail)

    def test_noema007_is_not_promoted_to_cross_level_or_causal_result(self):
        detail = self.streams["NOEMA-2026-007"]["status_detail"].casefold()
        self.assertIn("appendix c", detail)
        self.assertIn("not a new sample", detail)
        self.assertIn("cross-level", detail)

    def test_infra_blocker_and_post_merge_deployment_uncertainty_are_explicit(self):
        detail = self.streams["NOEMA-INFRA-001"]["status_detail"].casefold()
        self.assertIn("protected=false", detail)
        self.assertIn("not re-read", detail)
        self.assertIn("pr #358", detail)
        self.assertIn("main has 135 commits not present in pr #358", detail)
        self.assertIn("pr #358 has 6 commits not present in main", detail)
        self.assertIn("39 open prs after pr #407 merged", detail)
        self.assertIn("final main is d5ab79246084692a1cfeaa32e112d521618ccb19", detail)
        self.assertIn("main has 142 commits not present in pr #358", detail)
        self.assertIn("post-merge limitation", self.audit.casefold())
        self.assertIn("pages is not marked updated", self.audit.casefold())


if __name__ == "__main__":
    unittest.main()
