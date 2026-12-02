from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/georgia-healthcare-wash-2025-2026-12-02.json"
SCHEMA = ROOT / "data/noema-009/georgia-healthcare-wash-2025-2026-12-02.schema.json"


class NOEMA009GeorgiaHCFDistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_full_distribution_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(
            self.schema, format_checker=FormatChecker()
        ).validate(self.record)

    def test_basic_ladder_values_match_existing_country_estimates(self):
        for service, ladder in self.record["service_ladder_distribution_pct"].items():
            estimates = self.record["service_estimates"][service]["basic_service_pct"]
            for geography in ("total", "urban", "rural"):
                self.assertEqual(
                    ladder[geography]["basic"],
                    estimates[geography],
                    (service, geography),
                )

    def test_all_transcribed_values_match_the_frozen_source_table(self):
        expected_ladders = {
            "water": {
                "total": {"basic": 85, "limited": 8, "no_service": 7},
                "urban": {"basic": 96, "limited": 3, "no_service": "<1"},
                "rural": {"basic": 59, "limited": 20, "no_service": 20},
            },
            "sanitation": {
                "total": {"basic": 23, "limited": 72, "no_service": 5},
                "urban": {"basic": 18, "limited": 80, "no_service": 2},
                "rural": {"basic": 3, "limited": 64, "no_service": 33},
            },
            "hygiene": {
                "total": {"basic": 80, "limited": 12, "no_service": 8},
                "urban": {"basic": 91, "limited": 7, "no_service": 2},
                "rural": {"basic": 50, "limited": 25, "no_service": 25},
            },
            "environmental_cleaning": {
                "total": {"basic": 42, "limited": 30, "no_service": 29},
                "urban": {"basic": 51, "limited": 34, "no_service": 15},
                "rural": {"basic": 6, "limited": 28, "no_service": 66},
            },
            "waste_management": {
                "total": {"basic": 44, "limited": 53, "no_service": 3},
                "urban": {"basic": 57, "limited": 40, "no_service": 2},
                "rural": {"basic": 6, "limited": 88, "no_service": 6},
            },
        }
        expected_components = {
            "water": {
                "total": {"improved_water_source": 93, "improved_water_on_premises": 85},
                "urban": {"improved_water_source": ">99", "improved_water_on_premises": 99},
                "rural": {"improved_water_source": 80, "improved_water_on_premises": 73},
            },
            "sanitation": {
                "total": {"improved_sanitation": 95, "improved_and_usable": 90},
                "urban": {"improved_sanitation": 98, "improved_and_usable": 97},
                "rural": {"improved_sanitation": 67, "improved_and_usable": 59},
            },
            "hygiene": {
                "total": {"hand_hygiene_at_points_of_care": 90, "handwashing_facility_near_toilets": 82},
                "urban": {"hand_hygiene_at_points_of_care": 97, "handwashing_facility_near_toilets": 92},
                "rural": {"hand_hygiene_at_points_of_care": 72, "handwashing_facility_near_toilets": 53},
            },
            "environmental_cleaning": {
                "total": {"protocols_for_cleaning": 55, "staff_training_on_cleaning": 42},
                "urban": {"protocols_for_cleaning": 70, "staff_training_on_cleaning": 54},
                "rural": {"protocols_for_cleaning": 13, "staff_training_on_cleaning": 8},
            },
            "waste_management": {
                "total": {"waste_segregated": 78, "waste_treated": 84},
                "urban": {"waste_segregated": 70, "waste_treated": 91},
                "rural": {"waste_segregated": 19, "waste_treated": 63},
            },
        }
        self.assertEqual(self.record["service_ladder_distribution_pct"], expected_ladders)
        self.assertEqual(self.record["supporting_indicators_pct"], expected_components)

    def test_rural_urban_basic_gaps_reproduce(self):
        for service, ladder in self.record["service_ladder_distribution_pct"].items():
            self.assertEqual(
                ladder["urban"]["basic"] - ladder["rural"]["basic"],
                self.record["rural_urban_basic_gap_pp"][service],
            )

    def test_rounding_is_preserved_not_normalized(self):
        cleaning_total = self.record["service_ladder_distribution_pct"][
            "environmental_cleaning"
        ]["total"]
        self.assertEqual(
            cleaning_total["basic"] + cleaning_total["limited"] + cleaning_total["no_service"],
            101,
        )
        water_urban = self.record["service_ladder_distribution_pct"]["water"]["urban"]
        self.assertEqual(water_urban["no_service"], "<1")

    def test_component_indicators_are_typed_and_present(self):
        components = self.record["supporting_indicators_pct"]
        self.assertEqual(
            components["water"]["rural"]["improved_water_on_premises"], 73
        )
        self.assertEqual(
            components["sanitation"]["rural"]["improved_and_usable"], 59
        )
        self.assertEqual(
            components["hygiene"]["rural"]["handwashing_facility_near_toilets"], 53
        )
        self.assertEqual(
            components["environmental_cleaning"]["rural"]["staff_training_on_cleaning"], 8
        )
        self.assertEqual(
            components["waste_management"]["rural"]["waste_treated"], 63
        )

    def test_annex_page_map_is_explicit(self):
        expected = {
            "water": (58, 65),
            "sanitation": (68, 75),
            "hygiene": (76, 83),
            "environmental_cleaning": (82, 89),
            "waste_management": (90, 97),
        }
        for service, pages in expected.items():
            mapping = self.record["annex_table_map"][service]
            self.assertEqual(
                (mapping["printed_page"], mapping["pdf_page_index_zero_based"]),
                pages,
            )

    def test_country_workbook_remains_unverified(self):
        access = self.record["data_access"]
        self.assertEqual(access["retrieval_status"], "not_retrieved")
        self.assertFalse(access["raw_bytes_retrieved"])
        self.assertIsNone(access["sha256"])
        self.assertFalse(access["source_inventory_verified"])
        self.assertIsNone(self.record["country_context"]["facility_count_denominator"])


if __name__ == "__main__":
    unittest.main()
