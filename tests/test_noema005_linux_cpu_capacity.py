from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from noema_core.linux_cpu_capacity import (
    collect_linux_cpu_capacity,
    parse_cpu_list,
    parse_cpu_max,
    parse_cgroup_v2_membership,
    parse_cgroup2_mounts,
    resolve_cgroup2_path,
)


class LinuxCpuCapacityTests(unittest.TestCase):
    def test_cpu_list_counts_ranges_and_rejects_overlap(self):
        self.assertEqual(parse_cpu_list("0-3,5,7-8"), frozenset({0, 1, 2, 3, 5, 7, 8}))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            parse_cpu_list("0-3,3")
        with self.assertRaises(ValueError):
            parse_cpu_list("4-2")
        with self.assertRaises(ValueError):
            parse_cpu_list("0,,2")

    def test_cpu_max_parses_unlimited_and_fractional_quota(self):
        self.assertIsNone(parse_cpu_max("max 100000"))
        self.assertEqual(parse_cpu_max("150000 100000"), 1.5)
        self.assertEqual(parse_cpu_max("0 100000"), 0.0)
        with self.assertRaises(ValueError):
            parse_cpu_max("100000")
        with self.assertRaises(ValueError):
            parse_cpu_max("100000 0")

    def test_unified_membership_is_distinguished_from_v1(self):
        self.assertEqual(parse_cgroup_v2_membership("12:cpu,cpuacct:/legacy\n0::/tenant/job\n"), "/tenant/job")
        self.assertIsNone(parse_cgroup_v2_membership("12:cpu,cpuacct:/legacy\n"))
        with self.assertRaises(ValueError):
            parse_cgroup_v2_membership("0::/tenant/../escape\n")

    def test_mountinfo_unescapes_mountpoint_and_uses_segment_boundary(self):
        mountinfo = "29 23 0:26 /tenant /tmp/cgroup\\040mount rw,nosuid - cgroup2 cgroup rw\n"
        mounts = parse_cgroup2_mounts(mountinfo)
        self.assertEqual(mounts, [("/tenant", "/tmp/cgroup mount")])
        self.assertIsNone(resolve_cgroup2_path("/tenant2/job", mounts))
        resolved = resolve_cgroup2_path("/tenant/job", mounts)
        self.assertEqual(resolved, (Path("/tmp/cgroup mount/job"), Path("/tmp/cgroup mount"), "/tenant"))

    def test_ambiguous_equally_specific_mounts_are_not_guessed(self):
        mounts = [("/tenant", "/mnt/a"), ("/tenant", "/mnt/b")]
        self.assertIsNone(resolve_cgroup2_path("/tenant/job", mounts))

    def test_empty_effective_cpuset_is_a_warning_not_zero_or_unlimited(self):
        with tempfile.TemporaryDirectory() as directory:
            mountpoint = Path(directory) / "cg"
            mountpoint.mkdir()
            (mountpoint / "cpuset.cpus.effective").write_text("", encoding="utf-8")
            def read_text(path: Path):
                try:
                    return path.read_text(encoding="utf-8")
                except OSError:
                    return None
            mountinfo = f"29 23 0:26 / {mountpoint} rw - cgroup2 cgroup rw\\n"
            result = collect_linux_cpu_capacity("0::/job\\n", mountinfo, None, read_text)
            self.assertTrue(result["parse_warning"])
            self.assertEqual(result["status"], "partial")
            self.assertIsNone(result["cpuset_effective_cpu_count"])
            self.assertIsNone(result["visible_cgroup_cpu_capacity_upper_bound"])

    def test_ancestor_quota_and_effective_cpuset_are_combined_without_path_output(self):
        with tempfile.TemporaryDirectory() as directory:
            mountpoint = Path(directory) / "cgroup"
            job = mountpoint / "job"
            job.mkdir(parents=True)
            (mountpoint / "cpu.max").write_text("400000 100000", encoding="utf-8")
            (job / "cpu.max").write_text("max 100000", encoding="utf-8")
            (mountpoint / "cpuset.cpus.effective").write_text("0-3", encoding="utf-8")
            (job / "cpuset.cpus.effective").write_text("0-2", encoding="utf-8")
            def read_text(path: Path):
                try:
                    return path.read_text(encoding="utf-8")
                except OSError:
                    return None
            mountinfo = f"29 23 0:26 /tenant {mountpoint} rw - cgroup2 cgroup rw\n"
            result = collect_linux_cpu_capacity(
                "0::/tenant/job\n", mountinfo, {1, 2, 3}, read_text
            )
            self.assertEqual(result["status"], "available")
            self.assertEqual(result["cgroup_v2_status"], "available")
            self.assertEqual(result["launcher_thread_affinity_cpu_count"], 3)
            self.assertEqual(result["cpuset_effective_cpu_count"], 3)
            self.assertEqual(result["launcher_thread_cpuset_intersection_count"], 2)
            self.assertEqual(result["finite_cpu_quota_ancestor_count"], 1)
            self.assertEqual(result["quota_core_equivalent_upper_bound"], 4.0)
            self.assertEqual(result["visible_cgroup_cpu_capacity_upper_bound"], 3)
            self.assertFalse(result["privacy"]["cpu_ids_included"])
            self.assertFalse(result["privacy"]["cgroup_paths_included"])
            self.assertNotIn(str(mountpoint), str(result))
            self.assertNotIn("1, 2, 3", str(result))

    def test_tight_parent_quota_is_not_hidden_by_unlimited_child(self):
        with tempfile.TemporaryDirectory() as directory:
            mountpoint = Path(directory) / "cg"
            child = mountpoint / "tenant"
            job = child / "job"
            job.mkdir(parents=True)
            (mountpoint / "cpu.max").write_text("400000 100000", encoding="utf-8")
            (child / "cpu.max").write_text("200000 100000", encoding="utf-8")
            (job / "cpu.max").write_text("max 100000", encoding="utf-8")
            (job / "cpuset.cpus.effective").write_text("0-7", encoding="utf-8")
            def read_text(path: Path):
                try:
                    return path.read_text(encoding="utf-8")
                except OSError:
                    return None
            mountinfo = f"29 23 0:26 / {mountpoint} rw - cgroup2 cgroup rw\n"
            result = collect_linux_cpu_capacity(
                "0::/tenant/job\n", mountinfo, set(range(8)), read_text
            )
            self.assertEqual(result["finite_cpu_quota_ancestor_count"], 2)
            self.assertEqual(result["quota_core_equivalent_upper_bound"], 2.0)
            self.assertEqual(result["visible_cgroup_cpu_capacity_upper_bound"], 2.0)

    def test_affinity_only_does_not_claim_cgroup_capacity(self):
        result = collect_linux_cpu_capacity("", "", {2, 4, 6}, lambda _path: None)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["cgroup_v2_status"], "cgroup_v2_mount_not_found")
        self.assertEqual(result["visible_cgroup_cpu_capacity_upper_bound"], None)
        self.assertEqual(result["launcher_thread_affinity_cpu_count"], 3)
        self.assertEqual(result["finite_cpu_quota_ancestor_count"], 0)

    def test_missing_capacity_sources_remain_unknown_not_zero(self):
        result = collect_linux_cpu_capacity("", "", None, lambda _path: None)
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["visible_cgroup_cpu_capacity_upper_bound"])
        self.assertIsNone(result["launcher_thread_affinity_cpu_count"])
        self.assertIsNone(result["cpuset_effective_cpu_count"])


if __name__ == "__main__":
    unittest.main()
