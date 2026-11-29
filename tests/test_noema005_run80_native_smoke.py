from __future__ import annotations

import array
import csv
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts" / "noema005" / "run80_openmp.c"


class Run80NativeOpenMPSmokeTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("gcc"), "GCC is required for the native OpenMP smoke test")
    def test_native_openmp_source_compiles_and_runs(self):
        with tempfile.TemporaryDirectory(prefix="noema-run80-smoke-") as temp_dir:
            temp = Path(temp_dir)
            binary = temp / "run80-smoke"
            data = temp / "input.bin"
            groups = 4096
            values = array.array("d", [1.0e16, 1.0, -1.0e16] * groups)
            with data.open("wb") as output:
                values.tofile(output)
            subprocess.run(
                [
                    "gcc", "-O2", "-fopenmp", "-std=c11", "-fno-fast-math",
                    "-ffp-contract=off", str(SOURCE), "-o", str(binary),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            for requested in (1, 2, 4):
                result = subprocess.run(
                    [str(binary), str(data), str(groups), str(requested), "1"],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                rows = list(csv.DictReader(result.stdout.splitlines()))
                measured = [row for row in rows if row["repetition"] == "1"]
                neumaier = [row for row in measured if row["algorithm"] == "neumaier_state"]
                self.assertEqual(len(measured), 3)
                self.assertEqual(len(neumaier), 1)
                self.assertEqual(neumaier[0]["exact_match"], "1")
                self.assertGreaterEqual(int(neumaier[0]["actual_workers"]), 1)
                self.assertLessEqual(int(neumaier[0]["actual_workers"]), requested)


if __name__ == "__main__":
    unittest.main()
