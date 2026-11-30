from __future__ import annotations

import json
import unittest
from pathlib import Path

import jsonschema

from noema_core.aquasignal_authority_scope import evaluate_authority_scope

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-006"


class AquaSignalAuthorityScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((DATA / "water-data-authority-crosswalk-2026-11-30.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((DATA / "water-data-authority-crosswalk-2026-11-30.schema.json").read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        jsonschema.validate(self.snapshot, self.schema)

    def test_environmental_water_monitoring_routes_to_nea(self):
        result = evaluate_authority_scope("state_water_resource_monitoring", "NEA")
        self.assertEqual(result["status"], "statutory_role_match")
        self.assertEqual(result["expected_authority"], "NEA")

    def test_drinking_water_state_control_routes_to_nfa(self):
        result = evaluate_authority_scope("drinking_water_quality_state_control", "NFA")
        self.assertEqual(result["status"], "statutory_role_match")
        self.assertEqual(result["expected_authority"], "NFA")

    def test_crossed_authorities_are_rejected(self):
        self.assertEqual(
            evaluate_authority_scope("state_water_resource_monitoring", "NFA")["status"],
            "authority_scope_mismatch",
        )
        self.assertEqual(
            evaluate_authority_scope("drinking_water_quality_state_control", "NEA")["status"],
            "authority_scope_mismatch",
        )

    def test_unknown_purpose_requires_legal_review(self):
        result = evaluate_authority_scope("groundwater_station_registry", "NEA")
        self.assertEqual(result["status"], "legal_scope_review_required")
        self.assertIsNone(result["expected_authority"])

    def test_predeadline_snapshot_does_not_claim_non_submission(self):
        deadline = self.snapshot["plan_deadline"]
        self.assertEqual(deadline["status"], "upcoming_not_due")
        self.assertEqual(deadline["submission_deadline"], "2026-12-01")
        self.assertFalse(deadline["submission_receipt_located"])
        self.assertFalse(deadline["approval_instrument_located"])
        self.assertFalse(deadline["public_plan_located"])
        self.assertIn("no conclusion about non-submission", deadline["interpretation"])

    def test_role_match_never_authorizes_data_release(self):
        for purpose, authority in (
            ("state_water_resource_monitoring", "NEA"),
            ("drinking_water_quality_state_control", "NFA"),
        ):
            result = evaluate_authority_scope(purpose, authority)
            self.assertFalse(result["data_release_authorized"])
            self.assertTrue(result["access_and_reuse_review_required"])


if __name__ == "__main__":
    unittest.main()
