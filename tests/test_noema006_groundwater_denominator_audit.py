from __future__ import annotations
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from noema_core.monitoring_counts import audit_groundwater_denominators
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/noema-006/groundwater-2024-denominator-audit-2026-11-29.json"
SCHEMA=ROOT/"data/noema-006/groundwater-2024-denominator-audit.schema.json"
class GroundwaterDenominatorAuditTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.snapshot=json.loads(DATA.read_text(encoding="utf-8"))
  cls.schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
  cls.audit=audit_groundwater_denominators(cls.snapshot)
 def test_closed_schema_validates(self):
  Draft202012Validator.check_schema(self.schema)
  self.assertEqual(list(Draft202012Validator(self.schema,format_checker=FormatChecker()).iter_errors(self.snapshot)),[])
 def test_reported_72_vs_66_plus_8_remains_unresolved(self):
  self.assertEqual(self.audit["reported_monitoring_points"],72)
  self.assertEqual(self.audit["wells_plus_springs_if_disjoint"],74)
  self.assertEqual(self.audit["conditional_difference_if_disjoint"],2)
  self.assertEqual(self.audit["component_reconciliation"],"unresolved_reported_count_difference")
 def test_sample_categories_sum_but_percentages_remain_blocked(self):
  self.assertEqual(self.audit["analysis_category_sum"],394)
  self.assertTrue(self.audit["category_sum_matches_reported_total"])
  self.assertFalse(self.audit["category_percentages_allowed"])
  self.assertEqual(self.audit["category_exclusivity"],"not_stated")
 def test_nitrate_fieldwork_points_are_not_positive_detections(self):
  self.assertEqual(self.audit["nitrate_field_study_points"],42)
  self.assertIsNone(self.audit["confirmed_nitrate_positive_points"])
  self.assertFalse(self.audit["nitrate_positive_prevalence_allowed"])
 def test_56_to_88_target_is_not_compared_with_72_points(self):
  self.assertIsNone(self.audit["target_progress_percentage"])
  self.assertFalse(self.audit["target_comparable_to_assessed_points"])
 def test_administrative_units_are_not_device_counts(self):
  automatic=self.snapshot["reported_counts"]["automatic_monitoring"]
  self.assertEqual((automatic["district_units"],automatic["regional_administrations"]),(11,8))
  self.assertIsNone(automatic["automatic_device_count"])
 def test_nea_archive_remains_unretrieved(self):
  source=self.snapshot["related_new_primary_source"]
  self.assertFalse(source["archive_retrieved"])
  self.assertFalse(source["archive_contents_inspected"])
  self.assertIsNone(source["archive_sha256"])
  self.assertFalse(source["reuse_terms_verified"])

 def test_treaty_depositary_status_is_separate_from_voluntary_report(self):
  status=self.snapshot["protocol_status"]
  self.assertEqual(status["georgia"]["signature_date"],"1999-06-17")
  self.assertFalse(status["georgia"]["ratification_or_accession_recorded"])
  self.assertEqual(status["georgia"]["status"],"signatory_not_party")
  self.assertEqual(status["2025_submission"]["basis"],"non_party_summary_submission")
  self.assertFalse(status["2025_submission"]["protocol_party_reporting_obligation_applies"])
  self.assertEqual(status["2025_submission"]["invitation_basis"],"not_stated")
  self.assertFalse(status["2025_submission"]["formal_party_compliance_inferred"])

if __name__=="__main__":
 unittest.main()
