from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Infra001Run113ReadbackTests(unittest.TestCase):
    def test_exact_pr429_compare_snapshot_matches_schema(self):
        data = json.loads((ROOT / "data/infra001/pr429-readback-run113-2026-11-30.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/infra001/pr429-readback-run113-2026-11-30.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
        self.assertEqual(data["main_sha"], "5680a3c597352cffe772f45378bdbe39c5853f2e")
        self.assertEqual(data["pull_request"]["ahead_by"], 14)
        self.assertEqual(data["pull_request"]["behind_by"], 813)
        self.assertEqual(data["pull_request"]["mergeable"], False)
        self.assertEqual(data["decision"], "do_not_merge_or_rebase")

    def test_private_restore_assets_are_not_present(self):
        data = json.loads((ROOT / "data/infra001/pr429-readback-run113-2026-11-30.json").read_text(encoding="utf-8"))
        self.assertNotIn("signing_key", json.dumps(data).lower())
        self.assertNotIn("private_key", json.dumps(data).lower())
        self.assertNotIn("backup_payload", data)


if __name__ == "__main__":
    unittest.main()
