from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-007/georgia-fp068-implementation-evidence-2026-11-29.json"
SCHEMA = ROOT / "data/noema-007/georgia-fp068-implementation-evidence.schema.json"


class GeorgiaFP068EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_georgia_fp068_evidence_ledger_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(
            self.schema, format_checker=FormatChecker()
        ).validate(self.data)

    def test_no_overall_readiness_score_or_unsupported_aggregate(self):
        self.assertNotIn("overall_readiness_score", self.data)
        self.assertGreaterEqual(len(self.data["components"]), 8)
        for component in self.data["components"]:
            self.assertTrue(component["source_refs"])
            self.assertTrue(component["limitations"])

    def test_installed_station_count_is_not_operational_uptime(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "observation_network"
        )
        self.assertEqual(component["status"], "installed_reported")
        self.assertEqual(
            component["verification"],
            "publisher_reported_not_independently_verified",
        )
        self.assertEqual(component["measures"][0]["value"], 150)
        self.assertEqual(component["measures"][0]["denominator"], 154)

    def test_warning_communication_and_preparedness_remain_separate(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "mhews_pillar_scorecard"
        )
        measures = {item["name"]: item["value"] for item in component["measures"]}
        self.assertEqual(measures["pillar_1_disaster_risk_knowledge"], "high")
        self.assertEqual(
            measures["pillar_2_detection_observation_monitoring_forecasting"],
            "high",
        )
        self.assertEqual(measures["pillar_3_warning_communication"], "moderate")
        self.assertEqual(measures["pillar_4_preparedness_response"], "moderate")

    def test_lorta_baseline_is_not_an_impact_result(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "lorta_impact_evaluation"
        )
        measures = {item["name"]: item["value"] for item in component["measures"]}
        self.assertEqual(component["status"], "baseline_collected_endline_pending")
        self.assertEqual(measures["baseline_households"], 2103)
        self.assertEqual(
            measures["treatment_group"] + measures["control_group"],
            measures["baseline_households"],
        )
        self.assertEqual(measures["endline_report_expected"], "2027-07")
        self.assertIn("No household-level data", component["limitations"][0])

    def test_seven_basin_consultation_is_not_final_adoption(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "basin_risk_management_plans"
        )
        measures = {item["name"]: item["value"] for item in component["measures"]}
        self.assertEqual(measures["seven_basin_consultation_date"], "2026-11-25")
        self.assertEqual(measures["basins_discussed_in_consultation"], 7)
        self.assertIn(
            "nea_seven_basin_consultation_2026_11_25",
            component["source_refs"],
        )
        self.assertTrue(
            any("not final approval" in item for item in component["limitations"])
        )

    def test_cop31_showcase_is_not_delivery_evidence(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "nea_ict_and_mobile_warning"
        )
        measures = {item["name"]: item["value"] for item in component["measures"]}
        self.assertEqual(measures["cop31_presentation_date"], "2026-11-16")
        self.assertIn("nea_cop31_2026", component["source_refs"])
        self.assertTrue(
            any("do not quantify alert delivery" in item for item in component["limitations"])
        )

    def test_community_based_risk_management_preserves_distinct_stages(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "community_based_risk_management"
        )
        measures = {item["name"]: item for item in component["measures"]}
        self.assertEqual(measures["vulnerable_communities_identified"]["value"], 100)
        self.assertEqual(measures["western_communities_with_planning_reported"]["value"], 45)
        self.assertEqual(
            measures["western_communities_with_non_structural_measures_underway"]["value"],
            15,
        )
        self.assertEqual(
            measures["western_communities_implementation_started_2025_fall"]["value"],
            30,
        )
        self.assertEqual(
            measures["eastern_communities_targeted_from_2026"]["value"], 50
        )
        self.assertIn(
            "does not provide a dated completion",
            measures["eastern_communities_targeted_from_2026"]["note"],
        )

    def test_flood_protection_site_residual_is_explicitly_unreported(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "flood_protection_infrastructure"
        )
        measures = {item["name"]: item for item in component["measures"]}
        self.assertEqual(measures["planned_sites"]["value"], 15)
        self.assertEqual(measures["completed_sites"]["value"], 12)
        self.assertEqual(
            measures["largest_gcf_funded_site"]["value"], "under_construction"
        )
        self.assertEqual(
            measures["residual_sites_without_individual_status"]["value"], 2
        )
        self.assertIn(
            "not evidence that they are inactive",
            measures["residual_sites_without_individual_status"]["note"],
        )
        self.assertEqual(
            component["verification"],
            "publisher_reported_not_independently_verified",
        )

    def test_education_and_training_counts_are_outputs_not_impact(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "community_education_capacity"
        )
        measures = {item["name"]: item["value"] for item in component["measures"]}
        self.assertEqual(
            measures["municipalities_with_information_or_education_activities"], 46
        )
        self.assertEqual(measures["people_trained"], ">10000")
        self.assertEqual(measures["young_people_in_green_camp"], ">200")
        self.assertEqual(measures["green_scholarship_recipients"], 128)
        self.assertEqual(measures["universities_represented"], 8)
        self.assertTrue(
            any(
                "not independently measured changes" in item
                for item in component["limitations"]
            )
        )

    def test_project_reach_targets_keep_distinct_indicator_definitions(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "beneficiary_reach_targets"
        )
        measures = {item["name"]: item for item in component["measures"]}
        self.assertEqual(component["status"], "cross_source_target_definitions_not_comparable")
        self.assertEqual(measures["undp_direct_benefit_aim"]["value"], 1700000)
        self.assertEqual(
            measures["gcf_anticipated_people_with_increased_resilience"]["value"],
            3700000,
        )
        self.assertEqual(measures["undp_direct_benefit_aim"]["unit"], "people")
        self.assertEqual(
            measures["gcf_anticipated_people_with_increased_resilience"]["unit"],
            "people",
        )
        self.assertTrue(any("do not add, subtract, divide" in item for item in component["limitations"]))
        self.assertIn("undp_fp068_project_page", component["source_refs"])
        self.assertIn("gcf_fp068_project_page", component["source_refs"])
        self.assertNotIn("target_ratio", self.data)

    def test_undated_project_page_does_not_create_a_false_status_timestamp(self):
        source = next(
            item for item in self.data["sources"]
            if item["source_id"] == "undp_fp068_project_page"
        )
        self.assertIsNone(source["publication_date"])
        self.assertEqual(source["accessed_at"], self.data["as_of"])
        self.assertTrue(
            any(
                "no visible publication or last-updated date" in item
                for component in self.data["components"]
                if component["component_id"] in {
                    "flood_protection_infrastructure",
                    "community_education_capacity",
                }
                for item in component["limitations"]
            )
        )


    def test_2025_apr_catalogue_metadata_is_not_treated_as_reviewed_evidence(self):
        source = next(
            item for item in self.data["sources"]
            if item["source_id"] == "gcf_fp068_2025_apr_metadata"
        )
        self.assertEqual(source["publication_date"], "2026-07-30")
        self.assertEqual(
            source["source_type"],
            "implementer_annual_performance_report_metadata",
        )
        self.assertIn("833 KB", source["note"])
        self.assertIn("undergoing GCF Secretariat review", source["note"])
        self.assertIn("not retrieved or inspected", source["note"])
        self.assertFalse(
            any(
                "gcf_fp068_2025_apr_metadata" in component["source_refs"]
                for component in self.data["components"]
            )
        )


    def test_fp068_timeline_difference_is_preserved_as_unresolved(self):
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "project_timeline_status"
        )
        measures = {item["name"]: item["value"] for item in component["measures"]}
        self.assertEqual(measures["gcf_project_status"], "under_implementation")
        self.assertEqual(measures["gcf_estimated_completion_date"], "2027-04-12")
        self.assertEqual(measures["undp_adaptation_project_dates"], "2018-2025")
        self.assertEqual(
            measures["cross_source_relation"], "unresolved_difference"
        )
        self.assertEqual(
            component["status"], "cross_source_timeline_mismatch_unresolved"
        )
        self.assertTrue(
            any("Do not infer" in item for item in component["limitations"])
        )


    def test_lorta_2025_synthesis_distinguishes_evaluation_phase_from_ie_milestone(self):
        source = next(
            item for item in self.data["sources"]
            if item["source_id"] == "gcf_ieu_lorta_synthesis_2025"
        )
        self.assertEqual(source["publication_date"], "2026-02")
        self.assertEqual(source["source_type"], "independent_evaluation_report")
        self.assertIn("Table 3", source["note"])
        self.assertIn("Annex I", source["note"])
        component = next(
            item for item in self.data["components"]
            if item["component_id"] == "lorta_impact_evaluation"
        )
        measures = {item["name"]: item["value"] for item in component["measures"]}
        self.assertEqual(measures["lorta_portfolio_phase_as_of_2025_11"], "baseline")
        self.assertEqual(measures["annex_i_ie_milestone"], "implementation")
        self.assertIn("gcf_ieu_lorta_synthesis_2025", component["source_refs"])
        self.assertTrue(
            any("not contradictory" in item for item in component["limitations"])
        )
