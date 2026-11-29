from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.water_evidence import validate_water_evidence_claim

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY = ROOT / "data/noema-006/water-evidence-ontology.json"
SCHEMA = ROOT / "data/noema-006/water-evidence-ontology.schema.json"


class AquaSignalWaterEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = json.loads(ONTOLOGY.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_ontology_matches_closed_schema_and_has_unique_classes(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.ontology))
        self.assertEqual(errors, [])
        ids = [item["id"] for item in self.ontology["classes"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {
            "perceived_risk", "experienced_harm", "experiential_water_insecurity",
            "laboratory_measurement", "regulatory_compliance", "service_access",
        })

    def test_ontology_preserves_water_quality_boundary_for_service_ladder(self):
        rule = "A service-ladder category without the required water-quality data cannot be interpreted as safely managed; the PLOS Water 2025 case study reports at-least-basic as its highest class because necessary water-quality data were not collected."
        self.assertIn(rule, self.ontology["cross_construct_rules"])
        hwise = next(item for item in self.ontology["source_notes"] if item["id"] == "HWISE-WASH-INTERVENTION")
        self.assertIn("at-least basic", hwise["note"])
        self.assertIn("water-quality data", hwise["note"])

    def test_perception_can_only_support_a_perception_claim(self):
        context = {
            "source_id": "wrp-2019", "survey_question_id": "WP20721",
            "survey_wave": "2019", "population": "surveyed_adults",
            "weighting": "publisher_population_weight", "denominator": 148585,
            "reference_period": "next_two_years",
        }
        result = validate_water_evidence_claim("perceived_risk", "perceived_safety_concern", context)
        self.assertTrue(result["validated"])
        with self.assertRaisesRegex(ValueError, "cannot support claim"):
            validate_water_evidence_claim("perceived_risk", "measured_analyte_concentration", context)

    def test_experienced_harm_is_not_a_contamination_measure(self):
        context = {
            "source_id": "wrp-2025", "survey_question_id": "WP22443",
            "survey_wave": "2025", "population": "surveyed_adults",
            "weighting": "PROJWT", "denominator": 143459,
            "reference_period": "past_two_years",
            "response_code_definition": "codes_1_and_3_personally_experienced",
        }
        result = validate_water_evidence_claim("experienced_harm", "self_reported_experienced_harm", context)
        self.assertTrue(result["validated"])
        with self.assertRaisesRegex(ValueError, "cannot support claim"):
            validate_water_evidence_claim("experienced_harm", "parameter_specific_compliance_assessment", context)

    def test_experiential_water_insecurity_requires_instrument_and_site_context(self):
        context = {
            "source_id": "plos-water-2025", "instrument_id": "HWISE",
            "instrument_version": "study_defined", "population": "study_households",
            "sample_size": 83, "study_site": "Nepal", "reference_period": "study_follow_up",
            "scoring_rule": "published_HWISE_scoring",
        }
        result = validate_water_evidence_claim("experiential_water_insecurity", "household_water_insecurity", context)
        self.assertTrue(result["validated"])
        with self.assertRaisesRegex(ValueError, "missing required context"):
            validate_water_evidence_claim("experiential_water_insecurity", "household_water_insecurity", {"source_id": "x"})

    def test_laboratory_result_requires_analyte_matrix_method_and_sampling_frame(self):
        context = {
            "source_id": "lab-aggregate", "analyte": "E_coli",
            "water_matrix": "potable_network", "unit": "CFU_100mL",
            "analytical_method_id": "method-1", "sampling_frame_id": "frame-1",
            "period_start": "2026-01-01", "period_end": "2026-01-31",
            "detection_limit_status": "reported", "sample_count": 1,
        }
        self.assertTrue(validate_water_evidence_claim("laboratory_measurement", "measured_analyte_concentration", context)["validated"])
        for sample_count in (True, 0, -1, 1.5):
            invalid = {**context, "sample_count": sample_count}
            with self.subTest(sample_count=sample_count), self.assertRaisesRegex(ValueError, "sample_count"):
                validate_water_evidence_claim("laboratory_measurement", "measured_analyte_concentration", invalid)
        with self.assertRaisesRegex(ValueError, "authorised assessment"):
            validate_water_evidence_claim("laboratory_measurement", "potability_verdict", context)

    def test_regulatory_compliance_requires_standard_and_valid_denominator(self):
        context = {
            "source_id": "regulatory-report", "standard_id": "national-standard",
            "standard_version": "2024", "analyte": "E_coli", "limit_value": 0,
            "limit_unit": "CFU_100mL", "comparison_operator": "<=", "water_matrix": "potable_network",
            "analytical_method_id": "method-1", "sampling_frame_id": "frame-1",
            "period_start": "2026-01-01", "period_end": "2026-12-31",
            "numerator": 4, "denominator": 20,
        }
        self.assertTrue(validate_water_evidence_claim("regulatory_compliance", "parameter_specific_compliance_assessment", context)["validated"])
        for invalid_fields in (
            {"numerator": True}, {"numerator": 21}, {"denominator": False},
            {"limit_value": True}, {"limit_value": -1}, {"limit_value": float("inf")},
            {"comparison_operator": "approximately"}, {"comparison_operator": []},
        ):
            invalid = {**context, **invalid_fields}
            with self.subTest(invalid_fields=invalid_fields), self.assertRaises(ValueError):
                validate_water_evidence_claim("regulatory_compliance", "parameter_specific_compliance_assessment", invalid)

    def test_service_access_does_not_support_quality_or_compliance_claims(self):
        context = {
            "source_id": "service-report", "supply_type_scope": "piped_network",
            "geography_level": "municipality", "period_start": "2026-01-01",
            "period_end": "2026-12-31", "denominator": 1000,
        }
        self.assertTrue(validate_water_evidence_claim("service_access", "service_access_reliability", context)["validated"])
        with self.assertRaisesRegex(ValueError, "cannot support claim"):
            validate_water_evidence_claim("service_access", "measured_analyte_concentration", context)

    def test_no_evidence_class_can_issue_an_overall_potability_verdict(self):
        for evidence_class, claims in (
            ("perceived_risk", {"source_id": "x", "survey_question_id": "q", "survey_wave": "2025", "population": "p", "weighting": "w", "denominator": 1, "reference_period": "r"}),
            ("experienced_harm", {"source_id": "x", "survey_question_id": "q", "survey_wave": "2025", "population": "p", "weighting": "w", "denominator": 1, "reference_period": "r", "response_code_definition": "c"}),
            ("experiential_water_insecurity", {"source_id": "x", "instrument_id": "HWISE", "instrument_version": "1", "population": "p", "sample_size": 1, "study_site": "s", "reference_period": "r", "scoring_rule": "s"}),
            ("laboratory_measurement", {"source_id": "x", "analyte": "Ecoli", "water_matrix": "potable_network", "unit": "CFU", "analytical_method_id": "m", "sampling_frame_id": "f", "period_start": "2026-01-01", "period_end": "2026-01-31", "detection_limit_status": "reported"}),
            ("regulatory_compliance", {"source_id": "x", "standard_id": "s", "standard_version": "1", "water_matrix": "potable_network", "analytical_method_id": "m", "sampling_frame_id": "f", "period_start": "2026-01-01", "period_end": "2026-01-31", "numerator": 0, "denominator": 1}),
            ("service_access", {"source_id": "x", "supply_type_scope": "piped_network", "geography_level": "municipality", "period_start": "2026-01-01", "period_end": "2026-01-31", "denominator": 1}),
        ):
            with self.subTest(evidence_class=evidence_class), self.assertRaisesRegex(ValueError, "authorised assessment"):
                validate_water_evidence_claim(evidence_class, "potability_verdict", claims)

    def test_unknown_evidence_class_and_non_mapping_context_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "unsupported water evidence class"):
            validate_water_evidence_claim("unknown", "perceived_safety_concern", {})
        with self.assertRaisesRegex(ValueError, "context must be a mapping"):
            validate_water_evidence_claim("perceived_risk", "perceived_safety_concern", [])


if __name__ == "__main__":
    unittest.main()
