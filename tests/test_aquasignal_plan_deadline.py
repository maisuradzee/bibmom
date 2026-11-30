from __future__ import annotations
import json, unittest
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from scripts.reproduce_aquasignal_plan_deadline import DATA, SCHEMA, deadline_state, reproduce

class AquaSignalPlanDeadlineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record=json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema=json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_frozen_decree_snapshot_matches_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema,format_checker=FormatChecker()).validate(self.record)

    def test_2027_submission_deadline_is_tomorrow_not_overdue(self):
        self.assertEqual(self.record["annual_plan"]["submission_deadline"],"2026-12-01")
        self.assertEqual(self.record["snapshot_date"],"2026-11-30")
        self.assertEqual(deadline_state("2026-11-30","2026-12-01","not_verified"),"not_yet_due")

    def test_deadline_state_never_infers_non_submission_from_missing_receipt(self):
        self.assertEqual(deadline_state("2026-12-02","2026-12-01","not_verified"),"deadline_passed_submission_unverified")
        self.assertEqual(deadline_state("2026-12-02","2026-12-01","verified"),"submission_verified")

    def test_submission_approval_publication_and_implementation_are_separate(self):
        plan=self.record["annual_plan"]
        self.assertEqual(plan["submission_status"],"not_verified")
        self.assertEqual(plan["ministerial_approval_status"],"not_verified")
        self.assertEqual(plan["publication_status"],"not_verified")
        self.assertEqual(plan["implementation_status"],"not_verified")
        self.assertIn("not, by itself, an approval",plan["important_distinction"])

    def test_six_legal_requirements_cover_monitoring_scope(self):
        self.assertEqual([x["id"] for x in self.record["requirements"]],["R01","R02","R03","R04","R05","R06"])
        self.assertEqual(set(self.record["monitoring_programmes"]),{"hydrological","hydrochemical","hydrobiological","hydromorphological","hydrogeological"})

    def test_frozen_reproduction(self):
        result=reproduce()
        self.assertEqual(result["deadline_state"],"not_yet_due")
        self.assertEqual(result["requirements"],6)
        self.assertFalse(result["submission_status"]=="verified")

    def test_schema_rejects_claim_of_verified_submission_without_evidence(self):
        changed=json.loads(json.dumps(self.record))
        changed["annual_plan"]["submission_status"]="verified"
        with self.assertRaises(ValidationError):
            Draft202012Validator(self.schema,format_checker=FormatChecker()).validate(changed)

if __name__=="__main__":
    unittest.main()
