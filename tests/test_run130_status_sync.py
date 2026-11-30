from __future__ import annotations
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data" / "research.json"
PORTFOLIO = ROOT / "data" / "research-portfolio.json"
README = ROOT / "README.md"
STATUS = ROOT / "docs" / "PROJECT_STATUS.md"
AUDIT = ROOT / "docs" / "run-audits" / "2026-11-30-run-130.md"
AQUA = ROOT / "data" / "noema-006" / "water-monitoring-plan-milestones-2027-run130-2026-11-30.json"
RESULT = ROOT / "data" / "noema-005" / "mantissa-tie-adversarial-result-run130-2026-11-30.json"
REPRODUCER = ROOT / "scripts" / "reproduce_noema005_run130_mantissa_tie.py"

class Run130StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.portfolio = json.loads(PORTFOLIO.read_text(encoding="utf-8"))
        cls.aqua = json.loads(AQUA.read_text(encoding="utf-8"))
        cls.result = json.loads(RESULT.read_text(encoding="utf-8"))

    def test_five_streams_remain_active(self):
        active = [item for item in self.portfolio["streams"] if item["status"] == "active"]
        self.assertEqual(len(active), 5)
        self.assertEqual(
            {item["id"] for item in active},
            {"NOEMA-2026-094", "NOEMA-2026-005", "NOEMA-2026-007", "NOEMA-INFRA-001", "NOEMA-2026-095"},
        )

    def test_catalogue_has_83_preliminary_and_no_published_records(self):
        records = self.catalogue["research"]
        self.assertEqual(len(records), 83)
        self.assertEqual(sum(item["status"] == "preliminary" for item in records), 83)
        self.assertEqual(sum(item["status"] == "published" for item in records), 0)
        record = next(item for item in records if item["id"] == "NOEMA-2026-092")
        self.assertEqual(record["status"], "preliminary")
        self.assertTrue((ROOT / record["file"]).is_file())

    def test_aquasignal_milestones_remain_unverified(self):
        self.assertEqual(self.aqua["deadline"]["date"], "2026-12-01")
        self.assertEqual(self.aqua["deadline"]["status_at_snapshot"], "upcoming_at_snapshot")
        self.assertEqual(len(self.aqua["milestones"]), 5)
        self.assertTrue(all(item["status"] == "unverified" for item in self.aqua["milestones"].values()))
        self.assertFalse(self.aqua["rules"]["absence_of_public_document_is_non_submission_evidence"])

    def test_noema005_frozen_result_is_pinned_to_exact_ci_evidence(self):
        self.assertEqual(self.result["tested_head_sha"], "2e4e408470f50c7d849261133cb7079b22e0738b")
        self.assertEqual(self.result["merge_commit_sha"], "6fdd35f78dfc14ea040d916d9b47e5ab204679f8")
        self.assertEqual(self.result["corpus"]["total_arrays"], 55)
        self.assertEqual(self.result["corpus"]["partition_executions_per_architecture"], 440)
        self.assertEqual(self.result["result"]["exact_accumulator_state_mismatches"], 0)
        self.assertEqual(self.result["result"]["final_binary64_bit_mismatches"], 0)
        self.assertFalse(self.result["claims"]["physical_bare_metal_replication"])
        self.assertFalse(self.result["claims"]["performance_speedup_claimed"])

    def test_frozen_reproducer_verifies_source_blobs_and_corpus(self):
        completed = subprocess.run(
            [sys.executable, str(REPRODUCER), "--check"],
            cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
        )
        self.assertIn("NOEMA-2026-092 frozen result reproduction OK", completed.stdout)

    def test_run130_status_files_agree_on_main_and_deployment_limit(self):
        readme = README.read_text(encoding="utf-8")
        status = STATUS.read_text(encoding="utf-8")
        audit = AUDIT.read_text(encoding="utf-8")
        for content in (readme, status, audit):
            self.assertIn("6fdd35f78dfc14ea040d916d9b47e5ab204679f8", content)
            self.assertIn("81 Preliminary / 0 Published", content)
            self.assertIn("not independently verified", content.lower())
        self.assertIn("PR #579", audit)
        self.assertIn("PR #580", audit)
        self.assertIn("PR #578 was closed unmerged", audit)

    def test_infra_readback_does_not_misstate_historical_protection(self):
        infra = next(item for item in self.portfolio["streams"] if item["id"] == "NOEMA-INFRA-001")
        self.assertIn("not re-read in this run", infra["status_detail"])
        self.assertIn("1,487 behind", infra["status_detail"])
        self.assertIn("1,708 behind", infra["status_detail"])
        self.assertIn("285 behind", infra["status_detail"])

if __name__ == "__main__":
    unittest.main()
