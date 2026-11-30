from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.noema005_benchmark_protocol import (
    BenchmarkProtocolError,
    validate_physical_host_protocol,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/physical-host-benchmark-preregistration-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/physical-host-benchmark-preregistration-2026-11-30.schema.json"
FROZEN = ROOT / "data/noema-005/physical-host-benchmark-preregistration-derived-2026-11-30.json"
FROZEN_SCHEMA = ROOT / "data/noema-005/physical-host-benchmark-preregistration-derived.schema.json"


class Noema005PhysicalHostPreregistrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
        cls.frozen_schema = json.loads(FROZEN_SCHEMA.read_text(encoding="utf-8"))

    def test_protocol_and_frozen_summary_match_closed_schemas(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.protocol)
        Draft202012Validator.check_schema(self.frozen_schema)
        Draft202012Validator(self.frozen_schema, format_checker=FormatChecker()).validate(self.frozen)

    def test_frozen_configuration_counts_reproduce(self):
        self.assertEqual(validate_physical_host_protocol(self.protocol), self.frozen)
        self.assertEqual(self.frozen["correctness_configurations_per_host"], 160)
        self.assertEqual(self.frozen["performance_configurations_per_host"], 240)
        self.assertEqual(self.frozen["minimum_measured_runs_across_all_hosts"], 32000)

    def test_protocol_is_not_misrepresented_as_executed(self):
        self.assertEqual(self.protocol["status"], "preregistered_not_executed")
        self.assertFalse(self.protocol["execution_observed"])
        candidate = copy.deepcopy(self.protocol)
        candidate["execution_observed"] = True
        with self.assertRaisesRegex(BenchmarkProtocolError, "not an execution report"):
            validate_physical_host_protocol(candidate)

    def test_virtual_machines_cannot_satisfy_bare_metal_requirement(self):
        candidate = copy.deepcopy(self.protocol)
        candidate["hardware_requirements"]["physical_hosts_only"] = False
        with self.assertRaisesRegex(BenchmarkProtocolError, "bare-metal"):
            validate_physical_host_protocol(candidate)

    def test_literature_candidates_are_not_claimed_as_implemented(self):
        candidate = copy.deepcopy(self.protocol)
        candidate["candidate_algorithms"][0]["implementation_status"] = "present_in_native_benchmark"
        with self.assertRaisesRegex(BenchmarkProtocolError, "must not be presented as implemented"):
            validate_physical_host_protocol(candidate)

    def test_fast_math_and_fma_contraction_are_excluded_from_baseline(self):
        candidate = copy.deepcopy(self.protocol)
        candidate["compile_contract"]["fast_math_permitted"] = True
        with self.assertRaisesRegex(BenchmarkProtocolError, "fast-math"):
            validate_physical_host_protocol(candidate)
        candidate = copy.deepcopy(self.protocol)
        candidate["compile_contract"]["baseline_flags"].remove("-ffp-contract=off")
        with self.assertRaisesRegex(BenchmarkProtocolError, "implicit FMA"):
            validate_physical_host_protocol(candidate)

    def test_exact_and_compensated_guarantees_remain_distinct(self):
        exact = next(x for x in self.protocol["primary_algorithms"] if x["id"] == "exact_40_limb")
        compensated = next(x for x in self.protocol["primary_algorithms"] if x["id"] == "neumaier")
        self.assertIn("correct_rounding", exact["guarantee_scope"])
        self.assertIn("not_claimed_correctly_rounded", compensated["guarantee_scope"])

    def test_unapproved_observed_results_are_rejected(self):
        candidate = copy.deepcopy(self.protocol)
        candidate["observed_speedup"] = 4.2
        with self.assertRaisesRegex(BenchmarkProtocolError, "closed contract"):
            validate_physical_host_protocol(candidate)


if __name__ == "__main__":
    unittest.main()
