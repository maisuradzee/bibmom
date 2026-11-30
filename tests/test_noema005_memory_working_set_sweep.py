from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from scripts.run_noema005_memory_bandwidth_benchmark import discover_cache_hierarchy, select_l3_cache
from scripts.validate_noema005_memory_working_set_sweep import build_sweep, parse_cache_size_bytes, validate_protocol, validate_sweep

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = ROOT / "data/noema-005/memory-working-set-sweep-protocol-2026-11-30.json"
PROTOCOL_SCHEMA_PATH = ROOT / "data/noema-005/memory-working-set-sweep-protocol-2026-11-30.schema.json"
RESULT_SCHEMA_PATH = ROOT / "data/noema-005/memory-working-set-sweep-result.schema.json"


def fixture_report(specification, *, head="d" * 40, source="a" * 64, runner="b" * 64, l3="491520K", machine="x86_64"):
    repeat = specification["repeat_count"]
    size = specification["expected_bytes"]
    serial_baselines = {"serial_naive": 100000.0, "serial_long_double": 120000.0, "serial_neumaier": 150000.0}
    cases = []
    for method, median in serial_baselines.items():
        samples = [median - 2, median - 1, median, median + 1, median + 2]
        cases.append({
            "method": method, "requested_workers": 1, "actual_threads_min": 1, "actual_threads_max": 1,
            "correct_runs": 0 if method == "serial_naive" else 5, "runs": 5,
            "median_wall_ns": median, "median_process_cpu_ns": median,
            "speedup_vs_matching_serial": 1.0, "effective_read_gb_s": size / median,
            "bytes_read_per_run": size, "wall_samples_ns": samples, "process_cpu_samples_ns": samples,
        })
    for workers in (1, 2, 4, 8):
        for method, baseline in (
            ("openmp_naive_partials", "serial_naive"),
            ("openmp_long_double", "serial_long_double"),
            ("openmp_neumaier_state", "serial_neumaier"),
        ):
            median = serial_baselines[baseline] * (1.0 + workers / 10.0)
            samples = [median - 2, median - 1, median, median + 1, median + 2]
            cases.append({
                "method": method, "requested_workers": workers, "actual_threads_min": workers, "actual_threads_max": workers,
                "correct_runs": 0 if method == "openmp_naive_partials" else 5, "runs": 5,
                "median_wall_ns": median, "median_process_cpu_ns": median * workers,
                "speedup_vs_matching_serial": serial_baselines[baseline] / median,
                "effective_read_gb_s": size / median, "bytes_read_per_run": size,
                "wall_samples_ns": samples, "process_cpu_samples_ns": [value * workers for value in samples],
            })
    return {
        "study_id": "NOEMA-2026-005", "experiment_id": "NOEMA-2026-005-MEMORY-001",
        "status": "synthetic_memory_backed_reduction", "methodology": "Synthetic fixture used only to test the sweep validator.",
        "environment": {"openmp_version": 201511, "processors": 4, "double_mant_dig": 53, "long_double_mant_dig": 64, "sizeof_double": 8, "sizeof_long_double": 16},
        "input": {"pattern": ["2^53", "1", "-2^53"], "repeat_count": repeat, "elements": repeat * 3, "bytes": size, "exact_sum": repeat, "alignment_bytes": 64},
        "workers": [1, 2, 4, 8], "warmups": 1, "repetitions": 5, "cases_expected": 15,
        "process_peak_rss_platform_units": 100000, "cases": cases,
        "provenance": {
            "captured_at_utc": "2026-11-30T05:00:00+00:00", "source_sha256": source, "runner_sha256": runner,
            "tested_head_sha": head, "machine": machine, "platform": "Linux-test", "cpu_count": 4,
            "l3_cache_size": l3,
            "reported_l3_cache": {"status": "single_instance" if l3 else "not_found", "level": 3 if l3 else None, "type": "Unified" if l3 else None, "size": l3, "shared_cpu_list": "0-3" if l3 else None},
            "cgroup_cpu_max": "400000 100000", "cgroup_cpuset_cpus": "0-3",
        },
    }


