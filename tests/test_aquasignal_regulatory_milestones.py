import copy
import json
import unittest
from pathlib import Path

from noema_core.regulatory_milestones import validate_regulatory_milestones


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/georgia-water-regulatory-milestones-2026-11-29.json"


class AquaSignalRegulatoryMilestoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))

    def test_snapshot_is_valid_for_run89_date(self):
        self.assertEqual(
            validate_regulatory_milestones(self.record, as_of="2026-11-29"),
            (),
        )

    def test_annual_nea_plan_is_due_two_days_after_snapshot(self):
        milestone = next(
            item for item in self.record["milestones"]
            if item["id"] == "GE-NEA-ANNUAL-WATER-MONITORING-PLAN"
        )
        self.assertEqual(milestone["deadline"], "2026-12-01")
        self.assertEqual(milestone["status"], "due_soon")
        self.assertIn("not verified", milestone["status_evidence"])

    def test_2027_article_37_obligations_are_future_due_not_overdue(self):
        future = [item for item in self.record["milestones"] if item["status"] == "future_due"]
        self.assertGreaterEqual(len(future), 10)
        self.assertTrue(all(item["deadline"] == "2027-09-01" for item in future))
        self.assertTrue(all("2027-09-01" in item["status_evidence"] or "not verified" in item["status_evidence"] for item in future))

    def test_new_well_registry_excludes_legacy_wells_and_does_not_guarantee_sampling(self):
        well = next(item for item in self.record["milestones"] if item["id"] == "GE-NEW-DRINKING-WELL-REGISTRY")
        self.assertEqual(well["status"], "in_force_scope_limited")
        self.assertTrue(any("before 2026-09-01" in x for x in well["scope_limitations"]))
        self.assertTrue(any("no water sample was taken" in x for x in well["data_quality_limits"]))
        self.assertIn("personal", well["privacy_boundary"].lower())

    def test_no_personal_identifiers_or_coordinates_are_stored(self):
        forbidden = {"personal_id", "phone_number", "email_address", "owner_name", "exact_coordinates", "cadastral_code"}
        def walk(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    self.assertNotIn(key, forbidden)
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(self.record)

    def test_validator_rejects_due_soon_after_deadline(self):
        changed = copy.deepcopy(self.record)
        changed["milestones"][0]["deadline"] = "2026-11-28"
        errors = validate_regulatory_milestones(changed, as_of="2026-11-29")
        self.assertTrue(any("due_soon" in error for error in errors))

    def test_validator_rejects_unknown_sources_and_duplicate_ids(self):
        changed = copy.deepcopy(self.record)
        changed["milestones"][0]["source_ids"] = ["MISSING-SOURCE"]
        changed["milestones"].append(copy.deepcopy(changed["milestones"][0]))
        errors = validate_regulatory_milestones(changed, as_of="2026-11-29")
        self.assertTrue(any("unknown source ids" in error for error in errors))
        self.assertTrue(any("milestone ids must be unique" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

    def test_past_due_grouped_acts_are_unverified_not_noncompliant(self):
        grouped = next(
            item for item in self.record["milestones"]
            if item["id"] == "GE-2026-09-01-REMAINING-IMPLEMENTING-ACTS"
        )
        self.assertEqual(grouped["status"], "overdue_unverified")
        self.assertEqual(grouped["deadline"], "2026-09-01")
        self.assertIn("not a finding", grouped["status_evidence"])
        self.assertIn("river_basin_boundary_act", grouped["verification_items"])

    def test_validator_rejects_future_deadline_marked_overdue(self):
        changed = copy.deepcopy(self.record)
        grouped = next(
            item for item in changed["milestones"]
            if item["id"] == "GE-2026-09-01-REMAINING-IMPLEMENTING-ACTS"
        )
        grouped["deadline"] = "2027-09-01"
        errors = validate_regulatory_milestones(changed, as_of="2026-11-29")
        self.assertTrue(any("overdue_unverified" in error for error in errors))
