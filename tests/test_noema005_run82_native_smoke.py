from __future__ import annotations
import csv, os, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/noema005/run82_openmp.c"

class Run82NativeSmokeTests(unittest.TestCase):
    def test_native_openmp_methods_and_worker_counts(self):
        gcc = shutil.which("gcc")
        if gcc is None:
            self.skipTest("GCC is required for the native OpenMP smoke test")
        with tempfile.TemporaryDirectory(prefix="noema005-run82-smoke-") as tmp:
            binary = Path(tmp) / "run82"
            subprocess.run([gcc, "-std=c11", "-O2", "-fopenmp", "-fno-fast-math", "-ffp-contract=off", "-Wall", "-Wextra", "-Werror", str(SOURCE), "-lm", "-o", str(binary)], check=True, capture_output=True, text=True)
            environment = os.environ.copy()
            environment.update({"OMP_DYNAMIC":"FALSE", "OMP_PROC_BIND":"close", "OMP_PLACES":"cores"})
            completed = subprocess.run([str(binary), "1048576", "1"], check=True, capture_output=True, text=True, env=environment)
            rows = list(csv.DictReader(completed.stdout.splitlines()))
            measured = [row for row in rows if int(row["rep"]) == 1]
            expected = 524288.0
            self.assertEqual(len(measured), 12)
            for algorithm in ("naive", "kahan"):
                self.assertTrue(all(float(row["result"]) != expected for row in measured if row["algorithm"] == algorithm))
            for algorithm in ("neumaier_serial", "neumaier_tree"):
                self.assertTrue(all(float(row["result"]) == expected for row in measured if row["algorithm"] == algorithm))
            self.assertEqual(sorted({int(row["actual_team"]) for row in measured}), [1,2,4])

if __name__ == "__main__":
    unittest.main()
