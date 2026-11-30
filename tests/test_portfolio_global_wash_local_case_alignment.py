from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PortfolioGlobalWashLocalCaseAlignmentTests(unittest.TestCase):
    def test_noema095_remains_global_wash_and_065_is_separate_local_case(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        streams = {x["id"]: x for x in portfolio["streams"]}
        global_wash = streams["NOEMA-2026-095"]
        self.assertIn("JMP", global_wash["next_step"])
        self.assertIn("GLAAS", global_wash["next_step"])
        self.assertIn("NOEMA-2026-065", global_wash["next_step"])
        self.assertIn("global WASH", global_wash["status_detail"])
        local = next(x for x in catalogue["research"] if x["id"] == "NOEMA-2026-065")
        self.assertIn("Bakuriani", local["title"])
        self.assertIn("wastewater", local["title"].casefold())


if __name__ == "__main__":
    unittest.main()
