from __future__ import annotations

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from scripts.reproduce_noema005_measurement_order import (
    CASE_IDS, DATA, SCHEMA, generate_schedule, reproduce,
)

ROOT = Path(__file__).resolve().parents[1]
NATIVE_SOURCE = ROOT / "scripts/noema005_memory_bandwidth_benchmark.c"


class Noema005MeasurementOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_frozen_schedule_reproduces(self):
        result = reproduce()
        self.assertEqual(result["case_count"], 15)
        self.assertEqual(result["round_count"], 5)
        self.assertEqual(result["measured_runs_per_working_set"], 75)
        self.assertTrue(result["all_cases_once_per_round"])
        self.assertTrue(result["all_case_positions_distinct"])
        self.assertEqual(result["native_c_runner_integration"], "implemented_and_smoke_tested")
        self.assertEqual(result["benchmark_execution"], "native_smoke_test_only")

    def test_protocol_matches_closed_schema(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.protocol)

    def test_case_ids_match_native_method_names(self):
        source = NATIVE_SOURCE.read_text(encoding="utf-8")
        for method in ("serial_naive", "serial_long_double", "serial_neumaier",
                       "openmp_naive_partials", "openmp_long_double", "openmp_neumaier_state"):
            self.assertIn(f'"{method}"', source)
        self.assertEqual(len(CASE_IDS), 15)

    def test_each_round_contains_all_cases_once(self):
        schedule = generate_schedule(self.protocol["seed"])
        for round_item in schedule["rounds"]:
            self.assertEqual(len(round_item["order"]), 15)
            self.assertEqual(set(round_item["order"]), set(CASE_IDS))
            self.assertEqual(len(round_item["order"]), len(set(round_item["order"])))

    def test_each_case_moves_to_a_distinct_position(self):
        schedule = generate_schedule(self.protocol["seed"])
        for positions in schedule["positions_by_case"].values():
            self.assertEqual(len(positions), 5)
            self.assertEqual(len(set(positions)), 5)

    def test_seed_is_deterministic_and_changes_the_base_order(self):
        same = generate_schedule(self.protocol["seed"])
        self.assertEqual(same, generate_schedule(self.protocol["seed"]))
        self.assertNotEqual(same["base_order"], generate_schedule(self.protocol["seed"] + 1)["base_order"])

    def test_protocol_rejects_duplicate_case_order(self):
        mutated = json.loads(json.dumps(self.protocol))
        mutated["randomization"]["base_order"][0] = mutated["randomization"]["base_order"][1]
        with self.assertRaises(ValidationError):
            Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(mutated)

    def test_protocol_does_not_overstate_execution(self):
        self.assertEqual(self.protocol["status"], "preregistered_smoke_tested_not_performance_benchmarked")
        self.assertFalse(self.protocol["interpretation"]["causal_or_performance_claim_permitted"])
        self.assertEqual(self.protocol["implementation_status"]["native_c_runner_integration"], "implemented_and_smoke_tested")
        self.assertEqual(self.protocol["implementation_status"]["benchmark_execution"], "native_smoke_test_only")


if __name__ == "__main__":
    unittest.main()
