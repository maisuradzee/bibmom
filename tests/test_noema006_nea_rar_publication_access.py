from __future__ import annotations

import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/nea-2021-2025-report-publication-access-2026-11-30.json"
SCHEMA = ROOT / "data/noema-006/nea-2021-2025-report-publication-access-2026-11-30.schema.json"


class NeaGroundwaterReportPublicationAccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_closed_schema_and_formats(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])

    def test_official_announcement_and_archive_link_are_separately_recorded(self):
        self.assertEqual(self.record["publication"]["publication_date"], "2026-11-26")
        self.assertEqual(self.record["publication"]["official_page_url"], "https://nea.gov.ge/Ge/News/3461")
        self.assertTrue(self.record["archive"]["linked_from_official_page"])
        self.assertEqual(self.record["archive"]["host"], "ftp.mepa.gov.ge")

    def test_timeout_does_not_become_payload_or_origin_failure_claim(self):
        self.assertEqual(self.record["retrieval"]["outcome"], "reader_timeout")
        self.assertIsNone(self.record["retrieval"]["origin_http_status"])
        self.assertFalse(self.record["archive"]["payload_retrieved"])
        self.assertIsNone(self.record["archive"]["payload_bytes"])
        self.assertIsNone(self.record["archive"]["sha256"])

    def test_no_measurements_or_reuse_permission_are_inferred(self):
        self.assertFalse(self.record["archive"]["internal_file_inventory_verified"])
        self.assertFalse(self.record["archive"]["reuse_terms_verified"])
        joined = " ".join(self.record["claims_not_established"]).lower()
        for term in ("sample-level", "frequencies", "qa/qc", "reuse"):
            self.assertIn(term, joined)

    def test_publication_record_contains_no_private_water_data(self):
        self.assertFalse(self.record["privacy"]["personal_data_included"])
        self.assertFalse(self.record["privacy"]["exact_well_coordinates_included"])
        self.assertFalse(self.record["privacy"]["raw_sample_records_included"])
        self.assertFalse(self.record["privacy"]["restricted_payload_included"])


if __name__ == "__main__":
    unittest.main()