class MemoryWorkingSetSweepTests(unittest.TestCase):
    def setUp(self):
        self.protocol = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
        self.protocol_schema = json.loads(PROTOCOL_SCHEMA_PATH.read_text(encoding="utf-8"))
        self.result_schema = json.loads(RESULT_SCHEMA_PATH.read_text(encoding="utf-8"))
        validate_protocol(self.protocol, self.protocol_schema)
        self.protocol_sha = "c" * 64
        self.reports = [fixture_report(item) for item in self.protocol["working_sets"]]

    def test_preregistered_sizes_are_triplet_aligned(self):
        for item in self.protocol["working_sets"]:
            self.assertEqual(item["expected_bytes"], item["repeat_count"] * 24)
            self.assertEqual(item["repeat_count"] % 8, 0)

    def test_valid_four_size_sweep_reproduces(self):
        sweep = build_sweep(self.protocol, self.reports, self.protocol_sha)
        validate_sweep(sweep, self.protocol, self.result_schema, self.protocol_sha)
        self.assertEqual([x["label"] for x in sweep["working_sets"]], ["24MiB", "96MiB", "384MiB", "768MiB"])
        self.assertTrue(sweep["host_context_consistent"])
        self.assertEqual(sweep["working_sets"][0]["reported_l3_cache_bytes"], 503316480)
        self.assertEqual(sweep["working_sets"][0]["working_set_to_reported_l3_ratio"], 0.05)

    def test_report_byte_mutation_is_rejected(self):
        sweep = build_sweep(self.protocol, self.reports, self.protocol_sha)
        sweep["working_sets"][0]["report"]["input"]["bytes"] += 8
        with self.assertRaisesRegex(ValueError, "input dimensions"):
            validate_sweep(sweep, self.protocol, self.result_schema, self.protocol_sha)

    def test_report_sha_tampering_is_rejected(self):
        sweep = build_sweep(self.protocol, self.reports, self.protocol_sha)
        sweep["working_sets"][0]["report_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "report SHA-256"):
            validate_sweep(sweep, self.protocol, self.result_schema, self.protocol_sha)

    def test_l3_ratio_tampering_is_rejected(self):
        sweep = build_sweep(self.protocol, self.reports, self.protocol_sha)
        sweep["working_sets"][0]["working_set_to_reported_l3_ratio"] = 0.2
        with self.assertRaisesRegex(ValueError, "capacity comparison"):
            validate_sweep(sweep, self.protocol, self.result_schema, self.protocol_sha)

    def test_mixed_source_sha_is_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[2]["provenance"]["source_sha256"] = "e" * 64
        with self.assertRaisesRegex(ValueError, "C source SHA"):
            build_sweep(self.protocol, reports, self.protocol_sha)

    def test_mixed_tested_head_is_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[1]["provenance"]["tested_head_sha"] = "e" * 40
        with self.assertRaisesRegex(ValueError, "exact tested head"):
            build_sweep(self.protocol, reports, self.protocol_sha)

    def test_inconsistent_host_context_is_flagged_not_pooled(self):
        reports = copy.deepcopy(self.reports)
        reports[3]["provenance"]["machine"] = "other-architecture"
        sweep = build_sweep(self.protocol, reports, self.protocol_sha)
        self.assertFalse(sweep["host_context_consistent"])
        validate_sweep(sweep, self.protocol, self.result_schema, self.protocol_sha)

    def test_multiple_or_missing_l3_is_not_summed(self):
        reports = copy.deepcopy(self.reports)
        reports[0]["provenance"]["reported_l3_cache"] = {
            "status": "multiple_instances", "level": 3, "type": "Unified",
            "entries": [{"size": "256M"}, {"size": "256M"}],
        }
        reports[0]["provenance"]["l3_cache_size"] = None
        sweep = build_sweep(self.protocol, reports, self.protocol_sha)
        self.assertIsNone(sweep["working_sets"][0]["reported_l3_cache_bytes"])
        self.assertIsNone(sweep["working_sets"][0]["working_set_to_reported_l3_ratio"])
        self.assertEqual(sweep["working_sets"][0]["capacity_relation"], "unknown")

    def test_protocol_digest_must_match(self):
        sweep = build_sweep(self.protocol, self.reports, self.protocol_sha)
        with self.assertRaisesRegex(ValueError, "protocol SHA-256"):
            validate_sweep(sweep, self.protocol, self.result_schema, "d" * 64)

    def test_cache_size_parser_uses_sysfs_kilobyte_units(self):
        self.assertEqual(parse_cache_size_bytes("491520K"), 503316480)
        self.assertEqual(parse_cache_size_bytes("1G"), 1073741824)
        self.assertIsNone(parse_cache_size_bytes("unknown"))

    def test_sysfs_discovery_uses_level_type_and_shared_cpu_list(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def add_cache(cpu, index, level, kind, size, shared, cache_id):
                entry = root / cpu / "cache" / index
                entry.mkdir(parents=True)
                for name, value in (
                    ("level", level), ("type", kind), ("size", size),
                    ("shared_cpu_list", shared), ("id", cache_id),
                ):
                    (entry / name).write_text(value, encoding="utf-8")

            add_cache("cpu0", "index0", "1", "Data", "32K", "0", "0")
            add_cache("cpu0", "index1", "1", "Instruction", "32K", "0", "0")
            add_cache("cpu0", "index2", "2", "Unified", "512K", "0", "0")
            add_cache("cpu0", "index7", "3", "Unified", "491520K", "0-3", "0")
            # A second CPU view with the same explicit sharing set is one cache.
            add_cache("cpu1", "index7", "3", "Unified", "491520K", "0-3", "0")
            caches = discover_cache_hierarchy(root)
            l3 = select_l3_cache(caches)
            self.assertEqual(len(caches), 4)
            self.assertEqual(l3["status"], "single_instance")
            self.assertEqual(l3["size"], "491520K")
            self.assertEqual(l3["level"], 3)
            self.assertEqual(len(l3["cpu_views"]), 2)

    def test_ambiguous_l3_instances_are_not_collapsed(self):
        entries = [
            {"index": "index3", "level": 3, "type": "Unified", "size": "256M", "shared_cpu_list": "0-3"},
            {"index": "index7", "level": 3, "type": "Unified", "size": "256M", "shared_cpu_list": "4-7"},
        ]
        l3 = select_l3_cache(entries)
        self.assertEqual(l3["status"], "multiple_instances")
        self.assertEqual(len(l3["entries"]), 2)


if __name__ == "__main__":
    unittest.main()
