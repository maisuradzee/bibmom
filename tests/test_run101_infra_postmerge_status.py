from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Run101InfraPostMergeStatusTests(unittest.TestCase):
    def test_portfolio_records_current_and_historical_pr429_distances(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        infra = next(x for x in portfolio["streams"] if x["id"] == "NOEMA-INFRA-001")
        detail = infra["status_detail"].casefold()
        self.assertIn("b2bbd487deb4b2dc2c5547986733a12a5fb4314b", detail)
        self.assertIn("14 ahead / 336 behind", detail)
        self.assertIn("14 ahead / 303 behind", detail)
        self.assertIn("14 ahead / 275 behind", detail)
        self.assertIn("protected=false", detail)
        self.assertIn("independent security review", detail)


if __name__ == "__main__":
    unittest.main()
