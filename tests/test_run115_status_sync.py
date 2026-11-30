from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MAIN = "035a0b16be2631e5bd32f9a01dc673ccf7fbb496"


class Run115StatusSyncTests(unittest.TestCase):
    def test_portfolio_has_five_active_streams_and_catalogue_stays_preliminary(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        self.assertEqual(len(portfolio["streams"]), 5)
        self.assertTrue(all(x["status"] == "active" for x in portfolio["streams"]))
        self.assertGreaterEqual(sum(x["status"] == "preliminary" for x in catalogue["research"]), 76)
        self.assertIn("NOEMA-2026-079", {x["id"] for x in catalogue["research"]})
        self.assertIn("NOEMA-2026-080", {x["id"] for x in catalogue["research"]})
        self.assertIn("NOEMA-2026-081", {x["id"] for x in catalogue["research"]})
        self.assertIn("NOEMA-2026-082", {x["id"] for x in catalogue["research"]})
        self.assertIn("NOEMA-2026-083", {x["id"] for x in catalogue["research"]})
        self.assertEqual(sum(x["status"] == "published" for x in catalogue["research"]), 0)

    def test_current_legacy_pr_readbacks_validate_and_fail_closed(self):
        schema = json.loads((ROOT / "data/infra001/pr-readback-current-main.schema.json").read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        cases = [
            ("data/infra001/pr429-readback-run115-2026-11-30.json", 429, 14, 964),
            ("data/noema005/pr87-readback-run115-2026-11-30.json", 87, 25, 1760),
        ]
        for path, number, ahead, behind in cases:
            item = json.loads((ROOT / path).read_text(encoding="utf-8"))
            validator.validate(item)
            self.assertEqual(item["main_sha"], MAIN)
            self.assertEqual(item["pull_request"]["number"], number)
            self.assertIsNone(item["pull_request"]["mergeable"])
            self.assertEqual(item["pull_request"]["mergeable_state"], "unknown")
            self.assertEqual(item["compare"]["base_sha"], MAIN)
            self.assertEqual((item["compare"]["ahead_by"], item["compare"]["behind_by"]), (ahead, behind))
            self.assertEqual(item["compare"]["status"], "diverged")
            self.assertEqual(item["decision"], "do_not_merge_or_rebase")

    def test_run115_report_and_project_status_keep_all_streams_and_limits(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-115.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for value in ("NOEMA-005", "AquaSignal", "NOEMA-007", "NOEMA-009", "INFRA-001", "035a0b16be2631e5bd32f9a01dc673ccf7fbb496"):
            self.assertIn(value, audit)
        self.assertIn("## Run115 — 2026-11-30", status)
        self.assertIn("## Run115 — 2026-11-30", readme)
        self.assertIn("not bare-metal evidence", audit)
        self.assertIn("not elapsed", audit)
        self.assertIn("no non-submission", audit.lower())
        self.assertIn("Pages deploy", audit)


if __name__ == "__main__":
    unittest.main()
