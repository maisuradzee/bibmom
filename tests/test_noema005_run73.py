import gzip, hashlib, json, subprocess, sys, unittest
from fractions import Fraction
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/noema-005/raw/run73-native-openmp-algorithms-raw-2026-11-29.json.gz"
MANIFEST = ROOT / "data/noema-005/run73-native-openmp-algorithms-manifest-2026-11-29.json"
DERIVED = ROOT / "data/noema-005/run73-native-openmp-algorithms-derived-2026-11-29.json.gz"
SOURCE = ROOT / "scripts/noema005_run73.c"
RUNNER = ROOT / "scripts/run_noema005_run73.py"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def read_gzip_json(path):
    return json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))

class Noema005Run73Tests(unittest.TestCase):
    def test_frozen_hashes_and_derived_reproduction(self):
        m = read_json(MANIFEST)
        raw_bytes = gzip.decompress(RAW.read_bytes())
        derived_bytes = gzip.decompress(DERIVED.read_bytes())
        self.assertEqual(hashlib.sha256(RAW.read_bytes()).hexdigest(), m["raw_sha256"])
        self.assertEqual(hashlib.sha256(raw_bytes).hexdigest(), m["raw_uncompressed_sha256"])
        self.assertEqual(hashlib.sha256(DERIVED.read_bytes()).hexdigest(), m["derived_sha256"])
        self.assertEqual(hashlib.sha256(derived_bytes).hexdigest(), m["derived_uncompressed_sha256"])
        self.assertEqual(hashlib.sha256(SOURCE.read_bytes()).hexdigest(), m["source_sha256"])
        self.assertEqual(hashlib.sha256(RUNNER.read_bytes()).hexdigest(), m["runner_sha256"])
        raw = json.loads(raw_bytes.decode("utf-8"))
        derived = json.loads(derived_bytes.decode("utf-8"))
        canonical = (json.dumps(raw, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
        self.assertEqual(hashlib.sha256(canonical).hexdigest(), m["raw_uncompressed_sha256"])
        self.assertEqual(derived["method_accuracy"]["neumaier"]["exact_result_repetitions"], 160)

    def test_exact_reference_is_analytically_valid_for_binary64_inputs(self):
        raw = read_gzip_json(RAW)
        n = raw["input_spec"]["n_binary64_values"]
        q = n // 4
        large, one = Fraction.from_float(1.0e16), Fraction.from_float(1.0)
        self.assertEqual(large + one - large + one, 2)
        self.assertEqual(q * large + q * one - q * large + q * one, n // 2)
        self.assertEqual(raw["input_spec"]["analytic_exact_sum"], n // 2)

    def test_dimensions_and_actual_openmp_team_sizes(self):
        raw = read_gzip_json(RAW)
        self.assertEqual(len(raw["runs"]), 40)
        self.assertEqual(sum(len(r["samples_wall_ns"]) for r in raw["runs"]), 800)
        for r in raw["runs"]:
            self.assertEqual(r["requested_threads"], r["actual_threads"])
            self.assertEqual(len(r["sample_results"]), 20)

    def test_accuracy_summary(self):
        d = read_gzip_json(DERIVED)
        self.assertEqual({k: v["exact_result_repetitions"] for k, v in d["method_accuracy"].items()},
                         {"naive": 0, "kahan": 40, "neumaier": 160, "long_double": 120, "pairwise": 0})
        self.assertTrue(d["findings"]["neumaier_exact_in_every_configuration"])

    def test_json_schemas(self):
        pairs = [
            (read_gzip_json(RAW), "data/noema-005/run73-native-openmp-algorithms-raw.schema.json"),
            (read_json(MANIFEST), "data/noema-005/run73-native-openmp-algorithms-manifest.schema.json"),
            (read_gzip_json(DERIVED), "data/noema-005/run73-native-openmp-algorithms-derived.schema.json"),
        ]
        for doc, path in pairs:
            schema = read_json(ROOT / path)
            Draft202012Validator.check_schema(schema)
            Draft202012Validator(schema, format_checker=FormatChecker()).validate(doc)

    def test_frozen_reproduction_cli(self):
        subprocess.run([sys.executable, str(RUNNER), "--check"], cwd=ROOT, check=True, capture_output=True, text=True)

if __name__ == "__main__":
    unittest.main()
