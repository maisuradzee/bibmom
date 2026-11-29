from __future__ import annotations
import copy, json, unittest
from pathlib import Path
from noema_core.glaas_readiness import validate_snapshot
ROOT=Path(__file__).resolve().parents[1]
SNAPSHOT_PATH=ROOT/"data/noema-009/glaas-2025-system-readiness.json"
SCHEMA_PATH=ROOT/"data/noema-009/glaas-2025-system-readiness.schema.json"
class Glaas2025SystemReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot=json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
        cls.schema=json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    def test_pinned_snapshot_is_valid(self):
        result=validate_snapshot(self.snapshot,self.schema)
        self.assertEqual(result["status"],"valid")
        self.assertEqual(result["study_id"],"NOEMA-2026-050")
        self.assertEqual(result["indicator_count"],18)
    def test_question_denominators_remain_distinct(self):
        self.assertGreater(validate_snapshot(self.snapshot,self.schema)["distinct_question_denominators"],1)
    def test_each_reported_percent_matches_its_own_denominator(self):
        for item in self.snapshot["indicators"]:
            with self.subTest(indicator=item["id"]):
                self.assertEqual(item["reported_percent"],int(100*item["numerator"]/item["denominator"]+0.5))
    def test_every_indicator_is_a_country_survey_share_not_population_coverage(self):
        self.assertTrue(all(x["not_population_coverage"] for x in self.snapshot["indicators"]))
        self.assertTrue(all(x["data_type"]=="country_survey_self_report" for x in self.snapshot["indicators"]))
    def test_georgia_participation_does_not_claim_response_values(self):
        c=self.snapshot["country_participation"]
        self.assertTrue(c["participated_in_cycle"])
        self.assertFalse(c["country_response_values_extracted"])
        self.assertFalse(c["country_specific_inference_permitted"])
    def test_report_snapshot_and_dynamic_portal_are_separate_sources(self):
        s={x["id"]:x for x in self.snapshot["sources"]}
        self.assertEqual(s["WHO-GLAAS-2025-REPORT"]["type"],"official_primary_report")
        self.assertEqual(s["WHO-GLAAS-2025-PORTAL"]["type"],"official_dynamic_portal")
    def test_third_party_package_is_metadata_only(self):
        p=self.snapshot["data_access"]["third_party_package_metadata"]
        self.assertEqual(p["commit_sha"],"02c53691894382141f4abeee2d45de0fbf0d5317")
        self.assertFalse(p["raw_data_copied"])
        self.assertFalse(p["underlying_who_data_reuse_terms_independently_confirmed"])
    def test_no_composite_score_or_cross_indicator_arithmetic(self):
        g=self.snapshot["comparability_rules"]
        self.assertFalse(g["cross_indicator_aggregation_permitted"])
        self.assertFalse(g["composite_score_permitted"])
        self.assertFalse(g["country_ranking_permitted"])
        self.assertFalse(g["causal_inference_permitted"])
    def test_rejects_mismatched_percentage(self):
        changed=copy.deepcopy(self.snapshot); changed["indicators"][0]["reported_percent"]-=1
        with self.assertRaisesRegex(ValueError,"reported percentage mismatch"): validate_snapshot(changed,self.schema)
    def test_rejects_missing_denominator(self):
        changed=copy.deepcopy(self.snapshot); changed["indicators"][0]["denominator"]=0
        with self.assertRaisesRegex(ValueError,"schema validation failed"): validate_snapshot(changed,self.schema)
    def test_rejects_boolean_numerator(self):
        changed=copy.deepcopy(self.snapshot); changed["indicators"][0]["numerator"]=True
        with self.assertRaisesRegex(ValueError,"schema validation failed"): validate_snapshot(changed,self.schema)
    def test_rejects_unknown_source_reference(self):
        changed=copy.deepcopy(self.snapshot); changed["indicators"][0]["source_id"]="MISSING-SOURCE"
        with self.assertRaisesRegex(ValueError,"schema validation failed"): validate_snapshot(changed,self.schema)
    def test_rejects_attempt_to_enable_aggregation(self):
        changed=copy.deepcopy(self.snapshot); changed["comparability_rules"]["cross_indicator_aggregation_permitted"]=True
        with self.assertRaisesRegex(ValueError,"schema validation failed"): validate_snapshot(changed,self.schema)
    def test_rejects_raw_data_copy_claim(self):
        changed=copy.deepcopy(self.snapshot); changed["data_access"]["raw_dataset_copied_to_public_repository"]=True
        with self.assertRaisesRegex(ValueError,"schema validation failed"): validate_snapshot(changed,self.schema)
    def test_rejects_personal_data(self):
        changed=copy.deepcopy(self.snapshot); changed["privacy"]["personal_data_included"]=True
        with self.assertRaisesRegex(ValueError,"schema validation failed"): validate_snapshot(changed,self.schema)
if __name__=="__main__": unittest.main()
