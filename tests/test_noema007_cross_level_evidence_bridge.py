from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from noema_core.noema007_evidence_bridge import evaluate_bridge
from scripts.reproduce_noema007_evidence_bridge import reproduce

DATA = ROOT / "data/noema-007/mhews-wrp-cross-level-bridge.json"
SCHEMA = ROOT / "data/noema-007/mhews-wrp-cross-level-bridge.schema.json"


def aligned_source(source_id: str, population: str) -> dict:
    return {
        "source_id": source_id,
        "noema_record_blob_sha1": "a" * 40,
        "source_url": "https://example.org/source",
        "publication_date": "2026-01-01",
        "accessed_at": "2026-11-29",
        "unit_of_analysis": "country",
        "aggregation_level": "country_rows",
        "country_level_derived_rows_available": True,
        "country_key": "ISO3",
        "country_set_sha256": "b" * 64,
        "reference_period_label": "2025-calendar-year",
        "hazard_scope": "floods",
        "population_frame": population,
        "denominator_definition": "explicit country-level denominator",
        "aggregation_method": "documented country-level aggregation",
        "uncertainty_method": "documented uncertainty method",
    }


class Noema007CrossLevelEvidenceBridgeTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(DATA.read_text(encoding="utf-8"))

    def test_current_mhews_wrp_pair_is_blocked(self):
        assessment = reproduce(self.payload)
        self.assertEqual(assessment, self.payload["assessment"])
        self.assertFalse(assessment["join_allowed"])
        self.assertFalse(assessment["causal_claim_allowed"])
        self.assertFalse(assessment["ecological_inference_allowed"])
        self.assertEqual(
            set(assessment["reason_codes"]),
            {
                "AGGREGATION_LEVEL_NOT_COUNTRY_ROWS",
                "COUNTRY_LEVEL_ROWS_UNAVAILABLE",
                "COUNTRY_KEY_UNVERIFIED",
                "COUNTRY_SET_FINGERPRINT_UNVERIFIED",
                "NON_COUNTRY_ANALYSIS_UNIT",
                "UNIT_OF_ANALYSIS_MISMATCH",
                "AGGREGATION_LEVEL_MISMATCH",
                "REFERENCE_PERIOD_MISMATCH",
                "HAZARD_SCOPE_MISMATCH",
            },
        )
        self.assertTrue(assessment["population_frames_differ"])

    def test_aligned_country_rows_only_authorize_descriptive_candidate(self):
        left = aligned_source("capability", "national_systems")
        right = aligned_source("warning_action", "disaster_affected_adults")
        assessment = evaluate_bridge(left, right)
        self.assertEqual(assessment["status"], "descriptive_country_level_candidate")
        self.assertTrue(assessment["join_allowed"])
        self.assertTrue(assessment["population_frames_differ"])
        self.assertFalse(assessment["causal_claim_allowed"])
        self.assertFalse(assessment["ecological_inference_allowed"])
        self.assertEqual(assessment["claim_ceiling"], "DESCRIPTIVE_ASSOCIATION_ONLY")

    def test_different_country_set_fingerprint_blocks_join(self):
        left = aligned_source("capability", "national_systems")
        right = aligned_source("warning_action", "disaster_affected_adults")
        right["country_set_sha256"] = "c" * 64
        assessment = evaluate_bridge(left, right)
        self.assertFalse(assessment["join_allowed"])
        self.assertIn("COUNTRY_SET_MISMATCH", assessment["reason_codes"])

    def test_missing_source_provenance_fails_closed(self):
        left = aligned_source("capability", "national_systems")
        right = aligned_source("warning_action", "disaster_affected_adults")
        right["noema_record_blob_sha1"] = "not-a-sha"
        assessment = evaluate_bridge(left, right)
        self.assertFalse(assessment["join_allowed"])
        self.assertIn("SOURCE_RECORD_PROVENANCE_INVALID", assessment["reason_codes"])

    def test_schema_and_frozen_output_validate(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(self.payload)

    def test_cli_reproduces_frozen_assessment(self):
        with tempfile.TemporaryDirectory(prefix="noema007-evidence-bridge-") as directory:
            output = Path(directory) / "assessment.json"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts/reproduce_noema007_evidence_bridge.py"), "--output", str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), self.payload["assessment"])


if __name__ == "__main__":
    unittest.main()
