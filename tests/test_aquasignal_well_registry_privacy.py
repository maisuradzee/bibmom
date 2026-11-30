from __future__ import annotations

import unittest

from noema_core.aquasignal_well_registry_privacy import (
    FIELD_CLASSIFICATION,
    PUBLIC_AGGREGATE_CANDIDATES,
    classify_annex_field,
    public_field_selection_status,
)


class AquaSignalWellRegistryPrivacyTests(unittest.TestCase):
    def test_every_declared_annex_field_has_a_known_class(self):
        self.assertTrue(FIELD_CLASSIFICATION)
        for field_id in FIELD_CLASSIFICATION:
            with self.subTest(field_id=field_id):
                self.assertNotEqual(classify_annex_field(field_id), "unknown_requires_review")

    def test_direct_identifiers_contacts_and_exact_geospatial_fields_are_blocked(self):
        fields = [
            "owner_personal_number_or_tax_id",
            "owner_phone",
            "owner_email",
            "cadastral_code",
            "coordinates_utm_wgs84",
            "settlement_or_address",
        ]
        self.assertEqual(public_field_selection_status(fields), "blocked_non_aggregate_or_restricted_field")

    def test_technical_and_sample_level_fields_are_blocked(self):
        fields = ["geological_log", "static_and_dynamic_water_levels", "laboratory_sampling_status_and_results"]
        self.assertEqual(public_field_selection_status(fields), "blocked_non_aggregate_or_restricted_field")

    def test_aggregate_candidates_require_review_and_are_never_auto_approved(self):
        fields = ["reporting_year", "municipality_code", "depth_band", "registered_well_count"]
        self.assertTrue(set(fields).issubset(PUBLIC_AGGREGATE_CANDIDATES))
        self.assertEqual(public_field_selection_status(fields), "requires_independent_disclosure_review")

    def test_unknown_and_empty_field_selections_fail_closed(self):
        self.assertEqual(public_field_selection_status(["unknown_new_field"]), "blocked_unknown_field")
        self.assertEqual(public_field_selection_status([]), "blocked_empty_selection")


if __name__ == "__main__":
    unittest.main()
