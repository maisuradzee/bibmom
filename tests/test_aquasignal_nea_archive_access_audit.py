from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/nea-2021-2025-rar-access-audit-2026-11-29.json"
SCHEMA = ROOT / "data/noema-006/nea-2021-2025-rar-access-audit-2026-11-29.schema.json"


class AquaSignalNEAArchiveAccessAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])

    def test_announcement_and_archive_link_are_distinct_evidence(self):
        self.assertEqual(self.record["source_announcement"]["publication_date"], "2026-11-26")
        self.assertTrue(self.record["source_announcement"]["url"].startswith("https://"))
        self.assertTrue(self.record["linked_archive_url"].startswith("https://ftp.mepa.gov.ge/"))
        self.assertGreaterEqual(len(self.record["evidence_boundary"]["confirmed"]), 2)

    def test_failed_retrieval_does_not_claim_archive_bytes_or_hash(self):
        self.assertFalse(self.record["archive_bytes_retrieved"])
        self.assertIsNone(self.record["archive_sha256"])
        self.assertFalse(self.record["archive_contents_inspected"])
        self.assertFalse(self.record["data_dictionary_retrieved"])
        self.assertFalse(self.record["reuse_terms_verified"])
        self.assertFalse(self.record["numerical_findings_verified"])
        self.assertEqual(len(self.record["access_attempts"]), 4)
        channels = {attempt["channel"] for attempt in self.record["access_attempts"]}
        self.assertIn("public_web_reader_article_link", channels)
        self.assertIn("container_download_retry", channels)
        self.assertTrue(all(not attempt["raw_bytes_retrieved"] for attempt in self.record["access_attempts"]))
        self.assertTrue(all(not attempt["raw_bytes_retrieved"] for attempt in self.record["access_attempts"]))

    def test_public_snapshot_contains_no_private_or_sensitive_payload(self):
        self.assertEqual(self.record["privacy"], {
            "personal_data_included": False,
            "precise_coordinates_included": False,
            "raw_samples_included": False,
            "private_agency_data_included": False,
            "credentials_included": False,
        })
        serialized = json.dumps(self.record, ensure_ascii=False).lower()
        for forbidden in ("owner_name", "phone_number", "personal_id", "latitude", "longitude", "api_key", "password"):
            self.assertNotIn(f'"{forbidden}"', serialized)


if __name__ == "__main__":
    unittest.main()
