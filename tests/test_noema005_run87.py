from __future__ import annotations

import csv
import hashlib
import json
import statistics
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005"
MANIFEST_PATH = DATA / "run87-openmp-manifest.json"
RAW_PATH = DATA / "run87-openmp-raw.csv"
SCHEMA_PATH = DATA / "run87-openmp-manifest.schema.json"
SOURCE_PATH = ROOT / "scripts/noema005/run87_openmp.c"
RUNNER_PATH = ROOT / "scripts/noema005/run87.py"


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def deterministic_input_sha256(groups: int) -> str:
    block = struct.pack("<4d", 1.0e16, 1.0, -1.0e16, 1.0) * 65_536
    digest = hashlib.sha256()
    while groups >= 65_536:
        digest.update(block)
        groups -= 65_536
    if groups:
        digest.update(struct.pack("<4d", 1.0e16, 1.0, -1.0e16, 1.0) * groups)
    return digest.hexdigest()


class Run87FrozenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        with RAW_PATH.open(encoding="utf-8", newline="") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_closed_schema_and_manifest(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.manifest))
        self.assertEqual(errors, [])

    def test_raw_source_runner_and_input_hashes(self):
        self.assertEqual(hashlib.sha256(RAW_PATH.read_bytes()).hexdigest(), self.manifest["raw_artifact"]["sha256"])
        self.assertEqual(hashlib.sha256(SOURCE_PATH.read_bytes()).hexdigest(), self.manifest["source"]["sha256"])
        self.assertEqual(git_blob_sha1(RUNNER_PATH.read_bytes()), self.manifest["runner"]["git_blob_sha1"])
        self.assertEqual(self.manifest["input"]["sha256"], deterministic_input_sha256(self.manifest["input"]["groups"]))

    def test_measurement_matrix_and_exactness(self):
        warmups = [row for row in self.rows if int(row["rep"]) == 0]
        measured = [row for row in self.rows if int(row["rep"]) > 0]
        self.assertEqual((len(self.rows), len(warmups), len(measured)), (72, 12, 60))
        expected = 16_777_216.0
        for algorithm in ("naive", "kahan"):
            subset = [row for row in measured if row["algorithm"] == algorithm]
            self.assertEqual(len(subset), 15)
            self.assertTrue(all(float(row["result"]) != expected for row in subset))
        for algorithm in ("neumaier_serial", "neumaier_tree"):
            subset = [row for row in measured if row["algorithm"] == algorithm]
            self.assertEqual(len(subset), 15)
            self.assertTrue(all(float(row["result"]) == expected for row in subset))
        self.assertEqual(sorted({int(row["actual_team"]) for row in measured}), [1, 2, 4])
        self.assertEqual(self.manifest["summary"]["measured_exact_runs"], 30)
        self.assertEqual(self.manifest["summary"]["measured_runs"], 60)

    def test_summary_matches_every_raw_cell(self):
        measured = [row for row in self.rows if int(row["rep"]) > 0]
        for cell in self.manifest["summary"]["cells"]:
            subset = [
                row for row in measured
                if row["algorithm"] == cell["algorithm"]
                and int(row["requested_threads"]) == cell["requested_threads"]
            ]
            times = [float(row["seconds"]) for row in subset]
            throughput = [float(row["effective_GBps"]) for row in subset]
            results = [float(row["result"]) for row in subset]
            self.assertEqual(len(subset), 5)
            self.assertEqual(cell["actual_team_counts"], sorted({int(row["actual_team"]) for row in subset}))
            self.assertEqual(cell["repetitions"], 5)
            self.assertAlmostEqual(cell["median_seconds"], statistics.median(times), places=12)
            self.assertAlmostEqual(cell["min_seconds"], min(times), places=12)
            self.assertAlmostEqual(cell["max_seconds"], max(times), places=12)
            self.assertAlmostEqual(cell["median_effective_scan_GBps"], statistics.median(throughput), places=9)
            self.assertEqual(cell["exact_runs"], sum(value == 16_777_216.0 for value in results))
            self.assertEqual(cell["results"], results)
            self.assertEqual(cell["maxrss_kib"], max(int(row["maxrss_kib"]) for row in subset))

    def test_environment_and_claim_boundaries(self):
        environment = self.manifest["environment"]
        self.assertEqual(environment["virtualization"], "KVM")
        self.assertEqual(environment["cpu_quota_equivalents"], 4.0)
        self.assertEqual(environment["visible_cpus"], 5)
        self.assertFalse(environment["physical_host_replication"])
        self.assertEqual(environment["hardware_dram_counters"], "not available")
        self.assertGreaterEqual(self.manifest["cgroup_delta"]["nr_throttled"], 0)
        self.assertGreaterEqual(self.manifest["cgroup_delta"]["throttled_usec"], 0)
        self.assertTrue(any("not measured DRAM bandwidth" in item for item in self.manifest["limitations"]))

    def test_runner_small_native_smoke(self):
        with tempfile.TemporaryDirectory() as temporary:
            result = subprocess.run(
                [
                    sys.executable, str(RUNNER_PATH),
                    "--n", "4096",
                    "--repetitions", "1",
                    "--output-dir", temporary,
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            output = Path(temporary)
            with (output / "run87-openmp-raw.csv").open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 24)
            self.assertEqual(sum(int(row["rep"]) > 0 for row in rows), 12)
            self.assertTrue((output / "run87-openmp-manifest.json").is_file())


if __name__ == "__main__":
    unittest.main()
