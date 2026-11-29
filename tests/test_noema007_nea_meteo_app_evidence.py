from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from noema_core.nea_meteo_app_evidence import derive_assessment

SNAPSHOT = ROOT / "data/noema-007/nea-meteo-app-platform-evidence-2026-11-30.json"
SCHEMA = ROOT / "data/noema-007/nea-meteo-app-platform-evidence-2026-11-30.schema.json"


class NeaMeteoAppEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_source_metadata(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.snapshot))
        self.assertEqual(errors, [])
        self.assertEqual(len({source["id"] for source in self.snapshot["sources"]}), len(self.snapshot["sources"]))

    def test_frozen_assessment_reproduces(self):
        self.assertEqual(derive_assessment(self.snapshot), self.snapshot["derived"])

    def test_global_country_denominator_is_not_population_coverage(self):
        result = derive_assessment(self.snapshot)
        self.assertEqual(result["all_four_pillar_share_percent"], 47.0588)
        self.assertEqual(result["countries_not_reporting_all_four"], 72)
        self.assertEqual(self.snapshot["global_context"]["reporting_countries"], 136)
        self.assertFalse(result["end_to_end_warning_effectiveness_measured"])

    def test_platform_privacy_disclosures_require_clarification_not_accusation(self):
        result = derive_assessment(self.snapshot)
        self.assertTrue(result["platform_privacy_disclosure_requires_reconciliation"])
        self.assertTrue(result["ios_data_not_collected_declaration_differs_from_privacy_notice_data_categories"])
        self.assertTrue(result["android_device_identifier_category_not_explicit_in_privacy_notice"])
        self.assertTrue(result["android_encryption_declaration_not_specified_in_privacy_notice"])
        self.assertEqual(self.snapshot["agency_privacy_notice"]["current_location_requires_user_permission"], True)

    def test_store_downloads_ratings_and_accessibility_metadata_are_not_outcome_measures(self):
        result = derive_assessment(self.snapshot)
        self.assertTrue(result["android_download_band_is_not_population_reach"])
        self.assertTrue(result["apple_rating_count_is_not_representative_survey"])
        self.assertTrue(result["accessibility_not_indicated_is_not_proof_of_absence"])

    def test_project_app_names_remain_unresolved(self):
        self.assertEqual(derive_assessment(self.snapshot)["product_name_relationship"], "unresolved")
        self.assertEqual(self.snapshot["app_identity"]["other_project_names_reported_by_undp"], ["SartMet", "SmartAlert"])

    def test_snapshot_contains_no_personal_or_operationally_sensitive_data(self):
        self.assertEqual(self.snapshot["privacy"], {
            "personal_data_included": False,
            "user_location_collected_by_noema": False,
            "device_identifiers_collected_by_noema": False,
            "raw_user_data_included": False,
            "exact_vulnerable_site_coordinates_included": False,
        })


if __name__ == "__main__":
    unittest.main()
