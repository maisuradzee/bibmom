from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run136StatusSyncTests(unittest.TestCase):
    def test_five_active_streams_and_required_metadata(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        required = {"id", "problem", "research_question", "human_benefit", "hypothesis",
                    "methodology", "sources", "data_needs", "risks", "status",
                    "next_step", "success_metrics"}
        for stream in portfolio["streams"]:
            self.assertEqual(stream["status"], "active")
            self.assertTrue(required.issubset(stream))
            self.assertTrue(stream["success_metrics"])
        ids = {stream["id"] for stream in portfolio["streams"]}
        self.assertEqual(ids, {"NOEMA-2026-094", "NOEMA-2026-005", "NOEMA-2026-007",
                               "NOEMA-INFRA-001", "NOEMA-2026-095"})

    def test_noema005_run135_gate_and_noema009_source_boundary(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        n5 = next(s for s in portfolio["streams"] if s["id"] == "NOEMA-2026-005")
        for term in ("Protocol revision 3", "OMP_WAIT_POLICY=PASSIVE",
                     "physical x86-64/ARM64", "alternate compiler/OpenMP runtime"):
            self.assertIn(term, n5["next_step"])
        n9 = next(s for s in portfolio["streams"] if s["id"] == "NOEMA-2026-095")
        self.assertIn("54 countries", n9["next_step"])
        self.assertIn("40% of the global population", n9["next_step"])
        self.assertIn("XLSX remains unretrieved", n9["next_step"])

    def test_catalogue_remains_preliminary(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(x["status"] == "preliminary" for x in catalogue["research"]), 83)
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)

    def test_readme_status_and_audit_match_exact_main(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        audit = (ROOT / "docs/run-audits/2026-11-30-run-136.md").read_text(encoding="utf-8")
        for content in (readme, status, audit):
            self.assertIn("Run136", content)
            self.assertIn("bbf33623a5dab53a80dffd35ece30b2145cddd46", content)
            self.assertIn("PR #591", content)
        for classification in ("FACT", "REPRODUCED RESULT", "INFERENCE", "HYPOTHESIS", "UNTESTED IDEA"):
            self.assertIn(classification, audit)
        self.assertIn("QULUP", audit)
        self.assertIn("81 Preliminary / 0 Published", audit)


if __name__ == "__main__":
    unittest.main()
