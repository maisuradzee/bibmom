from __future__ import annotations

import base64
import gzip
import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.validate_noema005_memory_working_set_sweep import read_sweep_report, sha256_bytes, validate_protocol, validate_sweep

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = ROOT / "data/noema-005/memory-working-set-sweep-protocol-2026-11-30.json"
PROTOCOL_SCHEMA_PATH = ROOT / "data/noema-005/memory-working-set-sweep-protocol-2026-11-30.schema.json"
RESULT_SCHEMA_PATH = ROOT / "data/noema-005/memory-working-set-sweep-result.schema.json"
FROZEN_PATH = ROOT / "data/noema-005/memory-working-set-sweep-run114-2026-11-30.json.gz.b64"
MANIFEST_PATH = ROOT / "data/noema-005/memory-working-set-sweep-run114-manifest-2026-11-30.json"
MANIFEST_SCHEMA_PATH = ROOT / "data/noema-005/memory-working-set-sweep-run114-manifest.schema.json"


class FrozenRun114SweepTests(unittest.TestCase):
    def test_frozen_artifact_hashes_and_manifest(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        schema = json.loads(MANIFEST_SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(manifest)
        base64_text = FROZEN_PATH.read_bytes().strip()
        compressed = base64.b64decode(base64_text, validate=True)
        raw = gzip.decompress(compressed)
        self.assertEqual(len(raw), manifest["result_file"]["raw_json_size_bytes"])
        self.assertEqual(len(compressed), manifest["result_file"]["compressed_gzip_size_bytes"])
        self.assertEqual(len(FROZEN_PATH.read_bytes()), manifest["result_file"]["base64_text_size_bytes"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), manifest["result_file"]["raw_json_sha256"])
        self.assertEqual(hashlib.sha256(compressed).hexdigest(), manifest["result_file"]["compressed_gzip_sha256"])

    def test_frozen_result_reproduces_all_embedded_reports(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        protocol_bytes = PROTOCOL_PATH.read_bytes()
        protocol = json.loads(protocol_bytes)
        protocol_schema = json.loads(PROTOCOL_SCHEMA_PATH.read_text(encoding="utf-8"))
        result_schema = json.loads(RESULT_SCHEMA_PATH.read_text(encoding="utf-8"))
        validate_protocol(protocol, protocol_schema)
        sweep = read_sweep_report(FROZEN_PATH)
        validate_sweep(sweep, protocol, result_schema, sha256_bytes(protocol_bytes))
        self.assertEqual(sweep["provenance"]["tested_head_sha"], manifest["provenance"]["tested_head_sha"])
        self.assertEqual(sweep["provenance"]["source_sha256"], manifest["provenance"]["source_sha256"])
        self.assertEqual(sweep["provenance"]["runner_sha256"], manifest["provenance"]["runner_sha256"])
        self.assertTrue(sweep["host_context_consistent"])
        self.assertEqual(sweep["provenance"]["reported_l3_cache"]["size"], "32768K")
        self.assertEqual([x["working_set_to_reported_l3_ratio"] for x in sweep["working_sets"]], [0.75, 3.0, 12.0, 24.0])
        for frozen, actual in zip(manifest["results"]["working_sets"], sweep["working_sets"], strict=True):
            self.assertEqual(frozen["report_sha256"], actual["report_sha256"])
            self.assertEqual(frozen["input_bytes"], actual["input_bytes"])
            self.assertEqual(frozen["working_set_to_l3_ratio"], actual["working_set_to_reported_l3_ratio"])
            self.assertEqual(frozen["process_peak_rss_platform_units"], actual["report"]["process_peak_rss_platform_units"])
            self.assertEqual(frozen["effective_input_throughput_gb_s"], {
                f"{case['method']}_workers_{case['requested_workers']}": round(case["effective_read_gb_s"], 4)
                for case in actual["report"]["cases"] if case["requested_workers"] in (4, 8)
            })


if __name__ == "__main__":
    unittest.main()
