from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.water_evidence import validate_water_evidence_claim

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/global-wash-evidence.json"
SCHEMA = ROOT / "data/noema-009/global-wash-evidence.schema.json"


class GlobalWashEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_record_matches_closed_schema_and_all_sources_are_referenced(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])
        source_ids = {source["id"] for source in self.record["sources"]}
        self.assertTrue(all(item["source_id"] in source_ids for item in self.record["indicators"]))
        self.assertEqual(len(source_ids), len(self.record["sources"]))
        self.assertGreaterEqual(sum(source["source_type"] == "peer_reviewed_article" for source in self.record["sources"]), 2)

    def test_who_access_contamination_and_death_indicators_keep_distinct_periods(self):
        metrics = {item["id"]: item for item in self.record["indicators"]}
        self.assertEqual(metrics["WHO-SMDWS-COVERAGE-2024"]["reference_period"], "2024")
        self.assertEqual(metrics["WHO-SMDWS-COVERAGE-2024"]["value"], 74)
        self.assertEqual(metrics["WHO-WITHOUT-SMDWS-2024"]["value"], 2.1)
        self.assertEqual(metrics["WHO-UNTREATED-SURFACE-2024"]["value"], 106)
        self.assertEqual(metrics["WHO-FECAL-SOURCE-2022"]["reference_period"], "2022")
        self.assertEqual(metrics["WHO-FECAL-SOURCE-2022"]["value"], 1.7)
        self.assertEqual(metrics["WHO-WATER-DIARRHOEAL-DEATHS-ANNUAL"]["reference_period"], "annual_estimate")
        self.assertEqual(metrics["WHO-WATER-DIARRHOEAL-DEATHS-ANNUAL"]["value"], 505000)
        gain = metrics["JMP-SMDWS-GAIN-2000-2024"]
        self.assertEqual((gain["reference_period"], gain["value"], gain["unit"]), ("2000-2024", 2.2, "billion_people"))
        self.assertEqual(gain["source_id"], "WHO-UNICEF-JMP-2025")
        rural = metrics["UNSD-RURAL-COVERAGE-2015-2024"]
        urban = metrics["UNSD-URBAN-COVERAGE-2015-2024"]
        self.assertEqual((rural["source_id"], rural["value"], rural["value_end"]), ("UNSD-SDG6-GOAL06-2026", 50, 60))
        self.assertEqual((urban["source_id"], urban["value"], urban["value_end"]), ("UNSD-SDG6-GOAL06-2026", 83, 83))

    def test_untreated_surface_water_is_a_subset_and_wash_mortality_is_not_additive(self):
        decisions = {
            (item["left_indicator_id"], item["right_indicator_id"]): item
            for item in self.record["comparability_decisions"]
        }
        subset = decisions[("WHO-WITHOUT-SMDWS-2024", "WHO-FECAL-SOURCE-2022")]
        self.assertEqual(subset["status"], "NOT_ADDITIVE")
        self.assertTrue(any("subset" in reason for reason in subset["reasons"]))
        mortality = decisions[("WHO-WATER-DIARRHOEAL-DEATHS-ANNUAL", "WHO-WASH-DEATHS-ANNUAL")]
        self.assertEqual(mortality["status"], "NOT_ADDITIVE")
        self.assertTrue(any("combined" in reason for reason in mortality["reasons"]))

    def test_country_reporting_count_is_not_population_coverage_or_action(self):
        metric = next(item for item in self.record["indicators"] if item["id"] == "UNSD-WATER-QUALITY-REPORTING-2017-2023")
        self.assertEqual((metric["value"], metric["value_end"]), (72, 124))
        self.assertEqual(metric["unit"], "countries")
        self.assertIn("not proof", metric["note"])

    def test_peer_reviewed_association_and_geospatial_model_keep_their_scopes(self):
        metrics = {item["id"]: item for item in self.record["indicators"]}
        nature = metrics["NATURE-WATER-SMDWS-CHILD-DIARRHOEA-2026"]
        self.assertEqual(nature["estimate_type"], "peer_reviewed_association")
        self.assertEqual(nature["reference_period"], "2016-2020_surveys")
        self.assertEqual(nature["uncertainty"], {"lower": 0.83, "upper": 0.98})
        science = metrics["SCIENCE-LMIC-SMDWS-2020"]
        self.assertEqual(science["estimate_type"], "geospatial_model")
        self.assertEqual(science["reference_period"], "2020")
        decision = next(item for item in self.record["comparability_decisions"] if item["left_indicator_id"] == "WHO-SMDWS-COVERAGE-2024")
        self.assertEqual(decision["status"], "NOT_COMPARABLE")


    def test_unsd_2015_2024_progress_is_separate_from_jmp_2000_2024(self):
        metrics = {item["id"]: item for item in self.record["indicators"]}
        unsd = metrics["UNSD-SMDWS-GAIN-2015-2024"]
        jmp = metrics["JMP-SMDWS-GAIN-2000-2024"]
        self.assertEqual((unsd["reference_period"], unsd["value"], unsd["unit"]), ("2015-2024", 961, "million_people"))
        self.assertEqual((jmp["reference_period"], jmp["value"], jmp["unit"]), ("2000-2024", 2.2, "billion_people"))
        decision = next(item for item in self.record["comparability_decisions"] if item["left_indicator_id"] == jmp["id"])
        self.assertEqual(decision["status"], "NOT_ADDITIVE")

    def test_sdg6_monitoring_and_funding_metrics_are_not_population_coverage(self):
        metrics = {item["id"]: item for item in self.record["indicators"]}
        self.assertEqual(metrics["UNSD-MONITORED-WATERBODIES-GOOD-QUALITY-2023"]["value"], 50)
        self.assertEqual(metrics["UNSD-COUNTRIES-INSUFFICIENT-WATER-PLAN-REVENUE-2023"]["value"], 85)
        self.assertEqual(metrics["UNSD-COUNTRIES-LOCAL-BASIN-FUNDING-GAP-2023"]["value"], 70)
        engagement = metrics["UNSD-COUNTRIES-HIGH-COMMUNITY-ENGAGEMENT-2023"]
        self.assertEqual((engagement["value"], engagement["value_end"]), (20, 30))
        self.assertIn("not proof", metrics["UNSD-WATER-QUALITY-REPORTING-2017-2023"]["note"])

    def test_global_metrics_do_not_create_derived_georgia_or_causal_claims(self):
        self.assertTrue(self.record["no_georgia_specific_inference"])
        self.assertFalse(self.record["causal_inference_permitted"])
        self.assertFalse(self.record["cross_indicator_aggregation_permitted"])
        georgia_rows = [item for item in self.record["indicators"] if "Georgia" in item["population_scope"]]
        self.assertEqual(len(georgia_rows), 1)
        self.assertEqual(georgia_rows[0]["id"], "UNWATER-GEO-632-OVERALL-2023")
        self.assertEqual(georgia_rows[0]["estimate_type"], "official_country_reported_indicator")
        self.assertIn("not drinking-water potability", georgia_rows[0]["note"])

    def test_no_raw_or_private_data_is_present(self):
        self.assertEqual(self.record["privacy"], {
            "raw_microdata_included": False,
            "personal_data_included": False,
            "household_identifiers_included": False,
            "exact_site_coordinates_included": False,
            "private_operational_data_included": False,
        })

    def test_water_evidence_gate_rejects_service_access_without_numeric_denominator(self):
        incomplete = {
            "source_id": "WHO-DRINKING-WATER-2026",
            "supply_type_scope": "all_drinking_water_services",
            "geography_level": "global",
            "period_start": "2024-01-01",
            "period_end": "2024-12-31",
            "denominator": None,
        }
        with self.assertRaisesRegex(ValueError, "missing required context"):
            validate_water_evidence_claim("service_access", "service_access_reliability", incomplete)
        with self.assertRaisesRegex(ValueError, "cannot support claim"):
            validate_water_evidence_claim("service_access", "measured_analyte_concentration", {
                **incomplete, "denominator": 1
            })


