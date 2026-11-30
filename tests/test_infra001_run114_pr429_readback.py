from __future__ import annotations

import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class Infra001Run114CurrentReadbackTests(unittest.TestCase):
    def test_current_main_pr429_snapshot_is_pinned_and_schema_valid(self):
        data = json.loads((ROOT / "data/infra001/pr429-readback-run114-2026-11-30.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "data/infra001/pr429-readback-run114-2026-11-30.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
        self.assertEqual(data["main_sha"], "49c2aeacd518e6bc1cfc632655bf07e9e7e5b6c1")
        self.assertEqual(data["pull_request"]["ahead_by"], 14)
        self.assertEqual(data["pull_request"]["behind_by"], 833)
        self.assertIsNone(data["pull_request"]["mergeable"])
        self.assertEqual(data["decision"], "do_not_merge_or_rebase")

    def test_no_private_restore_material_is_present(self):
        raw = (ROOT / "data/infra001/pr429-readback-run114-2026-11-30.json").read_text(encoding="utf-8").lower()
        self.assertNotIn("private_key", raw)
        self.assertNotIn("signing_key", raw)
        self.assertNotIn("backup_payload", raw)


if __name__ == "__main__":
    unittest.main()
