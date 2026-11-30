from __future__ import annotations

import json
import unittest
from pathlib import Path

from scripts.reproduce_noema005_openmp_wait_policy_local import reproduce


class Noema005OpenMPWaitPolicyTests(unittest.TestCase):
    def test_catalogue_registers_preliminary_study_088(self):
        root = Path(__file__).resolve().parents[1]
        catalogue = json.loads((root / "data/research.json").read_text(encoding="utf-8"))
        study = next(item for item in catalogue["research"] if item["id"] == "NOEMA-2026-088")
        self.assertEqual(study["status"], "preliminary")
        self.assertEqual(study["version"], "1.0")

    def test_portfolio_pins_current_openmp_61_specification(self):
        root = Path(__file__).resolve().parents[1]
        portfolio = json.loads((root / "data/research-portfolio.json").read_text(encoding="utf-8"))
        stream = next(item for item in portfolio["streams"] if item["id"] == "NOEMA-2026-005")
        source = next(item for item in stream["sources"] if item["url"] == "https://www.openmp.org/spec-html/6.1/openmpsu20.html")
        self.assertEqual(source["publication_date"], "2026-11")
        self.assertIn("may or may not abide", source["note"])

    def test_frozen_local_probe_reproduces(self):
        result = reproduce()
        self.assertEqual(result["ACTIVE"]["n"], 10)
        self.assertEqual(result["PASSIVE"]["n"], 10)
        self.assertGreater(result["ACTIVE"]["median_process_wall_ratio"], 3.0)
        self.assertLess(result["PASSIVE"]["median_process_wall_ratio"], 1.02)

    def test_main_thread_clock_remains_near_wall_time(self):
        result = reproduce()
        self.assertAlmostEqual(result["ACTIVE"]["median_main_thread_wall_ratio"], 1.0, delta=0.02)
        self.assertAlmostEqual(result["PASSIVE"]["median_main_thread_wall_ratio"], 1.0, delta=0.02)