if __name__ == "__main__":
    unittest.main()

    def test_sdg632_portal_global_snapshots_and_country_row_are_not_conflated(self):
        metrics = {item["id"]: item for item in self.record["indicators"]}
        self.assertEqual(metrics["UNWATER-PORTAL-GOOD-AMBIENT-2023"]["value"], 56)
        self.assertEqual(metrics["UNWATER-PORTAL-REPORTING-COUNTRIES-ROLLING-5Y"]["value"], 123)
        self.assertEqual(metrics["UNWATER-WORLD-632-RIVERS-2023"]["value"], 49.7)
        self.assertEqual(metrics["UNWATER-WORLD-632-OPEN-WATER-2023"]["value"], 52.2)
        self.assertEqual(metrics["UNWATER-WORLD-632-GROUNDWATER-2023"]["value"], 79.9)
        self.assertEqual(metrics["UNWATER-PORTAL-POPULATION-COVERAGE-ROLLING-5Y"]["value"], 80)
        self.assertEqual(metrics["UNWATER-PORTAL-ECONOMY-COVERAGE-ROLLING-5Y"]["value"], 88)
        self.assertEqual(metrics["UNWATER-PORTAL-LAND-COVERAGE-ROLLING-5Y"]["value"], 81)
        georgia = metrics["UNWATER-GEO-632-OVERALL-2023"]
        self.assertEqual((georgia["reference_period"], georgia["value"]), ("2023", 92))
        self.assertIn("groundwater=92", georgia["note"])
        self.assertIn("river and open-water-body cells are blank", georgia["note"])
        self.assertIn("denominator", georgia["denominator_definition"].lower())
        self.assertIn("at least 80%", georgia["note"])
        self.assertIn("not a 92% sample pass rate", georgia["note"])
        decisions = {
            (item["left_indicator_id"], item["right_indicator_id"]): item
            for item in self.record["comparability_decisions"]
        }
        self.assertEqual(
            decisions[("UNSD-MONITORED-WATERBODIES-GOOD-QUALITY-2023", "UNWATER-PORTAL-GOOD-AMBIENT-2023")]["status"],
            "DESCRIPTIVE_ONLY",
        )
        self.assertEqual(
            decisions[("UNWATER-GEO-632-OVERALL-2023", "WHO-SMDWS-COVERAGE-2024")]["status"],
            "NOT_COMPARABLE",
        )
        self.assertEqual(
            decisions[("UNWATER-GEO-632-OVERALL-2023", "UNWATER-WORLD-632-GROUNDWATER-2023")]["status"],
            "DESCRIPTIVE_ONLY",
        )
