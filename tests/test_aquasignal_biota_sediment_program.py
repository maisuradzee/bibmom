from __future__ import annotations

import copy
import json
import unittest
from datetime import date, datetime
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.biota_sediment_program import (
    BiotaSedimentProgramError,
    assess_biota_sediment_program,
    validate_biota_sediment_program,
)

ROOT = Path(__file__).resolve().parents[1]
RECORD_PATH = ROOT / "data/noema-006/biota-sediment-transition-2026-11-28.json"
SCHEMA_PATH = ROOT / "data/noema-006/biota-sediment-transition.schema.json"
RAW_RECORD = json.loads(RECORD_PATH.read_text(encoding="utf-8"))
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
RECORD = copy.deepcopy(RAW_RECORD)
RECORD["as_of"] = date.fromisoformat(RECORD["as_of"])
RECORD["statutory_start_deadline"] = date.fromisoformat(RECORD["statutory_start_deadline"])


class BiotaSedimentProgramTests(unittest.TestCase):
    def test_schema_is_valid_and_record_matches(self):
        Draft202012Validator.check_schema(SCHEMA)
        self.assertEqual(list(Draft202012Validator(SCHEMA, format_checker=FormatChecker()).iter_errors(RAW_RECORD)), [])
        validate_biota_sediment_program(RECORD)

    def test_deadline_and_five_programme_elements_are_separate(self):
        result = assess_biota_sediment_program(RECORD)
        self.assertEqual(result["statutory_start_deadline"], "2028-01-01")
        self.assertEqual(result["documented_programme_element_count"], 0)
        self.assertEqual(result["required_programme_element_count"], 5)
        self.assertEqual(result["programme_status"], "programme_evidence_not_verified")

    def test_current_snapshot_does_not_claim_monitoring_started(self):
        result = assess_biota_sediment_program(RECORD)
        self.assertEqual(result["monitoring_start_status"], "statutory_start_deadline_upcoming")
        self.assertFalse(result["legal_compliance_determination_permitted"])
        self.assertFalse(result["drinking_water_safety_determination_permitted"])

    def test_each_programme_element_can_be_documented_independently(self):
        record = copy.deepcopy(RECORD)
        record["programme_elements"]["priority_substances"] = {
            "status": "document_reviewed", "event_date": date(2026, 11, 27),
            "evidence_ref": "opaque-doc-001", "source_sha256": "a" * 64, "authority_name": None,
        }
        result = assess_biota_sediment_program(record)
        self.assertEqual(result["documented_programme_element_count"], 1)
        self.assertEqual(result["programme_status"], "programme_partially_documented")
        self.assertEqual(result["programme_element_statuses"]["monitoring_sites"], "not_verified")

    def test_authority_confirmation_requires_authority_and_hash(self):
        record = copy.deepcopy(RECORD)
        record["programme_elements"]["monitoring_sites"] = {
            "status": "authority_confirmed", "event_date": date(2026, 11, 27),
            "evidence_ref": "opaque-site-001", "source_sha256": None, "authority_name": "NEA",
        }
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)
        record["programme_elements"]["monitoring_sites"]["source_sha256"] = "b" * 64
        validate_biota_sediment_program(record)

    def test_event_date_cannot_exceed_as_of(self):
        record = copy.deepcopy(RECORD)
        record["monitoring_start"] = {
            "status": "reported", "event_date": date(2026, 11, 29),
            "evidence_ref": "opaque-start-01", "source_sha256": None, "authority_name": None,
        }
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)

    def test_after_deadline_report_is_not_a_legal_verdict(self):
        record = copy.deepcopy(RECORD)
        record["as_of"] = date(2028, 1, 2)
        record["monitoring_start"] = {
            "status": "reported", "event_date": date(2028, 1, 2),
            "evidence_ref": "opaque-start-02", "source_sha256": None, "authority_name": None,
        }
        result = assess_biota_sediment_program(record)
        self.assertEqual(result["monitoring_start_status"], "monitoring_start_reported_after_deadline")
        self.assertEqual(result["legal_compliance_conclusion"], "not_assessed")

    def test_deadline_is_fixed_to_primary_source(self):
        record = copy.deepcopy(RECORD)
        record["statutory_start_deadline"] = date(2027, 1, 1)
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)

    def test_matrices_cannot_be_collapsed_or_changed(self):
        record = copy.deepcopy(RECORD)
        record["required_matrices"] = ["water"]
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)

    def test_datetime_is_not_accepted_as_calendar_date(self):
        record = copy.deepcopy(RECORD)
        record["as_of"] = datetime(2026, 11, 28)
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)

    def test_unverified_milestone_cannot_carry_evidence(self):
        record = copy.deepcopy(RECORD)
        record["monitoring_start"]["evidence_ref"] = "opaque-start-03"
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)

    def test_privacy_and_raw_sample_boundaries(self):
        record = copy.deepcopy(RECORD)
        record["privacy"]["precise_site_coordinates_included"] = True
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)
        self.assertFalse(RECORD["privacy"]["raw_sample_records_included"])

    def test_source_url_must_be_public_https_without_query(self):
        record = copy.deepcopy(RECORD)
        record["source"]["url"] = "https://matsne.gov.ge/document?token=secret"
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)

    def test_programme_element_set_is_closed(self):
        record = copy.deepcopy(RECORD)
        record["programme_elements"]["invented_element"] = {
            "status": "not_verified", "event_date": None, "evidence_ref": None,
            "source_sha256": None, "authority_name": None,
        }
        with self.assertRaises(BiotaSedimentProgramError):
            validate_biota_sediment_program(record)


if __name__ == "__main__":
    unittest.main()
