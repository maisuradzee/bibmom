from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/decree-447-annex-access-2026-11-29.json"
SCHEMA = ROOT / "data/noema-006/decree-447-annex-access.schema.json"


class AquaSignalDecree447AnnexAccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_annex_access_record_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(
            self.schema, format_checker=FormatChecker()
        ).validate(self.data)

    def test_official_listing_is_not_misreported_as_retrieved_content(self):
        self.assertEqual(
            self.data["source_availability_status"],
            "linked_on_official_matsne_page",
        )
        self.assertEqual(self.data["attachment"]["reported_size_bytes"], 46049)
        self.assertIs(self.data["content"]["bytes_obtained"], False)
        self.assertIsNone(self.data["content"]["sha256"])
        self.assertIs(self.data["content"]["extracted_text_obtained"], False)

    def test_reader_and_download_failures_do_not_claim_server_outage(self):
        outcomes = {
            item["method"]: item["outcome"]
            for item in self.data["retrieval_attempts"]
        }
        self.assertEqual(outcomes["web_reader"], "unsupported_content_type")
        self.assertEqual(
            outcomes["container_download"],
            "failed_without_transport_metadata",
        )
        details = " ".join(
            item["detail"].lower() for item in self.data["retrieval_attempts"]
        )
        self.assertNotIn("server unavailable", details)

    def test_secondary_annex_transcription_cannot_drive_production_schedule(self):
        self.assertEqual(
            self.data["secondary_transcription"]["evidence_status"],
            "secondary_transcription_only",
        )
        self.assertIs(
            self.data["secondary_transcription"]["production_schedule_use_allowed"],
            False,
        )
        self.assertEqual(
            self.data["operational_use_status"],
            "blocked_pending_primary_payload_review",
        )
