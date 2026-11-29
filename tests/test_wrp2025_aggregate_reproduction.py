import importlib.util, json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("wrp_aggregate",ROOT/"scripts/research/reproduce_wrp2025_aggregates.py")
WRP=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(WRP)
def row(iso,weight,income,impact,channels,action,water):
    d={"COUNTRY_ISO3":iso,"PROJWT":str(weight),"CountryIncomeLevel":str(income),"WP24213":str(impact),"WP24215":"" if action is None else str(action),"WP22443":"" if water is None else str(water)}
    for key,value in zip(WRP.CHANNELS,channels): d[key]="" if value is None else str(value)
    return d
class WRP2025AggregateTests(unittest.TestCase):
    def test_synthetic_denominators_and_codes(self):
        rows=[row("GEO",10,1,1,[1,2,None,None,None,None,None,None],1,1),row("GEO",20,1,1,[2,2,None,None,None,None,None,None],None,3),row("ARM",30,4,2,[None]*8,None,4),row("ARM",40,4,2,[2,98,99,97,2,2,2,2],None,98),row("ARM",50,4,1,[2,2,1,2,2,2,2,2],2,2)]
        warning,water=WRP.aggregate_rows(rows)
        self.assertEqual(warning["global"]["warning_base_n"],4); self.assertEqual(warning["global"]["warned_n"],2); self.assertEqual(warning["global"]["action_base_n"],2)
        self.assertAlmostEqual(warning["global"]["warning_coverage_pct"],50.0); self.assertAlmostEqual(warning["global"]["able_pct"],16.666667,places=5); self.assertAlmostEqual(warning["global"]["not_able_pct"],83.333333,places=5)
        self.assertEqual(water["global"]["water_question_base_n"],5); self.assertAlmostEqual(water["global"]["personally_harmed_pct_exact"],20.0); self.assertEqual(water["global"]["personally_harmed_pct_lrf_rounded_sum"],20)
    def test_blank_channel_is_not_in_warning_denominator(self):
        warning,_=WRP.aggregate_rows([row("GEO",1,1,1,[None]*8,None,4),row("GEO",1,1,1,[98,99,97,2,2,2,2,2],None,4)])
        self.assertEqual(warning["global"]["warning_base_n"],1); self.assertEqual(warning["global"]["warned_n"],0)
    def test_frozen_warning_snapshot(self):
        data=json.loads((ROOT/"data/noema-007/wrp2025-warning-action-aggregates.json").read_text(encoding="utf-8"))
        self.assertEqual(data["source"]["git_blob_sha1"],WRP.SOURCE["git_blob_sha1"]); self.assertEqual(data["global"]["respondents_n"],143459)
        self.assertEqual(data["global"]["warning_base_n"],24249); self.assertAlmostEqual(data["global"]["warning_coverage_pct"],80.011542)
        self.assertAlmostEqual(data["global"]["able_pct"],63.779158); self.assertEqual(data["thresholds"]["countries_with_warning_estimates"],93)
        self.assertEqual(data["thresholds"]["countries_with_action_estimates"],55); self.assertNotIn("GEO",{r["iso3"] for r in data["country_rows"]})
    def test_output_study_ids_match_existing_catalogue_records(self):
        warning, water = WRP.aggregate_rows([
            row("GEO", 1, 1, 1, [1, 2, 2, 2, 2, 2, 2, 2], 1, 1)
        ])
        self.assertEqual(warning["study_id"], "NOEMA-2026-045")
        self.assertEqual(water["study_id"], "NOEMA-2026-006")

    def test_cross_format_metadata_is_explicit_and_aggregate_only(self):
        water = {"global": {
            "personally_harmed_pct_exact": 12.957198,
            "personally_harmed_pct_lrf_rounded_sum": 13,
        }}
        result = WRP.attach_cross_format_validation(water)
        self.assertTrue(result["cross_format_validation"]["matches_at_6dp"])
        self.assertEqual(result["cross_format_validation"]["publisher_rounded_sum_pct"], 13)
        self.assertFalse(result["privacy"]["raw_microdata_committed"])
        self.assertFalse(result["privacy"]["respondent_ids_committed"])

    def test_action_dont_know_and_refused_remain_in_action_denominator(self):
        rows = [
            row("GEO", 1, 1, 1, [1, 2, 2, 2, 2, 2, 2, 2], 1, 4),
            row("GEO", 1, 1, 1, [2, 1, 2, 2, 2, 2, 2, 2], 2, 4),
            row("GEO", 1, 1, 1, [2, 2, 1, 2, 2, 2, 2, 2], 98, 4),
            row("GEO", 1, 1, 1, [2, 2, 2, 1, 2, 2, 2, 2], 99, 4),
        ]
        warning, _ = WRP.aggregate_rows(rows)
        self.assertEqual(warning["global"]["action_base_n"], 4)
        self.assertEqual(warning["global"]["able_n"], 1)
        self.assertEqual(warning["global"]["not_able_pct"], 25.0)
        self.assertAlmostEqual(warning["global"]["action_unknown_pct"], 50.0)

    def test_invalid_source_codes_fail_closed(self):
        cases = [
            ("WP24213", "3", "unsupported WP24213 code"),
            ("WP24182", "3", "unsupported WP24182 code"),
            ("WP24215", "97", "unsupported WP24215 code"),
            ("WP22443", "5", "unexpected WP22443 code"),
        ]
        for field, value, message in cases:
            bad = row("GEO", 1, 1, 1, [1, 2, 2, 2, 2, 2, 2, 2], 1, 4)
            bad[field] = value
            with self.subTest(field=field, value=value):
                with self.assertRaisesRegex(ValueError, message):
                    WRP.aggregate_rows([bad])

if __name__=="__main__": unittest.main()