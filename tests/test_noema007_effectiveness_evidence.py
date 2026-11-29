from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/noema-007/early-warning-effectiveness-evidence-2026-11-29.json"
SCHEMA = ROOT / "data/noema-007/early-warning-effectiveness-evidence.schema.json"
WRP = ROOT / "data/noema-007/wrp2026-action-enablers-result-2026-11-28.json"
MHEWS = ROOT / "data/noema-007/mhews-2026-source-snapshot.json"


class Noema007EffectivenessEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_snapshot_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.data))
        self.assertEqual(errors, [])

    def test_lrf_review_scope_and_hazard_boundaries_are_pinned(self):
        findings = {x["id"]: x for x in self.data["findings"]}
        scope = findings["LRF_REVIEW_SCOPE"]
        self.assertEqual(scope["denominator"], {"studies": 111, "countries": 54})
        self.assertIn("flood-warning", findings["LRF_FLOOD_PROPERTY"]["statement"])
        self.assertIn("mixed", findings["LRF_MIXED_OUTCOMES"]["statement"])
        self.assertFalse(findings["LRF_FLOOD_PROPERTY"]["causal_claim"])

    def test_warning_receipt_and_action_use_distinct_question_bases(self):
        wrp = json.loads(WRP.read_text(encoding="utf-8"))
        findings = {x["id"]: x for x in self.data["findings"]}
        receipt = findings["WRP_WARNING_RECEIPT"]["denominator"]
        action = findings["WRP_ABILITY_TO_ACT"]["denominator"]
        self.assertEqual(receipt["n"], wrp["sample"]["warning_question_base_n"])
        self.assertEqual(action["n"], wrp["sample"]["warned_action_base_n"])
        self.assertNotEqual(receipt["n"], action["n"])
        self.assertEqual(wrp["metrics"]["warning_receipt_pct_1dp"], 80)
        self.assertEqual(wrp["metrics"]["ability_to_act_pct_1dp"], 63.8)

    def test_mhews_counts_are_country_capability_not_population_coverage(self):
        mhews = json.loads(MHEWS.read_text(encoding="utf-8"))
        finding = next(x for x in self.data["findings"] if x["id"] == "MHEWS_COUNTRY_CAPABILITY")
        self.assertEqual(mhews["reporting_countries"], 136)
        self.assertEqual(mhews["all_four_pillars"], 64)
        self.assertEqual(finding["denominator"]["n"], 136)
        self.assertIn("not people reached", " ".join(finding["limitations"]).lower())

    def test_japan_false_alarm_finding_is_observational_not_causal(self):
        finding = next(x for x in self.data["findings"] if x["id"] == "KOTANI_FALSE_ALARM")
        self.assertEqual(finding["denominator"]["n"], 127)
        self.assertFalse(finding["causal_claim"])
        self.assertIn("Observational", " ".join(finding["limitations"]))

    def test_gsec_repository_lists_full_report_but_bytes_are_not_claimed_retrieved(self):
        source = next(x for x in self.data["sources"] if x["id"] == "LRF_EVIDENCE_REVIEW")
        self.assertIn("full technical report", source["role"])
        self.assertIn("not retrieved", source["role"])
        self.assertTrue(any(x["id"] == "LRF_BRIEFING" for x in self.data["sources"]))

    def test_kotani_prefecture_level_exposure_and_assumptions_are_explicit(self):
        finding = next(x for x in self.data["findings"] if x["id"] == "KOTANI_DATA_GRANULARITY")
        self.assertFalse(finding["causal_claim"])
        self.assertIn("prefecture-level", finding["statement"])
        far = next(x for x in self.data["findings"] if x["id"] == "KOTANI_FALSE_ALARM")
        self.assertTrue(any("prefecture-level" in limitation for limitation in far["limitations"]))
        self.assertTrue(any("omitted-variable bias" in limitation for limitation in far["limitations"]))
        self.assertIn("not independent municipality-level measurements", " ".join(finding["limitations"]))
        self.assertTrue(any(x["id"] == "KOTANI_DATASET" for x in self.data["sources"]))

    def test_no_finding_claims_a_causal_effect_or_exposes_personal_data(self):
        self.assertTrue(all(x["causal_claim"] is False for x in self.data["findings"]))
        self.assertFalse(self.data["privacy"]["raw_microdata_copied"])
        self.assertFalse(self.data["privacy"]["respondent_ids_committed"])
        self.assertFalse(self.data["privacy"]["exact_vulnerable_coordinates_committed"])
        self.assertFalse(self.data["privacy"]["georgian_operational_records_added"])


if __name__ == "__main__":
    unittest.main()
