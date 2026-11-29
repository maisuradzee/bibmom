from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.georgia_landslide_evidence import (
    GeorgiaLandslideEvidenceError,
    assess_claim,
    compare_observations,
    validate_georgia_landslide_evidence_record,
)

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "data/noema-007/georgia-landslide-evidence-2026-11-29.json"
SCHEMA = ROOT / "data/noema-007/georgia-landslide-evidence-2026-11-29.schema.json"


def record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


class GeorgiaLandslideEvidenceTests(unittest.TestCase):
    def test_snapshot_matches_closed_schema_and_validator(self):
        value = record()
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(value)
        validate_georgia_landslide_evidence_record(value)

    def test_28_landslide_bodies_and_11_locations_are_not_a_trend(self):
        value = record()
        by_id = {item["observation_id"]: item for item in value["observations"]}
        comparison = compare_observations(by_id["nea_landslide_28"], by_id["undp_landslide_11"])
        self.assertFalse(comparison["comparable"])
        self.assertIn("unit:mismatch", comparison["reasons"])
        self.assertIn("reference_period:mismatch", comparison["reasons"])

    def test_278_hydromet_and_150_mixed_stations_are_not_comparable(self):
        value = record()
        by_id = {item["observation_id"]: item for item in value["observations"]}
        comparison = compare_observations(by_id["nea_hydromet_278"], by_id["undp_mixed_stations_150"])
        self.assertFalse(comparison["comparable"])
        self.assertIn("unit:mismatch", comparison["reasons"])
        self.assertIn("metric:mismatch", comparison["reasons"])

    def test_monitoring_and_server_integration_do_not_prove_operational_warning(self):
        stages = record()["observed_stages"]
        self.assertEqual(assess_claim(stages, "monitoring_assets_reported")["status"], "supported_by_snapshot")
        self.assertEqual(assess_claim(stages, "server_integrated_monitoring")["status"], "supported_by_snapshot")
        operational = assess_claim(stages, "operational_warning")
        self.assertEqual(operational["status"], "not_established_by_snapshot")
        self.assertIn("warning_issued", operational["missing_evidence_stages"])
        self.assertIn("delivery_verified", operational["missing_evidence_stages"])

    def test_nea_warning_dissemination_capability_is_not_event_delivery(self):
        stages = record()["observed_stages"]
        self.assertEqual(assess_claim(stages, "warning_dissemination_capability")["status"], "supported_by_snapshot")
        self.assertEqual(assess_claim(stages, "operational_warning")["status"], "not_established_by_snapshot")

    def test_mhdris_deployment_does_not_prove_public_data_access(self):
        result = assess_claim(record()["observed_stages"], "public_risk_data_access")
        self.assertEqual(result["status"], "not_established_by_snapshot")
        self.assertIn("data_sharing_protocol_agreed", result["missing_evidence_stages"])
        self.assertIn("public_data_access_confirmed", result["missing_evidence_stages"])

    def test_complete_synthetic_chain_can_support_impact_claim(self):
        stages = {
            "monitoring_installed", "warning_dissemination_capability",
            "forecast_or_threshold", "warning_issued", "delivery_verified",
            "human_receipt_verified", "protective_action_verified", "impact_evaluated",
        }
        self.assertEqual(assess_claim(stages, "impact_reduction")["status"], "supported_by_snapshot")

    def test_unknown_claim_or_stage_is_rejected(self):
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "unknown claim_type"):
            assess_claim(record()["observed_stages"], "national_effectiveness")
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "unknown stage"):
            assess_claim(["monitoring_installed", "impact_guaranteed"], "monitoring_assets_reported")

    def test_boolean_count_is_rejected(self):
        value = record()
        value["observations"][0]["value"] = True
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "non-negative integer"):
            validate_georgia_landslide_evidence_record(value)

    def test_unknown_source_reference_is_rejected(self):
        value = record()
        value["observations"][0]["source_id"] = "unknown_source"
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "unknown source_id"):
            validate_georgia_landslide_evidence_record(value)

    def test_duplicate_observation_id_is_rejected(self):
        value = record()
        value["observations"][1]["observation_id"] = value["observations"][0]["observation_id"]
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "observation_id must be unique"):
            validate_georgia_landslide_evidence_record(value)

    def test_unhashable_observed_stage_is_rejected_cleanly(self):
        value = record()
        value["observed_stages"][0] = ["monitoring_installed"]
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "unknown stage"):
            validate_georgia_landslide_evidence_record(value)

    def test_unhashable_unit_is_rejected_cleanly(self):
        value = record()
        value["observations"][0]["unit"] = ["landslide_body"]
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "unit is not approved"):
            validate_georgia_landslide_evidence_record(value)

    def test_unhashable_source_type_is_rejected_cleanly(self):
        value = record()
        value["sources"][0]["source_type"] = ["primary_agency_page"]
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "source_type is not approved"):
            validate_georgia_landslide_evidence_record(value)

    def test_private_site_data_are_rejected(self):
        value = record()
        value["privacy"]["exact_site_coordinates_included"] = True
        with self.assertRaisesRegex(GeorgiaLandslideEvidenceError, "exclude private and raw data"):
            validate_georgia_landslide_evidence_record(value)


if __name__ == "__main__":
    unittest.main()
