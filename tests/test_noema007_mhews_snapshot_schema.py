from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from scripts.reproduce_noema007_mhews_snapshot import DEFAULT_SCHEMA, validate_snapshot, reproduce

ROOT = Path(__file__).resolve().parents[1]


class Noema007MhewsSchemaTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads(
            (ROOT / "data/noema-007/mhews-2026-source-snapshot.json").read_text(encoding="utf-8")
        )

    def test_current_source_snapshot_passes_closed_schema(self):
        validate_snapshot(self.snapshot, DEFAULT_SCHEMA)
        self.assertEqual(reproduce(self.snapshot)["all_four_pillars"], {"count": 64, "percent": 47.0588})

    def test_boolean_is_not_accepted_as_country_count(self):
        invalid = copy.deepcopy(self.snapshot)
        invalid["pillar_counts"]["disaster_risk_knowledge"] = True
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            validate_snapshot(invalid, DEFAULT_SCHEMA)

    def test_unknown_source_field_is_rejected(self):
        invalid = copy.deepcopy(self.snapshot)
        invalid["source"]["unreviewed_claim"] = "not allowed"
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            validate_snapshot(invalid, DEFAULT_SCHEMA)

    def test_invalid_access_date_is_rejected(self):
        invalid = copy.deepcopy(self.snapshot)
        invalid["source"]["accessed_at"] = "yesterday"
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            validate_snapshot(invalid, DEFAULT_SCHEMA)

    def test_missing_interpretation_boundary_is_rejected(self):
        invalid = copy.deepcopy(self.snapshot)
        del invalid["interpretation_boundary"]
        with self.assertRaisesRegex(ValueError, "schema validation failed"):
            validate_snapshot(invalid, DEFAULT_SCHEMA)


if __name__ == "__main__":
    unittest.main()
