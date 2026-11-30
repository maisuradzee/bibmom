from __future__ import annotations

import json
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_noema005_memory004_cpu_wall_audit import (
    EXPECTED, EXPECTED_SCHEMA, FROZEN_SOURCE_PATHS, SOURCE_PINS,
    ROOT, git_blob_sha1, reproduce, summarize_report,
)


class Memory004CpuWallAuditTests(unittest.TestCase):
    def test_frozen_memory004_cpu_wall_audit_reproduces_exactly(self):
        result = reproduce()
        self.assertEqual(result["methodology"]["sample_pairs"], 300)
        self.assertEqual(result["results"]["process_cpu_gt_wall_count"], 288)
        self.assertEqual(result["results"]["ratio_above_reported_cpu_count_plus_0_05_count"], 19)
        self.assertEqual(result["results"]["serial_ratio_above_reported_cpu_count_plus_0_05_count"], 5)
        self.assertEqual(result["results"]["max_process_cpu_to_wall_ratio"], 7.592913)
        self.assertEqual(result["results"]["flagged_working_sets"], ["24MiB"])

    def test_run118_source_pins_are_verified_against_archived_bytes(self):
        self.assertEqual(set(FROZEN_SOURCE_PATHS), set(SOURCE_PINS))
        for original_path, expected_sha in SOURCE_PINS.items():
            snapshot_path = ROOT / FROZEN_SOURCE_PATHS[original_path]
            self.assertTrue(snapshot_path.is_file(), str(snapshot_path))
            self.assertEqual(git_blob_sha1(snapshot_path.read_bytes()), expected_sha)

    def test_frozen_audit_schema_is_valid(self):
        schema = json.loads(EXPECTED_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        result = json.loads(EXPECTED.read_text(encoding="utf-8"))
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(result)

    def test_reported_cpu_count_threshold_is_not_called_effective_capacity(self):
        result = json.loads(EXPECTED.read_text(encoding="utf-8"))
        self.assertEqual(result["host"]["reported_cpu_count"], 4)
        self.assertFalse(result["host"]["effective_cpuset_recorded"])
        self.assertIn("not an effective cpuset", result["methodology"]["threshold_basis"])
        self.assertIn("rather than proof", result["interpretation"])

    def test_serial_cpu_time_anomaly_is_preserved_without_causal_claim(self):
        result = json.loads(EXPECTED.read_text(encoding="utf-8"))
        self.assertEqual(result["results"]["serial_sample_pairs"], 60)
        self.assertEqual(result["results"]["serial_process_cpu_gt_wall_count"], 49)
        self.assertEqual(result["results"]["serial_ratio_above_reported_cpu_count_plus_0_05_count"], 5)
        self.assertIn("host or code defect", result["interpretation"])
        self.assertIn("CLOCK_PROCESS_CPUTIME_ID", result["interpretation"])

    def test_missing_or_mismatched_sample_arrays_fail_closed(self):
        report = {
            "provenance": {"machine": "x86_64", "cpu_count": 4},
            "working_sets": [{
                "label": "24MiB",
                "report": {"cases": [{
                    "method": "serial_naive", "requested_workers": 1,
                    "wall_samples_ns": [100, 100, 100, 100, 100],
                    "process_cpu_samples_ns": [100, 100, 100, 100],
                }]}
            }] * 4,
        }
        manifest = {
            "run_id": 1, "run_url": "https://example.invalid", "artifact_id": 1,
            "artifact_zip_sha256": "0" * 64, "raw_report_sha256": "0" * 64,
            "tested_head_sha": "0" * 40,
        }
        with self.assertRaisesRegex(ValueError, "exactly 15 cases"):
            summarize_report(report, manifest)


if __name__ == "__main__":
    unittest.main()
