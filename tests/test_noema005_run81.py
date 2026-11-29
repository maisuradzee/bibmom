from __future__ import annotations

import array
import ast
import csv
import gzip
import hashlib
import json
import shutil
import statistics
import subprocess
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "noema-005"
SOURCE = ROOT / "scripts" / "noema005" / "run81_openmp.c"
RUNNER = ROOT / "scripts" / "noema005" / "run81.py"


class Run81FrozenArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((DATA / "run81-openmp-manifest.json").read_text(encoding="utf-8"))
        cls.raw_compressed = (DATA / cls.manifest["raw_artifact"]).read_bytes()
        cls.raw_bytes = gzip.decompress(cls.raw_compressed)
        cls.raw = json.loads(cls.raw_bytes)
        cls.summary_compressed = (DATA / cls.manifest["summary_artifact"]).read_bytes()
        cls.summary = json.loads(gzip.decompress(cls.summary_compressed))

    def test_artifact_hashes_schema_and_counts(self):
        self.assertEqual(hashlib.sha256(self.raw_compressed).hexdigest(), self.manifest["raw_artifact_sha256"])
        self.assertEqual(hashlib.sha256(self.raw_bytes).hexdigest(), self.manifest["raw_report_sha256"])
        self.assertEqual(hashlib.sha256(self.summary_compressed).hexdigest(), self.manifest["summary_artifact_sha256"])
        self.assertEqual(hashlib.sha256(SOURCE.read_bytes()).hexdigest(), self.manifest["c_source_sha256"])
        self.assertEqual(hashlib.sha1(b"blob " + str(len(RUNNER.read_bytes())).encode() + b"\0" + RUNNER.read_bytes()).hexdigest(), self.manifest["committed_runner_git_blob_sha1"])
        raw_schema = json.loads((DATA / "run81-openmp-report.schema.json").read_text(encoding="utf-8"))
        summary_schema = json.loads((DATA / "run81-openmp-summary.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(raw_schema)
        Draft202012Validator.check_schema(summary_schema)
        Draft202012Validator(raw_schema, format_checker=FormatChecker()).validate(self.raw)
        Draft202012Validator(summary_schema, format_checker=FormatChecker()).validate(self.summary)
        measured = [row for row in self.raw["rows"] if row["phase"] == "measured"]
        warmups = [row for row in self.raw["rows"] if row["phase"] == "warmup"]
        self.assertEqual(len(measured), self.manifest["measured_rows"])
        self.assertEqual(len(warmups), self.manifest["warmup_rows"])
        self.assertEqual(sum(row["exact_match"] for row in measured), self.manifest["measured_exact_matches"])
        self.assertEqual(self.raw["observed_actual_worker_counts"], [1, 2, 4])
        self.assertEqual(self.summary["exact_matches"], 192)
        self.assertEqual(self.summary["input_sha256"], {x["layout"]: x["sha256"] for x in self.raw["inputs"]})
        self.assertEqual(self.raw["environment"]["cgroup_cpu_max"], "400000 100000")
        self.assertEqual(self.raw["environment"]["cgroup_memory_max"], "4294967296")
        self.assertEqual(self.raw["environment"]["virtualization"], "KVM")
        self.assertEqual(self.raw["environment"]["visible_cpu_count"], 5)

    def test_runner_source_parses_and_uses_the_recorded_protocol(self):
        source = RUNNER.read_text(encoding="utf-8")
        ast.parse(source)
        self.assertIn("for chunk in CHUNKS:", source)
        self.assertNotIn("CHECKS", source)
        self.assertNotIn("dynamic_statik", source)

    def test_summary_statistics_recompute_from_frozen_rows(self):
        measured = [row for row in self.raw["rows"] if row["phase"] == "measured"]
        cells = defaultdict(list)
        for row in measured:
            key = (row["layout"], row["schedule"], row["chunk"], row["requested_workers"], row["algorithm"])
            cells[key].append(row["wall_seconds"])

        def median_for(layout, schedule, chunk, workers, algorithm):
            return statistics.median(cells[(layout, schedule, chunk, workers, algorithm)])

        speedups = []
        tree_serial = []
        dynamic_static = []
        for layout in ("interleaved", "grouped"):
            for schedule in ("static", "dynamic"):
                for chunk in (4096, 65536):
                    for algorithm in ("pairwise_tree_state_merge", "serial_state_merge"):
                        speedups.append(median_for(layout, schedule, chunk, 1, algorithm) / median_for(layout, schedule, chunk, 4, algorithm))
            for schedule in ("static", "dynamic"):
                for chunk in (4096, 65536):
                    for workers in (1, 2, 4):
                        tree_serial.append(median_for(layout, schedule, chunk, workers, "pairwise_tree_state_merge") / median_for(layout, schedule, chunk, workers, "serial_state_merge"))
            for chunk in (4096, 65536):
                for algorithm in ("pairwise_tree_state_merge", "serial_state_merge"):
                    dynamic_static.append(median_for(layout, "dynamic", chunk, 4, algorithm) / median_for(layout, "static", chunk, 4, algorithm))

        analysis = self.summary["analysis"]
        self.assertEqual(analysis["four_vs_one_speedup"]["median"], round(statistics.median(speedups), 6))
        self.assertEqual(analysis["dynamic_vs_static_wall_ratio_at_four_workers"]["median"], round(statistics.median(dynamic_static), 6))
        self.assertEqual(analysis["dynamic_vs_static_wall_ratio_at_four_workers"]["dynamic_faster_comparisons"], sum(x < 1 for x in dynamic_static))
        self.assertEqual(analysis["pairwise_tree_vs_serial_wall_ratio"]["median"], round(statistics.median(tree_serial), 6))
        self.assertEqual(analysis["peak_rss_kib_max"], max(row["peak_rss_kib"] for row in measured))

    def test_manifest_input_hashes_and_synthetic_privacy_boundary(self):
        self.assertEqual(self.manifest["input_sha256"], {x["layout"]: x["sha256"] for x in self.raw["inputs"]})
        self.assertEqual(self.manifest["measured_exact_matches"], 192)
        self.assertTrue(all(row["result"] == 4194304.0 for row in self.raw["rows"]))
        self.assertEqual(self.raw["protocol"]["requested_workers"], [1, 2, 4])
        self.assertEqual(self.raw["protocol"]["schedules"], ["static", "dynamic"])
        self.assertEqual(self.raw["protocol"]["chunk_sizes"], [4096, 65536])


class Run81NativeOpenMPSmokeTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("gcc"), "GCC is required for the native OpenMP smoke test")
    def test_static_and_dynamic_schedules_with_serial_and_tree_merge(self):
        with tempfile.TemporaryDirectory(prefix="noema-run81-smoke-") as temp_dir:
            temp = Path(temp_dir)
            binary = temp / "run81-smoke"
            data = temp / "input.bin"
            groups = 4096
            with data.open("wb") as output:
                array.array("d", [1.0e16, 1.0, -1.0e16] * groups).tofile(output)
            subprocess.run(
                ["gcc", "-O2", "-fopenmp", "-std=c11", "-fno-fast-math", "-ffp-contract=off", str(SOURCE), "-o", str(binary)],
                check=True, capture_output=True, text=True
            )
            for schedule in ("static", "dynamic"):
                for requested in (1, 2, 4):
                    result = subprocess.run(
                        [str(binary), str(data), str(groups), str(requested), schedule, "64", "1"],
                        check=True, capture_output=True, text=True
                    )
                    rows = list(csv.DictReader(result.stdout.splitlines()))
                    measured = [row for row in rows if row["phase"] == "measured"]
                    self.assertEqual(len(measured), 2)
                    self.assertTrue(all(row["exact_match"] == "1" for row in measured))
                    self.assertTrue(all(1 <= int(row["actual_workers"]) <= requested for row in measured))


if __name__ == "__main__":
    unittest.main()
