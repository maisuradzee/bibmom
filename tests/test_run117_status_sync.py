from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
STATUS = ROOT / "docs/PROJECT_STATUS.md"
AUDIT = ROOT / "docs/run-audits/2026-11-30-run-117.md"
PORTFOLIO = ROOT / "data/research-portfolio.json"
CATALOGUE = ROOT / "data/research.json"
AQUA_ACCESS = ROOT / "data/aquasignal/decree447-annex-access-2026-11-30.json"
NOEMA005 = ROOT / "data/noema-005/memory-working-set-order-protocol-2026-11-30.json"


class Run117StatusSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = README.read_text(encoding="utf-8")
        cls.status = STATUS.read_text(encoding="utf-8")
        cls.audit = AUDIT.read_text(encoding="utf-8")
        cls.portfolio = json.loads(PORTFOLIO.read_text(encoding="utf-8"))
        cls.catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.aqua = json.loads(AQUA_ACCESS.read_text(encoding="utf-8"))
        cls.noema005 = json.loads(NOEMA005.read_text(encoding="utf-8"))

    def test_run117_status_files_and_main_sha(self):
        for content in (self.readme, self.status, self.audit):
            self.assertIn("Run117", content)
            self.assertIn("41889eca27f49aa01b53f13a8b7016a389592472", content)
            self.assertIn("bca080ae8b620bfee83537b09bfa2dd3a722bb0e", content)
            self.assertIn("PR #542", content)
            self.assertIn("PR #545", content)

    def test_portfolio_has_five_active_streams(self):
        streams = self.portfolio["streams"]
        self.assertEqual(len(streams), 5)
        self.assertTrue(all(item["status"] == "active" for item in streams))
        self.assertTrue(all(item["last_reviewed"] == "2026-11-30" for item in streams))
        ids = {item["id"] for item in streams}
        self.assertEqual(
            ids,
            {"NOEMA-2026-006", "NOEMA-2026-005", "NOEMA-2026-007", "NOEMA-INFRA-001", "NOEMA-2026-009"},
        )

    def test_catalogue_preserves_prior_runs_and_run127_preliminary_only(self):
        records = self.catalogue["research"]
        self.assertGreaterEqual(len(records), 79, "later runs may append records; historical IDs must remain")
        self.assertTrue(all(item["status"] == "preliminary" for item in records))
        self.assertEqual(sum(item["status"] == "published" for item in records), 0)
        aqua = next(item for item in records if item["id"] == "NOEMA-2026-082")
        self.assertEqual(aqua["version"], "1.2")
        self.assertEqual(aqua["date"], "2026-12-02")
        self.assertIn("2026-12-01", aqua["summary"])
        self.assertIn("not verified", aqua["summary"].lower())
        run118 = next(item for item in records if item["id"] == "NOEMA-2026-083")
        self.assertEqual(run118["status"], "preliminary")
        self.assertEqual(run118["version"], "1.0")
        self.assertIn("GitHub-hosted AWS x86-64", run118["summary"])
        self.assertIn("300 გაზომვა", run118["summary"])
        run119_ids = {"NOEMA-2026-084", "NOEMA-2026-085", "NOEMA-2026-086"}
        self.assertTrue(run119_ids.issubset({item["id"] for item in records}))
        self.assertTrue(all(next(item for item in records if item["id"] == study_id)["status"] == "preliminary" for study_id in run119_ids))
        run121 = next(item for item in records if item["id"] == "NOEMA-2026-087")
        self.assertEqual(run121["status"], "preliminary")
        self.assertEqual(run121["version"], "1.3")
        self.assertIn("36/60", run121["summary"])
        self.assertIn("8/300", run121["summary"])
        self.assertIn("36/60", run121["summary"])
        self.assertIn("8/300", run121["summary"])
        self.assertNotIn("portable speedup", run121["summary"])
        self.assertIn("Run125", run121["summary"])
        self.assertEqual(run121["methodology"]["latest_run"]["workflow_run_id"], 46420925247)
        self.assertEqual(run121["methodology"]["run122"]["workflow_run_id"], 46406441258)
        run124 = next(item for item in records if item["id"] == "NOEMA-2026-088")
        self.assertEqual(run124["status"], "preliminary")
        self.assertEqual(run124["version"], "1.0")
        run127 = next(item for item in records if item["id"] == "NOEMA-2026-089")
        self.assertEqual(run127["status"], "preliminary")
        self.assertEqual(run127["version"], "1.0")
        self.assertIn("feasibility", run127["summary"].lower())
        self.assertIn("პაციენტის მონაცემებს", run127["summary"])
        run129 = next(item for item in records if item["id"] == "NOEMA-2026-091")
        self.assertEqual(run129["status"], "preliminary")
        self.assertEqual(run129["version"], "1.0")
        self.assertIn("2,047", run129["summary"])
        self.assertIn("1,168", run129["summary"])
        self.assertIn("hosted", run129["summary"].lower())


    def test_aquasignal_annex_access_is_fail_closed(self):
        attempt = self.aqua["retrieval_attempt"]
        interpretation = self.aqua["interpretation"]
        self.assertTrue(self.aqua["source_page"]["attachment"]["listed"])
        self.assertFalse(attempt["bytes_retrieved"])
        self.assertIsNone(attempt["payload_sha256"])
        self.assertFalse(attempt["text_extracted"])
        self.assertFalse(interpretation["annex_content_verified"])
        self.assertFalse(interpretation["annex_specific_frequencies_usable"])

    def test_noema005_smoke_is_not_a_performance_claim(self):
        self.assertEqual(self.noema005["implementation_status"]["native_c_runner_integration"], "implemented_and_smoke_tested")
        self.assertEqual(self.noema005["implementation_status"]["benchmark_execution"], "native_smoke_test_only")
        self.assertFalse(self.noema005["interpretation"]["causal_or_performance_claim_permitted"])

    def test_infra001_preserves_current_divergence_and_owner_blocker(self):
        infra = next(item for item in self.portfolio["streams"] if item["id"] == "NOEMA-INFRA-001")
        self.assertIn("1,236 behind", infra["status_detail"])
        self.assertIn("1,457 behind", infra["status_detail"])
        self.assertIn("mergeable=false", infra["status_detail"])
        self.assertIn("owner/admin", infra["next_step"].lower())

    def test_audit_does_not_claim_pages_deployed_or_physical_replication(self):
        self.assertIn("Pages are **not** asserted to be updated", self.audit)
        self.assertIn("not a representative performance benchmark", self.audit)
        self.assertIn("physical-host replication", self.audit)

    def test_no_new_private_data_or_supabase_project_claim(self):
        self.assertIn("No new Supabase project", self.audit)
        self.assertIn("No private backups", self.audit)


if __name__ == "__main__":
    unittest.main()
