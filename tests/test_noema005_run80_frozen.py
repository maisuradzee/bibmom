from __future__ import annotations
import gzip
import hashlib
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-005"


class Run80FrozenArtifactTests(unittest.TestCase):
    def test_frozen_artifact_hash_schema_and_result_matrix(self):
        manifest = json.loads((DATA / "run80-openmp-manifest.json").read_text(encoding="utf-8"))
        compressed_path = DATA / manifest["compressed_artifact"]
        compressed = compressed_path.read_bytes()
        self.assertEqual(hashlib.sha256(compressed).hexdigest(), manifest["compressed_artifact_sha256"])
        raw = gzip.decompress(compressed)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), manifest["raw_report_sha256"])
        report = json.loads(raw)
        schema = json.loads((DATA / "run80-openmp-report.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(report)
        measured = [row for row in report["rows"] if row["phase"] == "measured"]
        warmups = [row for row in report["rows"] if row["phase"] == "warmup"]
        self.assertEqual(len(measured), manifest["measured_rows"])
        self.assertEqual(len(warmups), manifest["warmup_rows"])
        self.assertEqual(sum(row["exact_match"] for row in measured), manifest["measured_exact_matches"])
        self.assertEqual(report["observed_actual_worker_counts"], [1, 2, 4, 8])
        for layout in ("interleaved", "grouped"):
            rows = [r for r in measured if r["layout"] == layout and r["algorithm"] == "neumaier_state"]
            self.assertEqual(len(rows), 20)
            self.assertTrue(all(r["exact_match"] for r in rows))
        self.assertEqual(report["environment"]["cgroup_cpu"]["quota_cpu_equivalents"], 4)
        self.assertIn("KVM", report["environment"]["virtualization"])


if __name__ == "__main__":
    unittest.main()
