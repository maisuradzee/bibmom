from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from scripts.run_noema005_memory_working_set_counterbalanced_sweep import DEFAULT_PROTOCOL, PROTOCOL_SCHEMA

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/noema005_memory_bandwidth_counterbalanced.c"


class Noema005ProcessCpuWindowTests(unittest.TestCase):
    def test_source_nests_process_cpu_clock_inside_wall_clock(self):
        lines = SOURCE.read_text(encoding="utf-8").splitlines()
        def line(marker):
            return next(i for i, value in enumerate(lines) if marker in value)
        wall_start = line("double wall_start = now_ns(CLOCK_MONOTONIC);")
        cpu_start = line("double cpu_start = now_ns(CLOCK_PROCESS_CPUTIME_ID);")
        cpu_end = line("double cpu = now_ns(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;")
        wall_end = line("double wall = now_ns(CLOCK_MONOTONIC) - wall_start;")
        self.assertLess(wall_start, cpu_start)
        self.assertLess(cpu_start, cpu_end)
        self.assertLess(cpu_end, wall_end)

    def test_revision_two_protocol_and_schema_match_source_contract(self):
        protocol = json.loads(DEFAULT_PROTOCOL.read_text(encoding="utf-8"))
        schema = json.loads(PROTOCOL_SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(protocol)
        self.assertEqual(protocol["protocol_revision"], 2)
        self.assertEqual(protocol["timing_window"]["relation"], "process_cpu_interval_nested_inside_wall_interval")
        self.assertEqual(protocol["timing_window"]["start_order"], ["wall_start", "process_cpu_start"])
        self.assertEqual(protocol["timing_window"]["end_order"], ["process_cpu_end", "wall_end"])

    def test_protocol_requires_nested_window_acceptance(self):
        protocol = json.loads(DEFAULT_PROTOCOL.read_text(encoding="utf-8"))
        self.assertTrue(any("process CPU interval must be nested" in item for item in protocol["acceptance"]))


if __name__ == "__main__":
    unittest.main()
