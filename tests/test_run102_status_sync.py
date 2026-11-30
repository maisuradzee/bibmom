from __future__ import annotations
import json
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

class Run102StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        cls.portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        cls.aqua = json.loads((ROOT / "data/noema-006/groundwater-monitoring-2024-2025-crosswalk-2026-11-30.json").read_text(encoding="utf-8"))
        cls.wash = json.loads((ROOT / "data/noema-009/georgia-jmp-2024-service-ladder-2026-11-30.json").read_text(encoding="utf-8"))
        cls.arm = json.loads((ROOT / "data/noema-005/arm64-cross-run-reproducibility-2026-11-30.json").read_text(encoding="utf-8"))

    def test_latest_readme_and_status_point_to_run104(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith("## Latest research run — 2026-11-30"))
        self.assertTrue(status.startswith("## Run109 — 2026-11-30"))
        self.assertIn("## Run108 — 2026-11-30", status)
        self.assertIn("## Run105 — 2026-11-30", status)
        self.assertIn("Run103", readme)
        self.assertIn("Run103", status)
        self.assertIn("Run102 archive", readme)
        self.assertIn("Run102 archive", status)
        self.assertIn("2026-11-30-run-102.md", readme)

    def test_portfolio_remains_five_independent_streams(self):
        streams = self.portfolio["streams"]
        self.assertEqual(len(streams), 5)
        self.assertEqual({x["id"] for x in streams}, {"NOEMA-2026-006","NOEMA-2026-005","NOEMA-2026-007","NOEMA-INFRA-001","NOEMA-2026-009"})

    def test_catalogue_preserves_run102_records_without_freezing_future_count(self):
        records = self.catalogue["research"]
        by_id = {x["id"]:x for x in records}
        self.assertGreaterEqual(len(records), 60)
        self.assertEqual(sum(x["status"] == "preliminary" for x in records), len(records))
        self.assertEqual(sum(x["status"] == "published" for x in records), 0)
        self.assertEqual(by_id["NOEMA-2026-067"]["version"], "1.1")
        self.assertEqual(by_id["NOEMA-2026-068"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-069"]["status"], "preliminary")
        self.assertEqual(by_id["NOEMA-2026-070"]["status"], "preliminary")

    def test_aquasignal_snapshot_preserves_denominator_ambiguity(self):
        metrics = {x["metric_id"]:x for x in self.aqua["metrics"]}
        self.assertEqual(metrics["gw_assessed_points_2024"]["value"], 72)
        self.assertEqual(metrics["gw_wells_2024"]["value"], 66)
        self.assertEqual(metrics["gw_springs_2024"]["value"], 8)
        self.assertEqual(metrics["gw_lab_samples_2025"]["value"], 681)
        self.assertEqual(metrics["gw_lab_water_points_2025"]["value"], 74)
        self.assertTrue(all(v is False for v in self.aqua["privacy"].values()))
        self.assertTrue(all(x["status"] != "comparable" for x in self.aqua["comparisons"]))

    def test_wash_snapshot_keeps_censored_value_and_service_ladder_distinction(self):
        water = self.wash["drinking_water"]
        self.assertEqual(water["safely_managed"]["rural"], 41)
        self.assertEqual(water["safely_managed"]["urban"], 89)
        self.assertEqual(water["safely_managed"]["total"], 71)
        self.assertEqual(water["at_least_basic"]["urban"], {"operator":">","value":99})
        self.assertEqual(water["derived"]["basic_not_safely_managed_gap_pp"]["rural"]["value"], 53)
        self.assertEqual(water["derived"]["basic_not_safely_managed_gap_pp"]["urban"], {"operator":">","value":10})
        self.assertTrue(all(v is False for v in self.wash["privacy"].values()))

    def test_arm64_cross_run_inputs_are_git_blob_pinned(self):
        self.assertEqual(self.arm["total_measured_runs"], 2304)
        self.assertEqual(self.arm["accuracy_totals"]["neumaier_state"], {"correct":576,"total":576})
        self.assertEqual({x["label"] for x in self.arm["source_runs"]}, {"run52","run58","run89"})
        self.assertTrue(all(len(x["summary_git_blob_sha"]) == 40 for x in self.arm["source_runs"]))

    def test_run102_audit_contains_evidence_classes_and_owner_blocker(self):
        audit = (ROOT / "docs/run-audits/2026-11-30-run-102.md").read_text(encoding="utf-8")
        for label in ("FACT", "REPRODUCED RESULT", "INFERENCE", "HYPOTHESIS", "UNTESTED IDEA"):
            self.assertIn(label, audit)
        self.assertIn("protected=false", audit)
        self.assertIn("371 behind", audit)
        self.assertIn("RAR bytes were not retrieved", audit)
        self.assertIn("not a new benchmark execution", audit)

    def test_required_file_gate_covers_run102_artifacts(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        for path in (
            "data/noema-006/groundwater-monitoring-2024-2025-crosswalk-2026-11-30.json",
            "data/noema-009/georgia-jmp-2024-service-ladder-2026-11-30.json",
            "data/noema-005/arm64-cross-run-reproducibility-2026-11-30.json",
            "docs/run-audits/2026-11-30-run-102.md",
            "tests/test_run102_status_sync.py",
        ):
            self.assertIn(path, workflow)

if __name__ == "__main__":
    unittest.main()
