from __future__ import annotations

import copy
import json
import unittest

from scripts.validate_noema009_hcf_wash_pilot_protocol import (
    PROTOCOL,
    SCHEMA,
    load_and_validate,
    validate_invariants,
)


PREPRINT = PROTOCOL.parents[2] / "research/preprints/NOEMA-2026-089-georgia-hcf-wash-feasibility-pilot.md"


class GeorgiaHcfWashPilotProtocolTests(unittest.TestCase):
    def setUp(self):
        self.protocol = load_and_validate()
        self.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_frozen_protocol_validates_as_design_only(self):
        result = validate_invariants(self.protocol)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["study_id"], "NOEMA-2026-089")
        self.assertEqual(result["assessment_months"], [0, 6, 12])
        self.assertFalse(result["causal_effect_claim_permitted"])

    def test_no_fixed_sample_size_or_effectiveness_power_is_claimed(self):
        self.assertIsNone(self.protocol["sample_size"]["fixed_facility_count"])
        self.assertFalse(self.protocol["sample_size"]["powered_for_effectiveness"])
        self.assertIn("intracluster_correlation", self.protocol["sample_size"]["required_inputs"])

    def test_no_patient_or_exact_location_data_are_allowed(self):
        privacy = self.protocol["privacy_and_publication"]
        impact = self.protocol["impact_boundary"]
        self.assertFalse(privacy["patient_level_data_allowed"])
        self.assertFalse(privacy["facility_names_allowed"])
        self.assertFalse(privacy["exact_coordinates_allowed"])
        self.assertFalse(impact["patient_level_data_collected"])
        self.assertFalse(impact["healthcare_associated_infection_rates_collected"])

    def test_intervention_and_implementation_strategy_are_separate(self):
        design = self.protocol["design"]
        self.assertNotEqual(design["intervention"], design["implementation_strategy"])
        self.assertIn("facilitation", design["implementation_strategy"])
        self.assertIn("adaptations", design["fidelity_and_adaptation"])

    def test_five_primary_domains_remain_separate(self):
        domains = self.protocol["domains"]["primary"]
        self.assertEqual(
            domains,
            ["water", "sanitation", "healthcare_waste_management", "hand_hygiene", "environmental_cleaning"],
        )
        self.assertNotIn("overall_wash_score", domains)

    def test_missingness_is_not_zero_or_compliance(self):
        self.assertIn("as zero", self.protocol["analysis"]["missingness"])
        self.assertIn("not-observed", self.protocol["analysis"]["missingness"])

    def test_nonrandomised_feasibility_source_is_not_mislabelled_as_trial_or_guideline(self):
        source = next(item for item in self.protocol["sources"] if item["doi"] == "10.1186/s40814-019-0499-1")
        self.assertEqual(source["type"], "methodological_editorial")

    def test_nonrandomised_feasibility_reporting_guidance_is_present(self):
        source = next(item for item in self.protocol["sources"] if item["doi"] == "10.1186/s40814-019-0499-1")
        self.assertIn("non-randomised pilot/feasibility studies", source["use"])
        self.assertIn("adapting relevant CONSORT", source["use"])

    def test_stari_is_primary_reporting_guidance_and_consort_scope_is_limited(self):
        stari = next(item for item in self.protocol["sources"] if item["doi"] == "10.1136/bmj.i6795")
        consort = next(item for item in self.protocol["sources"] if item["doi"] == "10.1186/s40814-016-0105-8")
        self.assertIn("broad range", stari["use"])
        self.assertIn("not claimed as directly applicable", consort["use"])

    def test_pilot_cluster_sample_size_source_metadata_is_correct(self):
        source = next(item for item in self.protocol["sources"] if item["doi"] == "10.1186/s40814-023-01384-1")
        self.assertEqual(source["authors"], ["Hemming K", "Taljaard M", "Gkini E", "Bishop J"])

    def test_randomized_effectiveness_design_is_deferred(self):
        self.assertEqual(self.protocol["design"]["randomization"], "none_in_feasibility_phase")
        self.assertIn("intracluster correlation", self.protocol["analysis"]["future_effectiveness_design"])
        self.assertIn("not the default", self.protocol["analysis"]["future_effectiveness_design"])

    def test_causal_claim_mutation_is_rejected(self):
        mutated = copy.deepcopy(self.protocol)
        mutated["design"]["causal_effect_claim_permitted"] = True
        with self.assertRaises(Exception):
            validate_invariants(mutated)

    def test_patient_data_mutation_is_rejected(self):
        mutated = copy.deepcopy(self.protocol)
        mutated["privacy_and_publication"]["patient_level_data_allowed"] = True
        with self.assertRaises(Exception):
            validate_invariants(mutated)

    def test_fixed_sample_size_mutation_is_rejected(self):
        mutated = copy.deepcopy(self.protocol)
        mutated["sample_size"]["fixed_facility_count"] = 12
        with self.assertRaises(Exception):
            validate_invariants(mutated)

    def test_observed_status_mutation_is_rejected(self):
        mutated = copy.deepcopy(self.protocol)
        mutated["status"] = "observed"
        with self.assertRaises(Exception):
            validate_invariants(mutated)

    def test_unknown_top_level_field_is_rejected_by_closed_schema(self):
        mutated = copy.deepcopy(self.protocol)
        mutated["facility_name"] = "not allowed"
        errors = list(__import__("jsonschema").Draft202012Validator(self.schema).iter_errors(mutated))
        self.assertTrue(errors)

    def test_protocol_contains_no_raw_facility_or_patient_fields(self):
        forbidden = {"patient_name", "patient_id", "facility_name", "latitude", "longitude", "raw_facility_id", "secret_key"}

        def visit(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    self.assertNotIn(key, forbidden)
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)

        visit(self.protocol)

    def test_pilot_sample_size_bibliography_matches_verified_source(self):
        content = PREPRINT.read_text(encoding="utf-8")
        self.assertIn("Hemming K, Taljaard M, Gkini E, Bishop J. (2023)", content)
        self.assertNotIn("Avery KNL", content)

    def test_preprint_uses_repository_safe_markdown_citations(self):
        content = PREPRINT.read_text(encoding="utf-8")
        self.assertNotIn("<Cite", content)
        self.assertIn("https://doi.org/10.3390/ijerph22050708", content)
        self.assertIn("https://doi.org/10.1136/bmj.h391", content)

    def test_progression_thresholds_are_not_invented(self):
        self.assertEqual(self.protocol["progression_criteria"]["status"], "thresholds_not_yet_set")
        self.assertIn("does not set operational pass/fail thresholds", self.protocol["progression_criteria"]["approval"])


if __name__ == "__main__":
    unittest.main()
