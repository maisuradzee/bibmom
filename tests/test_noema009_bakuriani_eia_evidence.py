from __future__ import annotations
import json
import unittest
from datetime import date
from pathlib import Path
import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-009"
SNAPSHOT = DATA / "bakuriani-didi-mitarbi-eia-2026-11-30.json"
SCHEMA = DATA / "bakuriani-didi-mitarbi-eia-2026-11-30.schema.json"

class BakurianiEiaEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_privacy_boundary(self):
        jsonschema.validate(self.record, self.schema)
        self.assertTrue(all(value is False for value in self.record["privacy"].values()))

    def test_procedure_chronology_is_preserved_without_causal_inference(self):
        events = sorted(self.record["procedures"], key=lambda x: x["status_date"])
        self.assertEqual([x["status_date"] for x in events], [
            "2023-07-11", "2023-10-25", "2024-09-30", "2026-11-19"
        ])
        self.assertEqual(events[-1]["status"], "active")
        self.assertEqual(events[2]["status"], "terminated")
        self.assertIn("reason for the 2024 EIA procedure termination", self.record["non_findings"][2])

    def test_public_participation_dates_and_route(self):
        p = self.record["public_process"]
        self.assertEqual(p["hearing_date"], "2026-12-29")
        self.assertEqual(p["hearing_time_local"], "14:00")
        self.assertEqual(p["written_comments_deadline"], "2027-01-20")
        self.assertTrue(p["deadline_inclusive"])
        self.assertGreater(date.fromisoformat(p["written_comments_deadline"]), date.fromisoformat(p["hearing_date"]))
        self.assertEqual(p["submission_email"], "eia@mepa.gov.ge")
        self.assertEqual(p["addressee"], "National Environmental Agency")

    def test_missing_eia_payload_is_not_misreported_as_server_outage(self):
        self.assertEqual(self.record["access"]["active_eia_report_payload"], "not_extracted_from_portal_text_view")
        self.assertEqual(self.record["access"]["reason_for_2024_termination"], "not_established_from_metadata")
        self.assertEqual(self.record["access"]["linked_documents_content"], "not_extracted_from_portal_text_view")
        deficiency = next(x for x in self.record["related_documents"] if x["document_number"] == "2939")
        self.assertEqual(deficiency["category"], "Deficiency letter")
        self.assertEqual(deficiency["registered_date"], "2024-09-30")
        self.assertEqual(deficiency["causal_link_to_status_change"], "unverified_same_date_only")
        self.assertIn("No design capacity", self.record["non_findings"][1])

    def test_direct_portal_readback_is_source_attributed_and_narrow(self):
        portal = next(
            x for x in self.record["project_scope_reconciliation"]["sources"]
            if x["id"] == "EI-PORTAL-BAKURIANI-2026"
        )
        self.assertEqual(portal["url"], "https://ei.gov.ge/ka/info/c8b42fe7-7634-40d5-b428-aa58e2340f53")
        self.assertEqual(portal["accessed_at"], "2026-11-30")
        self.assertEqual(portal["publication_date"], "undated")
        self.assertIn("blank", portal["note"].lower())
        self.assertIn("does not prove", portal["note"].lower())

    def test_current_eia_and_prior_termination_remain_distinct(self):
        eia = [x for x in self.record["procedures"] if x["procedure"] == "environmental_impact_assessment"]
        self.assertEqual([(x["status"], x["status_date"]) for x in eia], [
            ("terminated", "2024-09-30"), ("active", "2026-11-19")
        ])
        deficiency = next(x for x in self.record["related_documents"] if x["document_number"] == "2939")
        self.assertEqual(deficiency["causal_link_to_status_change"], "unverified_same_date_only")

    def test_no_pollution_or_approval_claim_is_made(self):
        self.assertTrue(any("No current sewage discharge" in x for x in self.record["non_findings"]))
        self.assertTrue(any("No approval" in x for x in self.record["non_findings"]))

    def test_all_critical_eia_review_domains_are_present(self):
        ids = {x["id"] for x in self.record["review_matrix"]}
        self.assertEqual(ids, {
            "design_basis", "collection_coverage", "treatment_process",
            "effluent_receiving_water", "monitoring", "sludge_screenings",
            "climate_resilience", "alternatives_cumulative_effects", "public_participation"
        })
        self.assertTrue(all(x["status"] in {"not_assessed", "documented_in_notice"} for x in self.record["review_matrix"]))

    def test_historical_technical_assignment_is_not_current_asset_verification(self):
        scope = self.record["project_scope_reconciliation"]["technical_assignment"]
        baseline = scope["historical_baseline"]
        self.assertEqual(scope["publication_date_status"], "not_visible_in_inspected_text")
        self.assertEqual(baseline["bakuriani_sewer_network_km"], 21)
        self.assertEqual(baseline["bakuriani_wwtp_status_in_document"], "nonfunctional")
        self.assertIs(baseline["didi_mitarbi_centralized_sewerage_in_document"], False)
        self.assertEqual(baseline["baseline_time_status"], "historical_assignment_issue_date_not_visible")

    def test_2026_construction_progress_is_not_equated_with_eia_scope(self):
        progress = self.record["project_scope_reconciliation"]["construction_progress"]
        self.assertEqual(progress["reported_completion_percent"], 43)
        self.assertEqual(progress["reported_sewerage_network_km_arranged"], 17.3)
        self.assertEqual(set(progress["source_ids"]), {
            "UWSCG-2026-07-22-FIRST-ZONE", "MOI-2026-07-22-FIRST-ZONE-NETWORKS"
        })
        self.assertIn("Ministry of Infrastructure", " ".join(
            x["publisher"] for x in self.record["project_scope_reconciliation"]["sources"]
        ))
        self.assertEqual(progress["scope_equivalence_to_2026_eia"], "not_established")
        self.assertEqual(progress["as_built_certificate_access"], "not_inspected")

    def test_2023_scoping_process_continuity_is_not_assumed(self):
        prior = self.record["project_scope_reconciliation"]["prior_public_participation"]
        self.assertEqual(prior["hearing_date"], "2023-09-22")
        self.assertEqual(prior["written_comments_deadline"], "2023-09-25")
        self.assertEqual(prior["continuity_with_2026_eia_scope"], "not_established")
        self.assertEqual(prior["scoping_report_body_access"], "not_extracted")

    def test_winter_tourism_load_study_is_context_not_local_evidence(self):
        seasonal = self.record["project_scope_reconciliation"]["seasonal_load_context"]
        self.assertEqual(seasonal["reported_short_term_cod_and_n_load_factor_range"], [4, 5])
        self.assertEqual(seasonal["reported_low_wastewater_temperature_threshold_c"], 12)
        self.assertEqual(seasonal["study_location"], "Montafon, Austria")
        self.assertEqual(seasonal["transfer_to_bakuriani"], "not_established")
        self.assertGreaterEqual(len(seasonal["required_local_data"]), 5)

    def test_scope_reconciliation_questions_cover_permits_and_operations(self):
        questions = " ".join(self.record["project_scope_reconciliation"]["review_questions"]).lower()
        for term in ("chainages", "permit", "as-built", "nitrification", "receiving-water"):
            self.assertIn(term, questions)

    def test_evidence_classes_are_separate(self):
        evidence = self.record["evidence_status"]
        self.assertEqual(set(evidence), {"facts", "reproduced_result", "inference", "hypothesis", "untested_ideas"})
        self.assertTrue(evidence["hypothesis"])
        self.assertTrue(evidence["untested_ideas"])

if __name__ == "__main__":
    unittest.main()
