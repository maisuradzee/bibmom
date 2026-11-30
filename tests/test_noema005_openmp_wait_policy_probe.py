from __future__ import annotations

import unittest

from scripts.reproduce_noema005_openmp_wait_policy_local import reproduce


class Noema005OpenMPWaitPolicyTests(unittest.TestCase):
    def test_frozen_local_probe_reproduces(self):
        result = reproduce()
        self.assertEqual(result["ACTIVE"]["n"], 10)
        self.assertEqual(result["PASSIVE"]["n"], 10)
        self.assertGreater(result["ACTIVE"]["median_process_wall_ratio"], 3.0)
        self.assertLess(result["PASSIVE"]["median_process_wall_ratio"], 1.02)

    def test_main_thread_clock_remains_near_wall_time(self):
        result = reproduce()
        self.assertAlmostEqual(result["ACTIVE"]["median_main_thread_wall_ratio"], 1.0, delta=0.02)
        self.assertAlmostEqual(result["PASSIVE"]["median_main_thread_wall_ratio"], 1.0, delta=0.02)


