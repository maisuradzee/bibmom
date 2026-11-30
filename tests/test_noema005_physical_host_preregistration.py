from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.noema005_benchmark_protocol import (
    BenchmarkProtocolError,
    validate_physical_host_protocol,
    verify_native_source_contract,
    verify_native_source_binding,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/physical-host-benchmark-preregistration-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/physical-host-benchmark-preregistration-2026-11-30.schema.json"
FROZEN = ROOT / "data/noema-005/physical-host-benchmark-preregistration-derived-2026-11-30.json"
FROZEN_SCHEMA = ROOT / "data/noema-005/physical-host-benchmark-preregistration-derived.schema.json"
SOURCE = ROOT / "scripts/noema005_native_accumulator_benchmark.c"


class Noema005PhysicalHostPreregistrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = json.loads(DATA.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
        cls.frozen_schema = json.loads(FROZEN_SCHEMA.read_text(encoding="utf-8"))
        cls.source_text = SOURCE.read_text(encoding="utf-8")

    def test_protocol_and_frozen_summary_match_closed_schemas(self):
        Draft202012Validator.check_schema(self.schema)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.protocol)
        Draft202012Validator.check_schema(self.frozen_schema)
        Draft202012Validator(self.frozen_schema, format_checker=FormatChecker()).validate(self.frozen)

    def test_source_binding_contract_and_frozen_configuration_counts_reproduce(self):
        source_bytes = SOURCE.read_bytes()
        binding = verify_native_source_binding(source_bytes, self.protocol)
        self.assertEqual(binding["git_blob_sha1"], self.protocol["baseline_source_blob_sha"])
        self.assertEqual(binding["sha256"], self.protocol["baseline_source_sha256"])
        self.assertEqual(verify_native_source_contract(self.source_text, self.protocol), {
            "values_per_repeat":3,"layout_names":["triplet_order","grouped_cancellation"],
            "input_generation":"value_at_on_the_fly","resident_array_workload_implemented":False,
            "memory_bandwidth_claim_permitted":False
        })
        self.assertEqual(validate_physical_host_protocol(self.protocol), self.frozen)
        self.assertEqual(self.frozen["correctness_configurations_per_host"],160)
        self.assertEqual(self.frozen["performance_configurations_per_host"],160)
        self.assertEqual(self.frozen["total_configurations_per_host"],320)
        self.assertEqual(self.frozen["minimum_measured_runs_across_all_hosts"],25600)
        self.assertEqual(self.frozen["minimum_warmup_runs_across_all_hosts"],6400)

    def test_protocol_is_not_misrepresented_as_executed(self):
        candidate=copy.deepcopy(self.protocol)
        candidate["execution_observed"]=True
        with self.assertRaisesRegex(BenchmarkProtocolError,"not an execution report"):
            validate_physical_host_protocol(candidate)

    def test_virtual_machines_cannot_satisfy_bare_metal_requirement(self):
        candidate=copy.deepcopy(self.protocol)
        candidate["hardware_requirements"]["physical_hosts_only"]=False
        with self.assertRaisesRegex(BenchmarkProtocolError,"bare-metal"):
            validate_physical_host_protocol(candidate)

    def test_literature_candidates_are_not_claimed_as_implemented(self):
        candidate=copy.deepcopy(self.protocol)
        candidate["candidate_algorithms"][0]["implementation_status"]="present_in_native_benchmark"
        with self.assertRaisesRegex(BenchmarkProtocolError,"must not be presented as implemented"):
            validate_physical_host_protocol(candidate)

    def test_resident_array_is_rejected_as_an_active_workload(self):
        candidate=copy.deepcopy(self.protocol)
        candidate["performance_workloads"].append("resident_array")
        with self.assertRaisesRegex(BenchmarkProtocolError,"two pinned C layouts"):
            validate_physical_host_protocol(candidate)

    def test_memory_bandwidth_claims_are_rejected(self):
        candidate=copy.deepcopy(self.protocol)
        candidate["measurement"]["performance_summaries"].append("effective_memory_bandwidth_bytes_per_s")
        with self.assertRaisesRegex(BenchmarkProtocolError,"mislabeled as memory bandwidth"):
            validate_physical_host_protocol(candidate)

    def test_process_rss_cannot_be_relabelled_per_algorithm_memory(self):
        candidate=copy.deepcopy(self.protocol)
        candidate["measurement"]["memory_scope"]["per_algorithm_memory_comparison_permitted"]=True
        with self.assertRaisesRegex(BenchmarkProtocolError,"process-level"):
            validate_physical_host_protocol(candidate)

    def test_source_hash_drift_is_rejected(self):
        changed = SOURCE.read_bytes() + b"\\n/* unreviewed change */\\n"
        with self.assertRaisesRegex(BenchmarkProtocolError, "Git blob SHA"):
            verify_native_source_binding(changed, self.protocol)

    def test_source_layout_drift_is_rejected(self):
        changed=self.source_text.replace('"grouped_cancellation"','"resident_array"')
        with self.assertRaisesRegex(BenchmarkProtocolError,"layouts differ"):
            verify_native_source_contract(changed,self.protocol)

    def test_exact_and_compensated_guarantees_remain_distinct(self):
        exact=next(x for x in self.protocol["primary_algorithms"] if x["id"]=="exact_40_limb")
        compensated=next(x for x in self.protocol["primary_algorithms"] if x["id"]=="neumaier")
        self.assertIn("correct_rounding",exact["guarantee_scope"])
        self.assertIn("not_claimed_correctly_rounded",compensated["guarantee_scope"])


if __name__ == "__main__":
    unittest.main()
