from __future__ import annotations

import copy
import json
import unittest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from scripts.reproduce_aquasignal_decree447_annex_access import DATA, SCHEMA, reproduce


class Decree447AnnexAccessRun117Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(cls.schema, format_checker=FormatChecker())

    def test_official_page_lists_corrected_attachment_metadata(self):
        attachment = self.record["source_page"]["attachment"]
        self.assertTrue(attachment["listed"])
        self.assertEqual(attachment["declared_size_bytes"], 46049)
        self.assertEqual(
            attachment["size_semantics"],
            "source_page_listed_size_not_downloaded_payload_measurement",
        )

    def test_reader_rejection_and_download_failure_do_not_claim_server_outage(self):
        attempt = self.record["retrieval_attempt"]
        self.assertEqual(attempt["web_reader_status"], "rejected_unsupported_content_type")
        self.assertEqual(attempt["reported_content_type"], "application/msword")
        self.assertEqual(attempt["container_downloader_status"], "failed")
        self.assertFalse(attempt["bytes_retrieved"])

    def test_no_payload_hash_or_extracted_text_is_claimed(self):
        attempt = self.record["retrieval_attempt"]
        self.assertIsNone(attempt["payload_sha256"])
        self.assertFalse(attempt["text_extracted"])

    def test_annex_content_cannot_supply_operational_frequencies(self):
        interpretation = self.record["interpretation"]
        self.assertFalse(interpretation["annex_content_verified"])
        self.assertFalse(interpretation["annex_specific_frequencies_usable"])
        self.assertFalse(interpretation["secondary_transcription_can_replace_primary_annex"])

    def test_frozen_access_state_reproduces(self):
        result = reproduce()
        self.assertEqual(result["declared_size_bytes"], 46049)
        self.assertFalse(result["bytes_retrieved"])
        self.assertIsNone(result["payload_sha256"])
        self.assertFalse(result["annex_specific_frequencies_usable"])

    def test_schema_rejects_claimed_payload_without_retrieval(self):
        changed = copy.deepcopy(self.record)
        changed["retrieval_attempt"]["bytes_retrieved"] = True
        with self.assertRaises(ValidationError):
            self.validator.validate(changed)

    def test_schema_rejects_invented_hash_or_annex_frequency_claim(self):
        changed = copy.deepcopy(self.record)
        changed["retrieval_attempt"]["payload_sha256"] = "a" * 64
        with self.assertRaises(ValidationError):
            self.validator.validate(changed)
        changed = copy.deepcopy(self.record)
        changed["interpretation"]["annex_specific_frequencies_usable"] = True
        with self.assertRaises(ValidationError):
            self.validator.validate(changed)


if __name__ == "__main__":
    unittest.main()
