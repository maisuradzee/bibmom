from __future__ import annotations

import json
import unittest
from decimal import Decimal
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.water_chemistry import (
    NitrateBasis,
    NitrateConcentration,
    NitrateConversionResult,
    WaterChemistryError,
    convert_nitrate_basis,
    convert_nitrate_basis_with_provenance,
)

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "data" / "noema-006" / "nitrate-unit-basis-crosswalk-2026-11-28.json"
SCHEMA = ROOT / "data" / "noema-006" / "nitrate-unit-basis-crosswalk-2026-11-28.schema.json"
CONFLICT_RECORD = ROOT / "data" / "noema-006" / "wisgeorgia-c11-nitrate-basis-conflict-2026-11-29.json"
CONFLICT_SCHEMA = ROOT / "data" / "noema-006" / "wisgeorgia-c11-nitrate-basis-conflict-2026-11-29.schema.json"


class NitrateBasisCrosswalkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.conflict_record = json.loads(CONFLICT_RECORD.read_text(encoding="utf-8"))
        cls.conflict_schema = json.loads(CONFLICT_SCHEMA.read_text(encoding="utf-8"))

    def test_record_matches_closed_schema(self) -> None:
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.record))
        self.assertEqual(errors, [])

    def test_eea_source_uses_different_nitrate_bases_for_surface_and_groundwater(self) -> None:
        units = self.record["unit_contract"]["source_units"]
        self.assertEqual(units["rivers_and_lakes"], "mg NO3-N/L")
        self.assertEqual(units["groundwater"], "mg NO3/L")

    def test_published_factor_matches_who_fact_sheet(self) -> None:
        self.assertEqual(self.record["unit_contract"]["conversion"]["factor"], "0.226")
        self.assertTrue(any("0.226" in item for source in self.record["sources"] for item in source["supports"]))

    def test_current_who_2026_edition_preserves_2016_assessment_date(self) -> None:
        sources = self.record["sources"]
        current = [
            source for source in sources
            if source["publisher"] == "World Health Organization"
            and source["publication_date"] == "2026-06-17"
        ]
        self.assertEqual(len(current), 1)
        self.assertEqual(current[0]["assessment_date"], "2016")
        self.assertIn("0.226", " ".join(current[0]["supports"]))
        self.assertIn("466–472", " ".join(current[0]["supports"]))
        self.assertIn("third-addenda_chemical-fact-sheets.pdf", current[0]["url"])

    def test_groundwater_denominator_and_period_remain_historical_aggregate(self) -> None:
        context = self.record["historical_context"]
        self.assertEqual(context["available_sites"], 34)
        self.assertEqual(context["listed_sites"], 45)
        self.assertEqual(context["groundwater_period"], "2016-2017")
        self.assertTrue(context["values_are_aggregated"])
        self.assertFalse(context["raw_site_values_included"])

    def test_legal_and_ecological_thresholds_are_not_pooled(self) -> None:
        guards = " ".join(self.record["comparability_guards"]).lower()
        self.assertIn("surface-water ecological thresholds", guards)
        self.assertIn("drinking-water health limits", guards)
        self.assertIn("legal pass/fail", guards)

    def test_no_raw_or_private_data_is_included(self) -> None:
        privacy = self.record["privacy"]
        self.assertFalse(privacy["raw_sample_records_included"])
        self.assertFalse(privacy["exact_site_coordinates_included"])
        self.assertFalse(privacy["personal_data_included"])

    def test_no3_to_no3_n_conversion(self) -> None:
        source = NitrateConcentration(Decimal("45"), NitrateBasis.NO3, "groundwater")
        result = convert_nitrate_basis(source, NitrateBasis.NO3_N)
        self.assertEqual(result.value, Decimal("10.170"))
        self.assertEqual(result.matrix, "groundwater")

    def test_no3_n_to_no3_conversion(self) -> None:
        source = NitrateConcentration(Decimal("10.2"), NitrateBasis.NO3_N, "surface_water")
        result = convert_nitrate_basis(source, NitrateBasis.NO3)
        self.assertEqual(result.value, Decimal("10.2") / Decimal("0.226"))
        self.assertEqual(result.matrix, "surface_water")

    def test_converted_value_never_changes_matrix(self) -> None:
        groundwater = NitrateConcentration(Decimal("2"), "NO3", "groundwater")
        converted = convert_nitrate_basis(groundwater, "NO3-N")
        self.assertEqual(converted.matrix, "groundwater")
        self.assertNotEqual(converted.matrix, "drinking_water")

    def test_invalid_basis_units_and_values_fail_closed(self) -> None:
        invalid_values = (True, -1, float("nan"), float("inf"), Decimal("NaN"), "1.0")
        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(WaterChemistryError):
                    NitrateConcentration(value, "NO3", "groundwater")
        with self.assertRaises(WaterChemistryError):
            NitrateConcentration(1, "NO2", "groundwater")
        with self.assertRaises(WaterChemistryError):
            NitrateConcentration(1, "NO3", "groundwater", "µg/L")



    def test_conversion_result_preserves_source_and_factor_provenance(self) -> None:
        source = NitrateConcentration(Decimal("45"), NitrateBasis.NO3, "groundwater")
        result = convert_nitrate_basis_with_provenance(source, NitrateBasis.NO3_N)
        self.assertIs(result.source, source)
        self.assertEqual(result.source.value, Decimal("45"))
        self.assertEqual(result.source.basis, NitrateBasis.NO3)
        self.assertEqual(result.converted.value, Decimal("10.170"))
        self.assertEqual(result.converted.basis, NitrateBasis.NO3_N)
        self.assertEqual(result.converted.matrix, "groundwater")
        self.assertEqual(result.factor, Decimal("0.226"))
        self.assertEqual(result.operation, "multiply")
        self.assertTrue(result.factor_is_rounded)
        self.assertEqual(result.factor_source_id, "WHO-GDWQ-2026-NITRATE-FACTOR-0.226")

    def test_reverse_conversion_retains_original_nitrogen_basis(self) -> None:
        source = NitrateConcentration(Decimal("10.2"), NitrateBasis.NO3_N, "surface_water")
        result = convert_nitrate_basis_with_provenance(source, NitrateBasis.NO3)
        self.assertIs(result.source, source)
        self.assertEqual(result.source.basis, NitrateBasis.NO3_N)
        self.assertEqual(result.converted.value, Decimal("10.2") / Decimal("0.226"))
        self.assertEqual(result.operation, "divide")
        self.assertEqual(result.factor, Decimal("0.226"))

    def test_same_basis_provenance_is_exact_identity(self) -> None:
        source = NitrateConcentration(Decimal("1.25"), NitrateBasis.NO3, "groundwater")
        result = convert_nitrate_basis_with_provenance(source, NitrateBasis.NO3)
        self.assertIs(result.source, source)
        self.assertIs(result.converted, source)
        self.assertEqual(result.factor, Decimal("1"))
        self.assertEqual(result.operation, "identity")
        self.assertFalse(result.factor_is_rounded)



    def test_c11_groundwater_basis_conflict_snapshot_matches_closed_schema(self) -> None:
        Draft202012Validator.check_schema(self.conflict_schema)
        errors = list(Draft202012Validator(self.conflict_schema, format_checker=FormatChecker()).iter_errors(self.conflict_record))
        self.assertEqual(errors, [])

    def test_c11_groundwater_basis_conflict_is_not_silently_resolved(self) -> None:
        claims = self.conflict_record["claims"]
        self.assertEqual({claim["basis"] for claim in claims}, {"NO3", "NO3-N"})
        self.assertEqual(self.conflict_record["resolution"]["status"], "unresolved_conflict")
        self.assertEqual(self.conflict_record["scope"]["groundwater_period"], "2016-2017")
        self.assertFalse(self.conflict_record["privacy"]["raw_sample_records_included"])

    def test_conversion_result_rejects_forged_value_or_factor_provenance(self) -> None:
        source = NitrateConcentration(Decimal("45"), NitrateBasis.NO3, "groundwater")
        converted = NitrateConcentration(Decimal("10"), NitrateBasis.NO3_N, "groundwater")
        with self.assertRaises(WaterChemistryError):
            NitrateConversionResult(
                source, converted, Decimal("0.226"), "multiply",
                "WHO-GDWQ-2026-NITRATE-FACTOR-0.226", True
            )


