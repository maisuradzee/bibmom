from __future__ import annotations

import copy
import json
import os
import shutil
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from scripts.reproduce_noema005_measurement_order import (
    DATA, generate_schedule, schedule_sha256, validate_report_order,
)
from scripts.run_noema005_memory_bandwidth_counterbalanced import run
from scripts.validate_noema005_memory_bandwidth_report import validate_report

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "data/noema-005/memory-working-set-order-smoke-2026-11-30.json"
FROZEN_SCHEMA = ROOT / "data/noema-005/memory-working-set-order-smoke-2026-11-30.schema.json"


class Noema005CounterbalancedNativeRunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        compiler = os.environ.get("CC", "gcc")
        if not shutil.which(compiler):
            raise unittest.SkipTest(f"native C compiler not available: {compiler}")
        cls.schedule = generate_schedule()
        cls.schedule_digest = schedule_sha256(cls.schedule)
        # A tiny fixture exercises native C/OpenMP order and exactness only.
        cls.report = run(64, "f" * 40, DATA)

    def test_native_report_passes_exact_reduction_validator(self):
        validate_report(self.report)
        self.assertEqual(self.report["experiment_id"], "NOEMA-2026-005-MEMORY-003")
        self.assertEqual(self.report["input"]["repeat_count"], 64)
        self.assertEqual(self.report["input"]["exact_sum"], 64)
        self.assertEqual(self.report["process_cpu_clock"], "CLOCK_PROCESS_CPUTIME_ID")
        self.assertEqual(self.report["process_cpu_window_relation"], "nested_inside_wall_window")

    def test_native_report_rejects_non_nested_process_cpu_window(self):
        mutated = copy.deepcopy(self.report)
        mutated["process_cpu_window_relation"] = "extends_outside_wall_window"
        with self.assertRaisesRegex(ValueError, "process CPU clock window must be nested"):
            validate_report(mutated)

    def test_native_report_emits_the_exact_frozen_schedule(self):
        validate_report_order(self.report, self.schedule, self.schedule_digest)
        metadata = self.report["measurement_order"]
        self.assertEqual(metadata["mode"], "counterbalanced")
        self.assertEqual(metadata["warmup_case_ids"], list(reversed(self.schedule["base_order"])))
        self.assertEqual(metadata["schedule_sha256"], self.schedule_digest)

    def test_every_case_has_five_samples_and_correctness_is_preserved(self):
        self.assertEqual(len(self.report["cases"]), 15)
        for case in self.report["cases"]:
            self.assertEqual(case["runs"], 5)
            self.assertEqual(case["actual_threads_min"], case["requested_workers"])
            self.assertEqual(case["actual_threads_max"], case["requested_workers"])
            naive = "naive" in case["method"]
            self.assertEqual(case["correct_runs"], 0 if naive else 5)

    def test_round_trace_covers_all_cases_once(self):
        for round_item in self.report["measurement_order"]["rounds"]:
            self.assertEqual(len(round_item["order"]), 15)
            self.assertEqual(set(round_item["order"]), set(self.schedule["base_order"]))

    def test_tampered_order_trace_is_rejected(self):
        mutated = copy.deepcopy(self.report)
        first = mutated["measurement_order"]["rounds"][0]["order"]
        first[0], first[1] = first[1], first[0]
        with self.assertRaisesRegex(ValueError, "differs from the frozen schedule"):
            validate_report_order(mutated, self.schedule, self.schedule_digest)


    def test_frozen_smoke_summary_is_schema_valid_and_not_a_performance_result(self):
        record = json.loads(FROZEN.read_text(encoding="utf-8"))
        schema = json.loads(FROZEN_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
        self.assertEqual(record["schedule"]["sha256"], self.schedule_digest)
        self.assertEqual(record["provenance"]["order_schedule_sha256"], self.schedule_digest)
        self.assertFalse(record["performance_claim"])
        self.assertEqual(sum(x["total"] for x in record["correctness"].values()), 75)
        self.assertEqual(sum(x["correct"] for x in record["correctness"].values()), 50)
        rendered = json.dumps(record)
        self.assertNotIn("wall_samples_ns", rendered)
        self.assertNotIn("effective_read_gb_s", rendered)

    def test_smoke_result_is_not_a_performance_claim(self):
        provenance = self.report["provenance"]
        self.assertEqual(provenance["benchmark_role"], "correctness_and_order_smoke_test_only")
        self.assertEqual(provenance["execution_mode"], "hosted_smoke_test_only")
        for field in ("source_sha256", "algorithm_source_sha256", "runner_sha256", "order_protocol_sha256"):
            self.assertRegex(provenance[field], r"^[0-9a-f]{64}$")
        self.assertEqual(provenance["tested_head_sha"], "f" * 40)


if __name__ == "__main__":
    unittest.main()
