from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/noema-009/wash-fit-2025-systematic-review-evidence.json"
SNAPSHOT_SCHEMA = ROOT / "data/noema-009/wash-fit-2025-systematic-review-evidence.schema.json"
CONTRACT_SCHEMA = ROOT / "data/noema-009/wash-fit-evaluation-contract.schema.json"

class WashFitEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        cls.snapshot_schema = json.loads(SNAPSHOT_SCHEMA.read_text(encoding="utf-8"))
        cls.contract_schema = json.loads(CONTRACT_SCHEMA.read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.snapshot_schema)
        Draft202012Validator(self.snapshot_schema, format_checker=FormatChecker()).validate(self.snapshot)

    def test_study_design_counts_reconcile_to_31(self):
        counts = self.snapshot["review"]["study_design_counts"]
        self.assertEqual(sum(counts.values()), self.snapshot["review"]["included_studies_in_synthesis"])
        self.assertEqual(self.snapshot["review"]["included_articles"], 24)
        self.assertEqual(self.snapshot["review"]["one_who_report_case_studies_counted_separately"], 8)

    def test_derived_shares_reproduce_from_published_counts(self):
        review = self.snapshot["review"]
        metrics = self.snapshot["derived_metrics"]
        n = review["included_studies_in_synthesis"]
        self.assertEqual(metrics["quantitative_output_share_pct"], round(100 * review["evidence_reporting"]["quantitative_service_outputs"] / n, 4))
        self.assertEqual(metrics["longitudinal_output_change_share_pct"], round(100 * review["evidence_reporting"]["longitudinal_output_changes"] / n, 4))
        self.assertEqual(metrics["quantitative_outcome_share_pct"], round(100 * review["evidence_reporting"]["quantitative_outcomes"] / n, 4))
        self.assertEqual(metrics["studies_with_10plus_facilities_share_pct"], round(100 * review["facility_counts"]["studies_reporting_10_or_more_facilities"] / n, 4))

    def test_no_direct_impact_or_rigorous_control_is_claimed(self):
        evidence = self.snapshot["review"]["evidence_reporting"]
        self.assertEqual(evidence["directly_measured_impacts"], 0)
        self.assertEqual(evidence["rigorous_control_groups"], 0)
        self.assertFalse(self.snapshot["interpretation"]["causal_effect_claim_permitted"])
        self.assertFalse(self.snapshot["interpretation"]["georgia_specific_effect_established"])

    def test_review_scope_and_version_limitations_are_preserved(self):
        methods = self.snapshot["review"]["methods"]
        self.assertIn("single author", methods["screening"].lower())
        self.assertIn("first edition", methods["implementation_version"].lower())
        self.assertEqual(self.snapshot["review"]["search_strategy"]["peer_reviewed_search_date"], "2024-02-13")
        self.assertEqual(self.snapshot["review"]["search_strategy"]["grey_literature_search_date"], "2024-02-06")

    def test_synthetic_logic_model_contract_is_accepted(self):
        example = {
            "schema_version": 1,
            "record_status": "synthetic_example_only",
            "facility_ref": "hmac:v1:" + "0" * 64,
            "wsh_fit_edition": "second_edition_2022",
            "period": {"start_date": "2026-01-01", "end_date": "2026-06-30"},
            "geography": {"region_code": "SYN-REGION-01", "municipality_code": "SYN-MUN-001", "settlement_type": "rural"},
            "logic_model_stage": "output",
            "service_domain": "environmental_cleaning",
            "indicator_id": "clean_staff_training_pct",
            "value": {"numerator": 8, "denominator": 10, "unit": "percent", "value": 80},
            "source": {"source_uri": None, "source_sha256": None, "methodology_version": "synthetic-v1", "rights_status": "not_applicable", "measurement_date": "2026-06-30"},
            "evaluation": {"design": "repeated_measures", "comparison_group_present": False, "repeated_assessments": True, "preregistered": False, "independent_review_status": "not_requested", "causal_claim_status": "descriptive_only"},
            "privacy": {"patient_level_data_included": False, "direct_identifiers_included": False, "facility_name_included": False, "exact_coordinates_included": False, "authorization_status": "not_required"}
        }
        Draft202012Validator.check_schema(self.contract_schema)
        Draft202012Validator(self.contract_schema, format_checker=FormatChecker()).validate(example)

    def test_contract_rejects_patient_level_data_and_exact_coordinates(self):
        validator = Draft202012Validator(self.contract_schema, format_checker=FormatChecker())
        base = {
            "schema_version": 1, "record_status": "synthetic_example_only",
            "facility_ref": "hmac:v1:" + "1" * 64, "wsh_fit_edition": "second_edition_2022",
            "period": {"start_date": "2026-01-01", "end_date": "2026-06-30"},
            "geography": {"region_code": "SYN-REGION-01", "municipality_code": "SYN-MUN-001", "settlement_type": "rural"},
            "logic_model_stage": "outcome", "service_domain": "water", "indicator_id": "water_availability",
            "value": {"numerator": 8, "denominator": 10, "unit": "percent", "value": 80},
            "source": {"source_uri": None, "source_sha256": None, "methodology_version": "synthetic-v1", "rights_status": "not_applicable", "measurement_date": "2026-06-30"},
            "evaluation": {"design": "descriptive", "comparison_group_present": False, "repeated_assessments": False, "preregistered": False, "independent_review_status": "not_requested", "causal_claim_status": "descriptive_only"},
            "privacy": {"patient_level_data_included": False, "direct_identifiers_included": False, "facility_name_included": False, "exact_coordinates_included": False, "authorization_status": "not_required"}
        }
        patient = copy.deepcopy(base); patient["patient_id"] = "synthetic-patient"
        coords = copy.deepcopy(base); coords["geography"]["latitude"] = 41.7
        with self.assertRaises(ValidationError): validator.validate(patient)
        with self.assertRaises(ValidationError): validator.validate(coords)

    def test_observed_aggregate_requires_approved_rights_and_authorization(self):
        validator = Draft202012Validator(self.contract_schema, format_checker=FormatChecker())
        example = {
            "schema_version": 1, "record_status": "observed_aggregate",
            "facility_ref": "hmac:v1:" + "2" * 64, "wsh_fit_edition": "second_edition_2022",
            "period": {"start_date": "2026-01-01", "end_date": "2026-06-30"},
            "geography": {"region_code": "GEO-REG-01", "municipality_code": "GEO-MUN-001", "settlement_type": "rural"},
            "logic_model_stage": "output", "service_domain": "water", "indicator_id": "water_availability",
            "value": {"numerator": 8, "denominator": 10, "unit": "percent", "value": 80},
            "source": {"source_uri": "https://example.org/aggregate.csv", "source_sha256": "a" * 64, "methodology_version": "v1", "rights_status": "pending", "measurement_date": "2026-06-30"},
            "evaluation": {"design": "descriptive", "comparison_group_present": False, "repeated_assessments": False, "preregistered": False, "independent_review_status": "not_requested", "causal_claim_status": "descriptive_only"},
            "privacy": {"patient_level_data_included": False, "direct_identifiers_included": False, "facility_name_included": False, "exact_coordinates_included": False, "authorization_status": "pending"}
        }
        with self.assertRaises(ValidationError): validator.validate(example)

if __name__ == "__main__":
    unittest.main()
