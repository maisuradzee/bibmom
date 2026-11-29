from __future__ import annotations
import csv, hashlib, json, struct, unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005"
MANIFEST = DATA / "run82-openmp-manifest.json"
RAW = DATA / "run82-openmp-raw.csv"

def input_sha256(groups: int) -> str:
    block = struct.pack("<4d", 1.0e16, 1.0, -1.0e16, 1.0) * 65536
    digest = hashlib.sha256()
    while groups >= 65536:
        digest.update(block)
        groups -= 65536
    if groups:
        digest.update(struct.pack("<4d", 1.0e16, 1.0, -1.0e16, 1.0) * groups)
    return digest.hexdigest()

class Run82FrozenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.schema = json.loads((DATA / "run82-openmp-manifest.schema.json").read_text(encoding="utf-8"))
        with RAW.open(encoding="utf-8", newline="") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_closed_manifest_schema(self):
        Draft202012Validator.check_schema(self.schema)
        errors = list(Draft202012Validator(self.schema, format_checker=FormatChecker()).iter_errors(self.manifest))
        self.assertEqual(errors, [])

    def test_hashes_and_deterministic_input(self):
        self.assertEqual(hashlib.sha256(RAW.read_bytes()).hexdigest(), self.manifest["raw_artifact"]["sha256"])
        self.assertEqual(hashlib.sha256((ROOT / "scripts/noema005/run82_openmp.c").read_bytes()).hexdigest(), self.manifest["source"]["sha256"])
        self.assertEqual(hashlib.sha256((ROOT / "scripts/noema005/run82.py").read_bytes()).hexdigest(), self.manifest["runner"]["sha256"])
        self.assertEqual(self.manifest["input"]["sha256"], input_sha256(self.manifest["input"]["groups"]))

    def test_raw_matrix_and_exactness(self):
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
        self.assertEqual(sorted({int(row["actual_team"]) for row in measured}), [1,2,4])
        self.assertEqual(self.manifest["summary"]["measured_exact_runs"], 30)
        self.assertEqual(self.manifest["summary"]["measured_runs"], 60)

    def test_environment_and_claim_boundaries(self):
        environment = self.manifest["environment"]
        self.assertEqual(environment["virtualization"], "KVM")
        self.assertEqual(environment["cpu_quota_equivalents"], 4.0)
        self.assertEqual(environment["visible_cpus"], 5)
        self.assertFalse(environment["physical_host_replication"])
        self.assertEqual(environment["hardware_dram_counters"], "not available")
        self.assertGreaterEqual(self.manifest["cgroup_delta"]["nr_throttled"], 0)
        self.assertGreaterEqual(self.manifest["cgroup_delta"]["throttled_usec"], 0)
        self.assertTrue(any("not a hardware DRAM-bandwidth counter" in item for item in self.manifest["limitations"]))

if __name__ == "__main__":
    unittest.main()
