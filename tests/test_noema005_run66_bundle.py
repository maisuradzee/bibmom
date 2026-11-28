from __future__ import annotations

import copy
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.verify_noema005_run66_bundle import (
    ARTIFACT, MANIFEST, MANIFEST_SCHEMA, RAW_SCHEMA, validate_raw_report, verify_bundle,
)

ARTIFACT_PATH = ARTIFACT
RAW, MANIFEST_DATA = verify_bundle()


class Noema005Run66BundleTests(unittest.TestCase):
    def test_manifest_and_raw_schemas_validate(self):
        for schema_path in (RAW_SCHEMA, MANIFEST_SCHEMA):
            schema = __import__("json").loads(schema_path.read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
        manifest_schema = __import__("json").loads(MANIFEST_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(list(Draft202012Validator(manifest_schema, format_checker=FormatChecker()).iter_errors(MANIFEST_DATA)), [])

    def test_manifest_base_matches_exact_run66_pr_base(self):
        self.assertEqual(
            MANIFEST_DATA["source_main_sha"],
            "aaa0c2ee716d803681e737167039fd24f569a63f",
        )

    def test_frozen_case_and_run_counts(self):
        self.assertEqual(len(RAW["cases"]), 16)
        self.assertEqual(sum(case["runs"] for case in RAW["cases"]), 320)

    def test_compensated_state_merge_is_correct_and_naive_partials_are_not(self):
        self.assertEqual(MANIFEST_DATA["summary"]["openmp_neumaier_correct_runs"], 120)
        self.assertEqual(MANIFEST_DATA["summary"]["openmp_naive_correct_runs"], 0)

    def test_requested_threads_were_observed(self):
        self.assertTrue(MANIFEST_DATA["summary"]["all_requested_threads_observed"])
        self.assertTrue(all(case["actual_threads_min"] == case["requested_workers"] == case["actual_threads_max"] for case in RAW["cases"]))

    def test_speedups_are_against_matching_serial_algorithm(self):
        for layout in ("triplet_order", "grouped_cancellation"):
            serial = next(case for case in RAW["cases"] if case["layout"] == layout and case["method"] == "serial_neumaier")
            parallel = next(case for case in RAW["cases"] if case["layout"] == layout and case["method"] == "openmp_neumaier_state" and case["requested_workers"] == 4)
            self.assertLess(abs(parallel["speedup_vs_matching_serial"] - serial["median_wall_ns"] / parallel["median_wall_ns"]), 2e-5)

    def test_rss_is_cross_checked(self):
        self.assertEqual(MANIFEST_DATA["memory"]["process_peak_rss_kib"], MANIFEST_DATA["memory"]["gnu_time_peak_rss_kib"])

    def test_host_identifiers_are_not_persisted(self):
        self.assertFalse(any(MANIFEST_DATA["privacy"].values()))
        self.assertFalse(MANIFEST_DATA["environment"]["bare_metal_verified"])

    def test_mutated_raw_sample_is_rejected(self):
        raw = copy.deepcopy(RAW)
        raw["cases"][0]["wall_samples_ns"].pop()
        with self.assertRaises(ValueError):
            validate_raw_report(raw, MANIFEST_DATA)

    def test_mutated_manifest_source_hash_is_rejected(self):
        import json, tempfile
        manifest = copy.deepcopy(MANIFEST_DATA)
        manifest["source_sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_bundle(ARTIFACT_PATH, path)


if __name__ == "__main__":
    unittest.main()
