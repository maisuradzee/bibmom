from __future__ import annotations

import copy
import json
import unittest

from scripts.reproduce_infra001_run122_pr429_readback import DATA, SCHEMA, reproduce, validate_record


class Infra001Run122PostMergeReadbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_frozen_comparisons_match_exact_post_merge_main(self):
        result = reproduce()
        self.assertEqual(result["main_sha"], "428284e2eaa08ce5c0a07e236822927d7876eb2a")
        self.assertEqual(result["pr429"]["behind"], 1258)
        self.assertEqual(result["pr358"]["behind"], 1479)
        self.assertEqual(result["decision"], "keep_both_restore_prs_open_unmerged")

    def test_unavailable_protection_is_unknown_not_disabled(self):
        mutated = copy.deepcopy(self.record)
        mutated["protection_readback"]["state"] = "disabled"
        with self.assertRaises(Exception):
            validate_record(mutated, self.schema)

    def test_mergeable_true_does_not_authorize_stale_draft(self):
        mutated = copy.deepcopy(self.record)
        pr358 = next(item for item in mutated["pull_requests"] if item["number"] == 358)
        pr358["merge_decision"] = "keep_open_unmerged_do_not_auto_rebase"
        with self.assertRaisesRegex(ValueError, "must not authorize"):
            validate_record(mutated, self.schema)

    def test_no_private_backup_or_key_material_is_present(self):
        serialized = json.dumps(self.record, ensure_ascii=False).lower()
        for forbidden in ("private_key", "backup_payload", "secret_access_key", "password", "database_url"):
            self.assertNotIn(forbidden, serialized)


if __name__ == "__main__":
    unittest.main()
