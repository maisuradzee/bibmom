from __future__ import annotations

import copy
import json
import unittest

from scripts.reproduce_infra001_run118_governance_readback import DATA, SCHEMA, reproduce, validate_record


class Infra001Run118GovernanceReadbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_frozen_readback_reproduces_both_diverged_restore_prs(self):
        result = reproduce()
        self.assertEqual(result["main_sha"], "598d460ef537cfa3d972a5151c7613874ecf6e53")
        self.assertEqual(result["pr429"]["behind"], 1091)
        self.assertEqual(result["pr358"]["behind"], 1312)
        self.assertEqual(result["decision"], "keep_both_restore_prs_unmerged")

    def test_http_403_is_not_misrepresented_as_hidden_configuration(self):
        mutated = copy.deepcopy(self.record)
        mutated["main"]["classic_branch_protection_endpoint"]["does_not_prove"] = "protection is disabled"
        with self.assertRaises(Exception):
            validate_record(mutated, self.schema)

    def test_mergeable_true_does_not_authorize_merging_stale_draft(self):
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
