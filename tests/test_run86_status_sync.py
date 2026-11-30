from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run86StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = (ROOT / "docs/run-audits/2026-11-29-run-86.md").read_text(encoding="utf-8")
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        cls.catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        cls.portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))

    def test_three_to_five_active_streams_and_current_preliminary_catalogue(self):
        self.assertGreaterEqual(len(self.portfolio["streams"]), 3)
        self.assertLessEqual(len(self.portfolio["streams"]), 5)
        records = self.catalogue["research"]
        self.assertGreaterEqual(len(records), 43)
        self.assertTrue(all(item["status"] == "preliminary" for item in records))
        record_ids = {item["id"] for item in records}
        self.assertTrue({"NOEMA-2026-046", "NOEMA-2026-047", "NOEMA-2026-048", "NOEMA-2026-049"}.issubset(record_ids))
        stream_ids = {item["id"] for item in self.portfolio["streams"]}
        self.assertTrue({"NOEMA-2026-094", "NOEMA-2026-005", "NOEMA-2026-007", "NOEMA-2026-095", "NOEMA-INFRA-001"}.issubset(stream_ids))
        self.assertIn("35b52584a35eeb146b26f032446b8e017fcf8a5e", self.readme)
        self.assertIn("46248547619", self.readme)

    def test_run86_status_is_present_in_both_project_documents(self):
        for document in (self.readme, self.status, self.audit):
            self.assertIn("Run86", document)
            self.assertIn("NOEMA-2026-046", document)
            self.assertIn("NOEMA-2026-047", document)
            self.assertIn("Published", document)

    def test_aquasignal_denominator_and_matrix_guardrails_are_explicit(self):
        for document in (self.readme, self.status, self.audit):
            self.assertIn("72", document)
            self.assertIn("394", document)
            self.assertIn("42", document)
            self.assertIn("not independent", document.casefold())
            self.assertIn("not retrieved", document.casefold())

    def test_noema007_is_synthetic_and_non_causal(self):
        for document in (self.readme, self.status, self.audit):
            self.assertIn("synthetic", document.casefold())
            self.assertIn("causal", document.casefold())
            self.assertTrue("not georgian" in document.casefold() or "no georgian" in document.casefold())

    def test_infra_owner_blocker_is_preserved(self):
        detail = next(s for s in self.portfolio["streams"] if s["id"] == "NOEMA-INFRA-001")["status_detail"].casefold()
        self.assertIn("protected=false", detail)
        self.assertIn("pr #429", detail)
        self.assertIn("14 ahead / 275 behind", detail)
        self.assertIn("mergeable=false", detail)
        self.assertIn("independent security review", detail)
        self.assertIn("not re-read", detail)


if __name__ == "__main__":
    unittest.main()
