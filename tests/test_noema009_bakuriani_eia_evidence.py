from __future__ import annotations
import json
import unittest
from datetime import date
from pathlib import Path
import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-009"
SNAPSHOT = DATA / "bakuriani-didi-mitarbi-eia-2026-11-29.json"
SCHEMA = DATA / "bakuriani-didi-mitarbi-eia-2026-11-29.schema.json"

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

    def test_evidence_classes_are_separate(self):
        evidence = self.record["evidence_status"]
        self.assertEqual(set(evidence), {"facts", "reproduced_result", "inference", "hypothesis", "untested_ideas"})
        self.assertTrue(evidence["hypothesis"])
        self.assertTrue(evidence["untested_ideas"])

if __name__ == "__main__":
    unittest.main()
