from __future__ import annotations

import unittest

from scripts.reproduce_noema005_run125_counterbalanced_sweep import reproduce


class Noema005Run125AttributionTests(unittest.TestCase):
    def test_frozen_run125_sweep_and_cpu_attribution_reproduce(self):
        result = reproduce()
        self.assertEqual(result["tested_head_sha"], "648e268d51d47e0221c7ed5afc17bf29d8a5f63e")
        self.assertEqual(result["working_sets"], 4)
        self.assertEqual(result["total_measured_runs"], 300)
        self.assertEqual(result["cpu_attribution"]["serial_samples"], 60)
        self.assertEqual(result["cpu_attribution"]["serial_process_to_thread_cpu_ratio_exceedances"], 36)
        self.assertEqual(result["cpu_attribution"]["process_cpu_to_wall_exceedances"], 8)
        self.assertEqual(result["cpu_attribution"]["worker_cpu_sum_to_wall_exceedances"], 0)
        self.assertEqual(result["source_snapshot_status"], "verified")


if __name__ == "__main__":
    unittest.main()
