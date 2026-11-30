from __future__ import annotations

import json
import unittest

from scripts.reproduce_noema005_measurement_order import DATA, SCHEMA, generate_schedule, reproduce
from scripts.run_noema005_memory_bandwidth_counterbalanced import purpose_metadata
from scripts.validate_noema005_memory_working_set_counterbalanced_sweep import validate_counterbalanced_report
from jsonschema import Draft202012Validator, FormatChecker


class CounterbalancedWorkingSetSweepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = reproduce(DATA, SCHEMA)
        cls.protocol = __import__("json").loads(DATA.read_text(encoding="utf-8"))
        cls.schedule = generate_schedule(cls.protocol["seed"])
        cls.schedule_sha256 = cls.summary["schedule_sha256"]
        cls.order_protocol_sha256 = "a" * 64

    def report(self):
        rounds = [
            {"round": item["round"], "offset": item["offset"], "order": list(item["order"])}
            for item in self.schedule["rounds"]
        ]
        return {
            "study_id": "NOEMA-2026-005",
            "experiment_id": "NOEMA-2026-005-MEMORY-003",
            "measurement_order": {
                "mode": "counterbalanced",
                "warmup_order": "reverse_base_order",
                "warmup_case_ids": list(reversed(list(self.schedule["base_order"]))),
                "base_order": list(self.schedule["base_order"]),
                "round_offsets": list(self.schedule["round_offsets"]),
                "rounds": rounds,
                "schedule_sha256": self.schedule_sha256,
            },
            "provenance": {
                **purpose_metadata("working_set_sweep"),
                "order_protocol_sha256": self.order_protocol_sha256,
                "order_schedule_sha256": self.schedule_sha256,
                "process_cpu_clock": "CLOCK_PROCESS_CPUTIME_ID",
                "process_cpu_window_relation": "nested_inside_wall_window",
            },
        }

    def test_revision_two_sweep_protocol_requires_nested_process_clock(self):
        from scripts.run_noema005_memory_working_set_counterbalanced_sweep import DEFAULT_PROTOCOL, PROTOCOL_SCHEMA
        protocol = json.loads(DEFAULT_PROTOCOL.read_text(encoding="utf-8"))
        schema = json.loads(PROTOCOL_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(protocol)
        self.assertEqual(protocol["protocol_revision"], 2)
        self.assertEqual(protocol["timing_window"]["relation"], "process_cpu_interval_nested_inside_wall_interval")

    def test_wrong_process_cpu_window_relation_is_rejected(self):
        report = self.report()
        report["process_cpu_window_relation"] = "extends_outside_wall_window"
        with self.assertRaisesRegex(ValueError, "process CPU window"):
            validate_counterbalanced_report(report, self.schedule, self.schedule_sha256, self.order_protocol_sha256)

    def test_full_sweep_purpose_is_not_labelled_as_smoke(self):
        self.assertEqual(
            purpose_metadata("working_set_sweep"),
            {
                "benchmark_purpose": "working_set_sweep",
                "benchmark_role": "counterbalanced_working_set_measurement",
                "execution_mode": "hosted_single_runner_working_set_sweep",
            },
        )

    def test_smoke_purpose_remains_the_default_profile(self):
        self.assertEqual(
            purpose_metadata("smoke"),
            {
                "benchmark_purpose": "smoke",
                "benchmark_role": "correctness_and_order_smoke_test_only",
                "execution_mode": "hosted_smoke_test_only",
            },
        )

    def test_exact_counterbalanced_report_passes(self):
        validate_counterbalanced_report(
            self.report(), self.schedule, self.schedule_sha256, self.order_protocol_sha256
        )

    def test_wrong_native_runner_experiment_is_rejected(self):
        report = self.report()
        report["experiment_id"] = "NOEMA-2026-005-MEMORY-001"
        with self.assertRaisesRegex(ValueError, "MEMORY-003"):
            validate_counterbalanced_report(
                report, self.schedule, self.schedule_sha256, self.order_protocol_sha256
            )

    def test_wrong_purpose_is_rejected(self):
        report = self.report()
        report["provenance"]["benchmark_purpose"] = "smoke"
        with self.assertRaisesRegex(ValueError, "benchmark_purpose"):
            validate_counterbalanced_report(
                report, self.schedule, self.schedule_sha256, self.order_protocol_sha256
            )

    def test_wrong_order_protocol_digest_is_rejected(self):
        report = self.report()
        report["provenance"]["order_protocol_sha256"] = "b" * 64
        with self.assertRaisesRegex(ValueError, "order_protocol_sha256"):
            validate_counterbalanced_report(
                report, self.schedule, self.schedule_sha256, self.order_protocol_sha256
            )

    def test_wrong_schedule_digest_is_rejected(self):
        report = self.report()
        report["provenance"]["order_schedule_sha256"] = "c" * 64
        with self.assertRaisesRegex(ValueError, "order_schedule_sha256"):
            validate_counterbalanced_report(
                report, self.schedule, self.schedule_sha256, self.order_protocol_sha256
            )

    def test_round_order_mutation_is_rejected(self):
        report = self.report()
        report["measurement_order"]["rounds"][0]["order"].reverse()
        with self.assertRaisesRegex(ValueError, "trace differs"):
            validate_counterbalanced_report(
                report, self.schedule, self.schedule_sha256, self.order_protocol_sha256
            )


if __name__ == "__main__":
    unittest.main()
