from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import jsonschema

from scripts.build_site import build_site

ROOT = Path(__file__).resolve().parents[1]
GROUPS_PATH = ROOT / "data" / "research-groups.json"
SCHEMA_PATH = ROOT / "data" / "research-groups.schema.json"
CATALOGUE_PATH = ROOT / "data" / "research.json"
PORTFOLIO_PATH = ROOT / "data" / "research-portfolio.json"


class ResearchGroupsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.groups_data = json.loads(GROUPS_PATH.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.catalogue = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
        cls.portfolio = json.loads(PORTFOLIO_PATH.read_text(encoding="utf-8"))

    def test_group_manifest_matches_schema(self) -> None:
        jsonschema.validate(self.groups_data, self.schema)

    def test_five_groups_map_one_to_one_to_portfolio_streams(self) -> None:
        groups = self.groups_data["groups"]
        self.assertEqual(len(groups), 5)
        self.assertEqual([group["order"] for group in groups], [1, 2, 3, 4, 5])
        portfolio_ids = {stream["id"] for stream in self.portfolio["streams"]}
        group_stream_ids = [group["stream_id"] for group in groups]
        self.assertEqual(len(group_stream_ids), len(set(group_stream_ids)))
        self.assertEqual(set(group_stream_ids), portfolio_ids)

    def test_every_catalogue_record_is_in_exactly_one_group(self) -> None:
        catalogue_ids = [item["id"] for item in self.catalogue["research"]]
        grouped_ids = [
            research_id
            for group in self.groups_data["groups"]
            for research_id in group["research_ids"]
        ]
        self.assertEqual(len(catalogue_ids), len(set(catalogue_ids)))
        self.assertEqual(len(grouped_ids), len(set(grouped_ids)))
        self.assertEqual(set(grouped_ids), set(catalogue_ids))

    def test_taxonomy_is_rendered_and_public_build_includes_its_manifest(self) -> None:
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("./data/research-groups.json", index)
        self.assertIn("research-group-index", index)
        self.assertIn("research-group-cards", index)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            result = build_site(ROOT, output)
            self.assertEqual(
                result["generated_html_pages"],
                len(self.catalogue["research"]),
            )
            self.assertTrue((output / "data" / "research-groups.json").is_file())
            self.assertTrue((output / "data" / "research-groups.schema.json").is_file())
            published_groups = json.loads(
                (output / "data" / "research-groups.json").read_text(encoding="utf-8")
            )
            self.assertEqual(published_groups, self.groups_data)


if __name__ == "__main__":
    unittest.main()
