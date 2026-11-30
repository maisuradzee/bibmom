from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run101InfraPostMergeStatusTests(unittest.TestCase):
    def test_run101_historical_readback_and_run130_current_portfolio_are_separate(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        infra = next(x for x in portfolio["streams"] if x["id"] == "NOEMA-INFRA-001")
        detail = infra["status_detail"].casefold()
        audit = (ROOT / "docs/run-audits/2026-11-30-run-101.md").read_text(encoding="utf-8").casefold()

        self.assertIn("b045dc3e4832bfb57df80a4371a86c774afaf61b", audit)
        self.assertIn("14 commits ahead, 303 behind", audit)
        self.assertIn("protected=false", audit)
        self.assertIn("not independently reviewed", audit)

        self.assertIn("run130 exact main comparison", detail)
        self.assertIn("14 ahead / 1,487 behind", detail)
        self.assertIn("6 ahead / 1,708 behind", detail)
        self.assertIn("31 ahead / 285 behind", detail)
        self.assertNotIn("14 ahead / 303 behind", detail)


if __name__ == "__main__":
    unittest.main()
