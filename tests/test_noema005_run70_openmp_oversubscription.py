from __future__ import annotations

import copy
import gzip
import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.verify_noema005_run70_openmp_oversubscription import (
    MANIFEST, MANIFEST_SCHEMA, RAW_SCHEMA, verify_bundle,
)

RAW_DATA, MANIFEST_DATA = verify_bundle()


class Noema005Run70OversubscriptionTests(unittest.TestCase):
    def test_raw_and_manifest_schemas_validate(self):
        for schema_path, instance in ((RAW_SCHEMA, RAW_DATA), (MANIFEST_SCHEMA, MANIFEST_DATA)):
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
            self.assertEqual(list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(instance)), [])

    def test_exact_case_and_measurement_counts(self):
        self.assertEqual(len(RAW_DATA["cases"]), 20)
        self.assertEqual(MANIFEST_DATA["summary"]["measured_run_count"], 400)

    def test_eight_native_threads_were_observed(self):
        eight = [case for case in RAW_DATA["cases"] if case["requested_workers"] == 8]
        self.assertEqual(len(eight), 4)
        self.assertTrue(all(case["actual_threads_min"] == 8 == case["actual_threads_max"] for case in eight))

    def test_full_neumaier_state_is_exact_on_both_frozen_layouts(self):
        self.assertEqual(MANIFEST_DATA["summary"]["openmp_neumaier_correct_runs"], 160)
        self.assertEqual(MANIFEST_DATA["summary"]["openmp_naive_correct_runs"], 0)
        for case in RAW_DATA["cases"]:
            if case["method"] == "openmp_neumaier_state":
                self.assertEqual(case["correctly_rounded_runs"], 20)
            if case["method"] == "openmp_naive_partials":
                self.assertEqual(case["correctly_rounded_runs"], 0)

    def test_eight_worker_medians_are_slower_than_four_worker_medians_in_this_run(self):
        for layout in ("triplet_order", "grouped_cancellation"):
            for method in ("openmp_naive_partials", "openmp_neumaier_state"):
                four = next(c for c in RAW_DATA["cases"] if c["layout"] == layout and c["method"] == method and c["requested_workers"] == 4)
                eight = next(c for c in RAW_DATA["cases"] if c["layout"] == layout and c["method"] == method and c["requested_workers"] == 8)
                self.assertGreater(eight["median_wall_ns"], four["median_wall_ns"])

    def test_frozen_hashes_are_present(self):
        for digest in (MANIFEST_DATA["source"]["sha256"], MANIFEST_DATA["runner"]["sha256"], MANIFEST_DATA["raw_report"]["artifact_sha256"], MANIFEST_DATA["raw_report"]["raw_sha256"]):
            self.assertRegex(digest, r"^[0-9a-f]{64}$")

    def test_runner_default_does_not_overwrite_frozen_raw_artifact(self):
        runner = (Path(__file__).resolve().parents[1] / "scripts/run_noema005_run70_openmp_oversubscription.sh").read_text(encoding="utf-8")
        self.assertIn("run70-openmp-rerun.json.gz", runner)
        self.assertNotIn("run70-openmp-raw-2026-11-29.json.gz}", runner)

    def test_host_identity_is_not_persisted_and_bare_metal_is_not_claimed(self):
        env = MANIFEST_DATA["environment"]
        self.assertFalse(env["bare_metal_verified"])
        self.assertFalse(env["host_name_persisted"])
        self.assertFalse(env["exact_cpu_ids_persisted"])

    def test_mutated_sample_count_is_rejected(self):
        raw = copy.deepcopy(RAW_DATA)
        raw["cases"][0]["wall_samples_ns"].pop()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "raw.json.gz"
            path.write_bytes(gzip.compress(json.dumps(raw).encode("utf-8")))
            with self.assertRaises(ValueError):
                verify_bundle(path, MANIFEST)

    def test_mutated_worker_count_is_rejected(self):
        raw = copy.deepcopy(RAW_DATA)
        next(case for case in raw["cases"] if case["requested_workers"] == 8)["actual_threads_max"] = 4
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "raw.json.gz"
            path.write_bytes(gzip.compress(json.dumps(raw).encode("utf-8")))
            with self.assertRaises(ValueError):
                verify_bundle(path, MANIFEST)


if __name__ == "__main__":
    unittest.main()