if __name__ == "__main__":
    unittest.main()


    def test_eea_c11_parallel_presentation_preserves_matrix_specific_units(self) -> None:
        cross = self.conflict_record["cross_source_check"]
        units = cross["unit_statement"]
        self.assertEqual(units["groundwater"], "mg NO3/L")
        self.assertEqual(units["rivers_and_lakes"], "mg NO3-N/L")
        self.assertEqual(cross["data_provider"], "National Environmental Agency of Georgia")
        self.assertEqual(cross["groundwater_scope"]["listed_monitoring_points"], 45)
        self.assertEqual(cross["groundwater_scope"]["points_with_data"], 34)
        self.assertEqual(cross["groundwater_scope"]["sampling_frequency_per_year"], 2)

    def test_parallel_eea_page_does_not_silently_resolve_wisegeorgia_conflict(self) -> None:
        self.assertEqual(self.conflict_record["resolution"]["status"], "unresolved_conflict")
        cross = self.conflict_record["cross_source_check"]
        self.assertEqual(cross["source_lineage_status"], "same_underlying_source_version_not_verified")
        self.assertIn("does not prove", cross["conclusion"].lower())

    def test_eea_groundwater_narrative_scope_is_not_overinterpreted(self) -> None:
        narrative = self.conflict_record["cross_source_check"]["narrative_scope"]
        self.assertFalse(narrative["regional_site_denominators_in_text"])
        self.assertEqual(narrative["status"], "ambiguous_without_regional_denominators")
        self.assertTrue(any("not a proven numerical contradiction" in item for item in self.conflict_record["limitations"]))

