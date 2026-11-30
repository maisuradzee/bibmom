from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


class Run119StatusSyncTests(unittest.TestCase):
    def test_five_active_streams_are_preserved(self):
        portfolio = json.loads((ROOT / "data/research-portfolio.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/research-portfolio.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(portfolio)
        expected = {
            "NOEMA-2026-006", "NOEMA-2026-005", "NOEMA-2026-007",
            "NOEMA-INFRA-001", "NOEMA-2026-009",
        }
        self.assertEqual({item["id"] for item in portfolio["streams"]}, expected)
        self.assertTrue(all(item["status"] == "active" for item in portfolio["streams"]))
        self.assertTrue(all(item["last_reviewed"] == "2026-11-30" for item in portfolio["streams"]))

    def test_run119_and_run121_studies_are_indexed_as_preliminary(self):
        catalogue = json.loads((ROOT / "data/research.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/research.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(catalogue)
        records = {item["id"]: item for item in catalogue["research"]}
        for study_id in ("NOEMA-2026-084", "NOEMA-2026-085", "NOEMA-2026-086", "NOEMA-2026-087"):
            self.assertIn(study_id, records)
            self.assertEqual(records[study_id]["status"], "preliminary")
            self.assertTrue((ROOT / records[study_id]["file"]).is_file())
        self.assertGreaterEqual(len(catalogue["research"]), 77)

    def test_aquasignal_reuse_and_unit_gates_remain_closed(self):
        snapshot = json.loads((ROOT / "data/noema-006/wisgeorgia-quality-data-catalogue-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot["source"]["reuse_permission_status"], "not_verified")
        self.assertEqual(snapshot["indicator_crosswalk"]["C11"]["groundwater_nitrate_basis_status"], "unresolved_conflict")
        self.assertFalse(snapshot["source"]["raw_observations_copied"])

    def test_noema005_process_cpu_attribution_is_not_promoted(self):
        audit = json.loads((ROOT / "data/noema-005/memory004-process-cpu-wall-audit-run118-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertFalse(audit["host"]["per_thread_cpu_samples_recorded"])
        self.assertFalse(audit["host"]["effective_cpuset_recorded"])
        self.assertIn("rather than proof", audit["interpretation"])

    def test_infra_readback_blocks_unsafe_restore_merge(self):
        snapshot = json.loads((ROOT / "data/infra001/run119-live-governance-readback-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertFalse(snapshot["decision"]["merge_pr429"])
        self.assertFalse(snapshot["decision"]["merge_pr358"])
        self.assertFalse(snapshot["decision"]["restore_certified"])


if __name__ == "__main__":
    unittest.main()
