from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_noema005_arm64_30_repeat import summarize_report

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "data/noema-005/arm64-30-repeat-aggregate-2026-11-29.json"
SUMMARY_SCHEMA = ROOT / "data/noema-005/arm64-30-repeat-aggregate.schema.json"
MANIFEST = ROOT / "data/noema-005/arm64-30-repeat-artifact-manifest-2026-11-29.json"
MANIFEST_SCHEMA = ROOT / "data/noema-005/arm64-30-repeat-artifact-manifest.schema.json"


def synthetic_report():
    layouts = ("triplet_order", "grouped_cancellation")
    methods = (
        "threaded_naive_scalar",
        "threaded_neumaier_scalar",
        "threaded_neumaier_state",
        "threaded_fsum_partials",
    )
    cases = []
    for layout in layouts:
        for method in methods:
            for workers in (1, 2, 4, 8):
                for partition in ("contiguous", "round_robin"):
                    cases.append({
                        "layout": layout,
                        "method": method,
                        "worker_count": workers,
                        "partitioning": partition,
                        "runs": 30,
                        "wall_samples_ns": [100] * 30,
                        "process_cpu_samples_ns": [120] * 30,
                        "median_wall_ns": 100,
                        "speedup_vs_matching_serial_baseline": 1.0,
                        "correctly_rounded_runs": 30 if method == "threaded_neumaier_state" else 0,
                        "cpu_parallelism_ratio_above_1_05": [True] * 30 if method == "threaded_neumaier_state" else [False] * 30,
                        "peak_traced_python_bytes": 2048,
                        "native_thread_identity_validated": True,
                        "native_thread_counts": [workers] * 30,
                    })
    serial = []
    for layout in layouts:
        for method in ("serial_naive", "serial_neumaier", "serial_math_fsum"):
            serial.append({
                "layout": layout,
                "method": method,
                "runs": 30,
                "wall_samples_ns": [100] * 30,
                "process_cpu_samples_ns": [100] * 30,
                "median_wall_ns": 100,
            })
    return {
        "experiment_id": "NOEMA-2026-005-REAL-THREADS-002",
        "environment": {
            "machine": "arm64",
            "python_implementation": "CPython",
            "python_version": "3.14.10",
            "gil_enabled": True,
            "cpu_count_process": 4,
        },
        "protocol": {"repetitions": 30},
        "privacy_sanitization": {"raw_native_thread_ids_removed": True},
        "threaded_cases": cases,
        "serial_baselines": serial,
    }


class NOEMA005ARM6430RepeatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
        cls.summary_schema = json.loads(SUMMARY_SCHEMA.read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.manifest_schema = json.loads(MANIFEST_SCHEMA.read_text(encoding="utf-8"))

    def test_frozen_summary_schema(self):
        Draft202012Validator.check_schema(self.summary_schema)
        errors = list(Draft202012Validator(self.summary_schema, format_checker=FormatChecker()).iter_errors(self.summary))
        self.assertEqual(errors, [])

    def test_artifact_manifest_schema(self):
        Draft202012Validator.check_schema(self.manifest_schema)
        errors = list(Draft202012Validator(self.manifest_schema, format_checker=FormatChecker()).iter_errors(self.manifest))
        self.assertEqual(errors, [])

    def test_three_batches_have_complete_measurement_volume(self):
        self.assertEqual(set(self.summary["runs"]), {"64", "65", "66", "74", "76"})
        self.assertEqual(self.summary["aggregate"]["threaded_measurements"], 38400)
        self.assertEqual(self.summary["aggregate"]["serial_baseline_measurements"], 3600)
        self.assertEqual(self.summary["aggregate"]["threaded_configurations"], 1280)
        for run in self.summary["runs"].values():
            self.assertEqual(len(run["cells"]), 4)
            for cell in run["cells"]:
                self.assertEqual(cell["threaded_configurations"], 64)
                self.assertEqual(cell["threaded_measurements"], 1920)
                self.assertEqual(cell["serial_baseline_measurements"], 180)
                self.assertEqual(cell["neumaier_state"]["exact_runs"], 480)

    def test_accuracy_result_and_no_general_speedup_claim(self):
        accuracy = self.summary["aggregate"]["accuracy_by_method"]
        self.assertEqual(accuracy["threaded_neumaier_state"], {"correct": 9600, "total": 9600})
        self.assertEqual(accuracy["threaded_naive_scalar"], {"correct": 0, "total": 9600})
        self.assertEqual(accuracy["threaded_neumaier_scalar"], {"correct": 8400, "total": 9600})
        self.assertEqual(accuracy["threaded_fsum_partials"], {"correct": 5040, "total": 5760})
        self.assertEqual(self.summary["aggregate"]["neumaier_state_configuration_medians_above_1"], 25)
        self.assertEqual(self.summary["aggregate"]["neumaier_state_configuration_medians_total"], 320)
        run_cells = [cell for run in self.summary["runs"].values() for cell in run["cells"]]
        self.assertEqual(sum(cell["neumaier_state"]["median_speedup"] < 1 for cell in run_cells), 19)

    def test_cpu_parallelism_and_memory_labels_are_explicit(self):
        cpu = self.summary["aggregate"]["cpu_wall_ratio_gt_1_05"]
        self.assertEqual(cpu["free_threaded"], {"runs": 3497, "total": 4800})
        self.assertEqual(cpu["gil_enabled"], {"runs": 5, "total": 4800})
        memory = self.summary["aggregate"]["median_tracemalloc_peak_bytes"]
        self.assertEqual(memory["gil_enabled"], 25375)
        self.assertEqual(memory["free_threaded"], 287315)
        self.assertEqual(memory["free_to_gil_ratio"], 11.323)
        self.assertTrue(any("not RSS" in limitation for limitation in self.summary["limitations"]))

    def test_artifact_manifest_has_twelve_expiring_public_artifacts(self):
        self.assertEqual(len(self.manifest["artifacts"]), 20)
        self.assertTrue(all(item["expires_at"] == "2026-12-29" for item in self.manifest["artifacts"]))
        self.assertTrue(all(len(item["artifact_zip_sha256"]) == 64 for item in self.manifest["artifacts"]))
        self.assertTrue(all(len(item["report_sha256"]) == 64 for item in self.manifest["artifacts"]))

    def test_report_aggregation_logic_on_synthetic_30_repeat_matrix(self):
        result = summarize_report(synthetic_report(), "ubuntu")
        self.assertEqual(result["threaded_configurations"], 64)
        self.assertEqual(result["threaded_measurements"], 1920)
        self.assertEqual(result["serial_baseline_measurements"], 180)
        self.assertEqual(result["neumaier_state"]["exact_runs"], 480)
        self.assertEqual(result["neumaier_state"]["median_speedup"], 1.0)
        self.assertEqual(result["neumaier_state"]["cpu_wall_ratio_gt_1_05_runs"], 480)

    def test_report_aggregation_rejects_unvalidated_native_threads(self):
        report = synthetic_report()
        report["threaded_cases"][0]["native_thread_identity_validated"] = False
        with self.assertRaisesRegex(ValueError, "native thread identity"):
            summarize_report(report, "ubuntu")


if __name__ == "__main__":
    unittest.main()
