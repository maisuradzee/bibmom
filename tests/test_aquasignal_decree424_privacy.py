from __future__ import annotations

import json
import unittest
from pathlib import Path

import jsonschema

from noema_core.aquasignal_well_registry_privacy import (
    FIELD_CLASSIFICATION,
    classify_annex_field,
    public_field_selection_status,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-006"


class AquaSignalDecree424PrivacyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((DATA / "decree424-well-registry-privacy-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((DATA / "decree424-well-registry-privacy-2026-11-30.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        jsonschema.validate(self.snapshot, self.schema)

    def test_scope_is_strictly_greater_than_twenty_metres(self):
        self.assertEqual(self.snapshot["scope"]["depth_operator"], "strictly_greater_than")
        self.assertEqual(self.snapshot["scope"]["depth_threshold_m"], 20)
        self.assertEqual(len(self.snapshot["scope"]["included_drilling_outcomes"]), 3)

    def test_deadlines_are_separate_actors_and_events(self):
        deadlines = self.snapshot["deadlines"]
        self.assertEqual(deadlines["driller_submission_business_days_after_completion"], 15)
        self.assertEqual(deadlines["agency_database_placement_notice_business_days_after_receipt"], 10)

    def test_agency_notice_and_decree_text_discrepancy_is_not_silently_resolved(self):
        self.assertEqual(self.snapshot["scope"]["notice_vs_decree_text"], "requires_legal_clarification")
        self.assertFalse(self.snapshot["interpretation"]["agency_notice_and_decree_scope_are_fully_reconciled"])

    def test_all_annex_fields_have_a_conservative_classification(self):
        annex_ids = {item["field_id"] for item in self.snapshot["annex_fields"]}
        self.assertEqual(annex_ids, set(FIELD_CLASSIFICATION))
        self.assertTrue(all(classify_annex_field(field_id) != "unknown_requires_review" for field_id in annex_ids))

    def test_direct_identifiers_contacts_and_exact_coordinates_are_blocked(self):
        fields = ["owner_personal_number_or_tax_id", "owner_phone", "owner_email", "cadastral_code", "coordinates_utm_wgs84", "settlement_or_address"]
        self.assertEqual(public_field_selection_status(fields), "blocked_non_aggregate_or_restricted_field")

    def test_technical_and_sample_results_are_not_public_by_default(self):
        fields = ["geological_log", "static_and_dynamic_water_levels", "laboratory_sampling_status_and_results"]
        self.assertEqual(public_field_selection_status(fields), "blocked_non_aggregate_or_restricted_field")

    def test_aggregate_candidates_still_require_disclosure_review(self):
        fields = ["reporting_year", "municipality_code", "depth_band", "registered_well_count"]
        self.assertEqual(public_field_selection_status(fields), "requires_independent_disclosure_review")

    def test_unknown_fields_fail_closed(self):
        self.assertEqual(public_field_selection_status(["unknown_new_field"]), "blocked_unknown_field")

    def test_public_snapshot_contains_no_registry_values(self):
        self.assertNotIn("well_records", self.snapshot)
        self.assertNotIn("owners", self.snapshot)
        self.assertNotIn("coordinates", self.snapshot)
        self.assertFalse(self.snapshot["public_release"]["public_repo_contains_registry_values"])
        self.assertFalse(self.snapshot["public_release"]["public_repo_contains_personal_identifiers"])
        self.assertFalse(self.snapshot["public_release"]["public_repo_contains_exact_well_coordinates"])


if __name__ == "__main__":
    unittest.main()
