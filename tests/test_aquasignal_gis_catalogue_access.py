from __future__ import annotations

import json
import unittest
from pathlib import Path

import jsonschema

from noema_core.aquasignal_gis_access import classify_catalogue_access, ingestion_eligible

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-006"


class AquaSignalGisCatalogueAccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((DATA / "nea-gis-catalogue-access-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((DATA / "nea-gis-catalogue-access-2026-11-30.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        jsonschema.validate(self.snapshot, self.schema)

    def test_official_catalogue_page_scope_is_preserved(self):
        self.assertEqual(self.snapshot["catalogue_page"], 7)
        self.assertEqual(self.snapshot["page_record_range"], [91, 96])
        self.assertEqual(self.snapshot["catalogue_total_records"], 96)
        self.assertEqual({r["id"] for r in self.snapshot["records"]}, {"NEA122", "NEA123", "NEA124"})

    def test_public_free_metadata_does_not_authorise_ingestion(self):
        for record in self.snapshot["records"]:
            self.assertEqual(classify_catalogue_access(record), "public_catalog_metadata_only")
            self.assertFalse(ingestion_eligible(record))
            self.assertFalse(record["payload_retrieved"])
            self.assertFalse(record["data_dictionary_verified"])
            self.assertFalse(record["reuse_terms_verified"])
            self.assertIsNone(record["authorized_access_reference"])

    def test_same_page_control_confirms_portal_url_column_is_populated_for_other_layers(self):
        control = self.snapshot["column_control"]
        nea_rows = self.snapshot["records"]
        self.assertEqual(control["id"], "MEPA125")
        self.assertEqual(control["portal_placement_url"], "https://portal.mepa.gov.ge/Ge/user/map/9")
        self.assertTrue(all(row["portal_placement_url"] is None for row in nea_rows))
        self.assertEqual(control["sharing_type"], "public")
        self.assertEqual(control["price"], "free")

    def test_nea122_preserves_source_spelling_and_storage_boundary(self):
        record = next(r for r in self.snapshot["records"] if r["id"] == "NEA122")
        self.assertEqual(record["layer_name"], "Groundwtaer_Monitoring_Stations_NEA")
        self.assertEqual(record["server_location"], "GISSQLFC01")
        self.assertIsNone(record["portal_placement_url"])
        self.assertEqual(record["record_date"], "2026-03-06")

    def test_payload_without_schema_or_reuse_stays_blocked(self):
        candidate = {
            "sharing_type": "public",
            "price": "free",
            "payload_retrieved": True,
            "data_dictionary_verified": False,
            "reuse_terms_verified": False,
            "authorized_access_reference": "https://example.org/authorised-transfer"
        }
        self.assertEqual(classify_catalogue_access(candidate), "payload_received_but_schema_or_reuse_unverified")
        self.assertFalse(ingestion_eligible(candidate))

    def _complete_candidate(self):
        return {
            "sharing_type": "public",
            "price": "free",
            "payload_retrieved": True,
            "data_dictionary_verified": True,
            "reuse_terms_verified": True,
            "authorized_access_reference": "https://example.org/authorised-transfer"
        }

    def test_url_and_metadata_flags_alone_do_not_authorise_ingestion(self):
        candidate = self._complete_candidate()
        self.assertEqual(classify_catalogue_access(candidate), "authorization_review_required")
        self.assertFalse(ingestion_eligible(candidate))

    def test_trusted_verifier_must_explicitly_accept(self):
        candidate = self._complete_candidate()
        self.assertEqual(
            classify_catalogue_access(candidate, authorization_verifier=lambda _: True),
            "ingestion_eligible",
        )
        self.assertTrue(ingestion_eligible(candidate, authorization_verifier=lambda _: True))
        self.assertEqual(
            classify_catalogue_access(candidate, authorization_verifier=lambda _: False),
            "authorization_not_verified",
        )
        self.assertFalse(ingestion_eligible(candidate, authorization_verifier=lambda _: False))

    def test_verifier_exception_fails_closed(self):
        candidate = self._complete_candidate()

        def unavailable(_):
            raise RuntimeError("synthetic verifier unavailable")

        self.assertEqual(
            classify_catalogue_access(candidate, authorization_verifier=unavailable),
            "authorization_not_verified",
        )
        self.assertFalse(ingestion_eligible(candidate, authorization_verifier=unavailable))

    def test_authorization_reference_rejects_non_https_userinfo_and_controls(self):
        for reference in (
            "http://example.org/data",
            "https://user:password@example.org/data",
            "https://example.org/\nheader",
            "https://example.org/data?access_token=secret",
            "https://example.org/data#api_key=secret",
            "https:///missing-host",
            "not-a-url",
        ):
            candidate = self._complete_candidate()
            candidate["authorized_access_reference"] = reference
            self.assertEqual(classify_catalogue_access(candidate, authorization_verifier=lambda _: True),
                             "payload_received_but_schema_or_reuse_unverified")
            self.assertFalse(ingestion_eligible(candidate, authorization_verifier=lambda _: True))

    def test_no_personal_contact_fields_are_published(self):
        encoded = json.dumps(self.snapshot, ensure_ascii=False)
        self.assertNotIn("ResponsiblePerson", encoded)
        self.assertNotIn("გაფრინდაშვილი", encoded)
        self.assertNotIn("გელაძე", encoded)


if __name__ == "__main__":
    unittest.main()
