from __future__ import annotations

import copy
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "data/noema-005/worker-cpu-capacity-diagnostics-protocol-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/worker-cpu-capacity-diagnostics-protocol-2026-11-30.schema.json"

from scripts.validate_noema005_memory_bandwidth_report import (
    validate_cpu_capacity_metadata,
    validate_worker_cpu_metrics,
)


def capacity_fixture():
    return {
        "status": "available",
        "cgroup_v2_status": "available",
        "launcher_thread_affinity_cpu_count": 3,
        "cpuset_effective_cpu_count": 3,
        "launcher_thread_cpuset_intersection_count": 2,
        "finite_cpu_quota_ancestor_count": 1,
        "quota_core_equivalent_upper_bound": 4.0,
        "visible_cgroup_cpu_capacity_upper_bound": 3,
        "outer_ancestors_may_be_hidden": True,
        "capacity_basis": "minimum of effective cpuset count and all visible finite cgroup-v2 ancestor cpu.max quota ratios; visible-mount diagnostic upper bound only",
        "parse_warning": False,
        "privacy": {
            "cpu_ids_included": False,
            "cgroup_paths_included": False,
            "mountinfo_included": False,
        },
    }


def worker_fixture():
    return {
        "worker_cpu_clock": "CLOCK_THREAD_CPUTIME_ID",
        "worker_cpu_clock_available": True,
        "worker_cpu_scope": "serial reduction loop or per-thread OpenMP loop body; excludes team creation, end barrier and serial merge",
        "worker_cpu_sum_samples_ns": [30.0, 33.0, 36.0],
        "worker_cpu_min_samples_ns": [10.0, 11.0, 12.0],
        "worker_cpu_max_samples_ns": [20.0, 22.0, 24.0],
    }


class Noema005WorkerCpuDiagnosticsTests(unittest.TestCase):
    def test_worker_cpu_samples_validate(self):
        validate_worker_cpu_metrics(worker_fixture(), 3)

    def test_legacy_case_without_worker_fields_remains_accepted(self):
        validate_worker_cpu_metrics({"method": "serial_naive"}, 3)

    def test_unavailable_clock_requires_null_samples(self):
        case = worker_fixture()
        case["worker_cpu_clock_available"] = False
        for key in ("worker_cpu_sum_samples_ns", "worker_cpu_min_samples_ns", "worker_cpu_max_samples_ns"):
            case[key] = [None, None, None]
        validate_worker_cpu_metrics(case, 3)
        case["worker_cpu_sum_samples_ns"][0] = 1.0
        with self.assertRaisesRegex(ValueError, "must not emit numeric"):
            validate_worker_cpu_metrics(case, 3)

    def test_worker_sum_cannot_be_smaller_than_maximum_worker(self):
        case = worker_fixture()
        case["worker_cpu_sum_samples_ns"][0] = 5.0
        with self.assertRaisesRegex(ValueError, "ordering"):
            validate_worker_cpu_metrics(case, 3)

    def test_worker_arrays_must_match_repetition_count(self):
        case = worker_fixture()
        case["worker_cpu_max_samples_ns"].pop()
        with self.assertRaisesRegex(ValueError, "match measured repetitions"):
            validate_worker_cpu_metrics(case, 3)


    def test_preregistered_diagnostics_protocol_matches_closed_schema(self):
        protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(protocol)

    def test_worker_clock_scope_is_explicit_and_separate_from_clock_id(self):
        protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        self.assertEqual(protocol["measurement_scope"]["worker_cpu_clock"], "CLOCK_THREAD_CPUTIME_ID")
        self.assertIn("loop body", protocol["measurement_scope"]["worker_cpu_scope"])
        self.assertIn("end barrier", protocol["measurement_scope"]["worker_cpu_scope"])

    def test_protocol_does_not_claim_global_cpu_capacity(self):
        protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        self.assertIn("outer ancestors may be hidden", protocol["measurement_scope"]["visibility_limit"])
        self.assertIn("not assumed to represent every OpenMP worker", protocol["measurement_scope"]["launcher_affinity"])

    def test_cpu_capacity_fixture_validates(self):
        validate_cpu_capacity_metadata(capacity_fixture())

    def test_cpu_capacity_must_disclose_hidden_outer_ancestors(self):
        value = capacity_fixture()
        value["outer_ancestors_may_be_hidden"] = False
        with self.assertRaisesRegex(ValueError, "hidden outer ancestors"):
            validate_cpu_capacity_metadata(value)

    def test_cpu_capacity_is_recomputed_from_visible_limits(self):
        value = capacity_fixture()
        value["visible_cgroup_cpu_capacity_upper_bound"] = 4
        with self.assertRaisesRegex(ValueError, "does not reproduce"):
            validate_cpu_capacity_metadata(value)

    def test_cpu_capacity_rejects_raw_paths_and_identifiers(self):
        value = capacity_fixture()
        value["raw_cgroup_path"] = "/sys/fs/cgroup/secret"
        with self.assertRaisesRegex(ValueError, "missing or unexpected"):
            validate_cpu_capacity_metadata(value)


if __name__ == "__main__":
    unittest.main()
