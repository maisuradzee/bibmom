"""Privacy-safe Linux CPU-capacity diagnostics for reproducible benchmarks.

The returned capacity is a conservative metadata upper bound, not a promise of
instantaneous CPU availability. No CPU IDs, cgroup paths or mountinfo are emitted.
"""
from __future__ import annotations

import os
import re
from pathlib import Path, PurePosixPath
from typing import Callable, Iterable

_MOUNT_ESCAPE = re.compile(r"\\(040|011|012|134)")
_ESCAPE_VALUES = {"040": " ", "011": "\t", "012": "\n", "134": "\\"}


def _unescape_mount_field(value: str) -> str:
    return _MOUNT_ESCAPE.sub(lambda match: _ESCAPE_VALUES[match.group(1)], value)


def _absolute_posix_path(value: str, field: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{field} must be an absolute path without traversal")
    return path


def parse_cpu_list(value: str) -> frozenset[int]:
    """Parse Linux CPU-list syntax such as '0-3,5,7-8' without silent overlap."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("CPU list must be non-empty")
    cpus: set[int] = set()
    for token in value.strip().split(","):
        token = token.strip()
        if not token:
            raise ValueError("CPU list contains an empty item")
        if "-" in token:
            if token.count("-") != 1:
                raise ValueError("CPU range is malformed")
            first, last = token.split("-", 1)
            if not first.isdecimal() or not last.isdecimal():
                raise ValueError("CPU range endpoints must be decimal integers")
            start, end = int(first), int(last)
            if start > end:
                raise ValueError("CPU range start exceeds end")
        else:
            if not token.isdecimal():
                raise ValueError("CPU identifier must be a decimal integer")
            start = end = int(token)
        if end > 1_000_000:
            raise ValueError("CPU identifier exceeds the supported safety bound")
        for cpu in range(start, end + 1):
            if cpu in cpus:
                raise ValueError("CPU list contains duplicate or overlapping identifiers")
            cpus.add(cpu)
    return frozenset(cpus)


def parse_cpu_max(value: str) -> float | None:
    """Return quota/period in CPU-equivalents; None means the cgroup is unlimited."""
    fields = value.split()
    if len(fields) != 2 or not fields[1].isdecimal():
        raise ValueError("cpu.max must contain quota-or-max and a decimal period")
    period = int(fields[1])
    if period <= 0:
        raise ValueError("cpu.max period must be positive")
    if fields[0] == "max":
        return None
    if not fields[0].isdecimal():
        raise ValueError("cpu.max quota must be max or a non-negative integer")
    return int(fields[0]) / period


def parse_cgroup_v2_membership(value: str) -> str | None:
    """Return the unified cgroup path, or None when no v2 membership is present."""
    found: list[str] = []
    for line in value.splitlines():
        fields = line.split(":", 2)
        if len(fields) != 3 or fields[0] != "0" or fields[1] != "":
            continue
        path = fields[2]
        if path.endswith(" (deleted)"):
            raise ValueError("the process cgroup has been deleted")
        found.append(str(_absolute_posix_path(path, "cgroup membership")))
    if len(set(found)) > 1:
        raise ValueError("multiple conflicting unified cgroup memberships")
    return found[0] if found else None


def parse_cgroup2_mounts(value: str) -> list[tuple[str, str]]:
    """Return (mount-root, mount-point) pairs for cgroup v2 mounts."""
    mounts: list[tuple[str, str]] = []
    for line in value.splitlines():
        if " - " not in line:
            continue
        left, right = line.split(" - ", 1)
        left_fields = left.split()
        right_fields = right.split()
        if len(left_fields) < 5 or not right_fields or right_fields[0] != "cgroup2":
            continue
        root = str(_absolute_posix_path(_unescape_mount_field(left_fields[3]), "mount root"))
        mountpoint = str(_absolute_posix_path(_unescape_mount_field(left_fields[4]), "mount point"))
        mounts.append((root, mountpoint))
    return mounts


def resolve_cgroup2_path(membership: str, mounts: Iterable[tuple[str, str]]) -> tuple[Path, Path, str] | None:
    """Map a proc membership path to the longest matching visible cgroup2 mount root."""
    member = _absolute_posix_path(membership, "cgroup membership")
    candidates: list[tuple[int, Path, Path, str]] = []
    for root_text, mount_text in mounts:
        root = _absolute_posix_path(root_text, "mount root")
        mountpoint = Path(str(_absolute_posix_path(mount_text, "mount point")))
        root_text_normal = str(root)
        member_text = str(member)
        if root_text_normal == "/":
            relative = member_text.lstrip("/")
        elif member_text == root_text_normal:
            relative = ""
        elif member_text.startswith(root_text_normal.rstrip("/") + "/"):
            relative = member_text[len(root_text_normal.rstrip("/")) + 1 :]
        else:
            continue
        candidates.append((len(root_text_normal), mountpoint / relative, mountpoint, root_text_normal))
    if not candidates:
        return None
    best_length = max(item[0] for item in candidates)
    best = [item for item in candidates if item[0] == best_length]
    if len({(str(item[1]), str(item[2]), item[3]) for item in best}) != 1:
        return None
    _, cgroup_path, mountpoint, selected_root = best[0]
    try:
        cgroup_path.relative_to(mountpoint)
    except ValueError:
        return None
    return cgroup_path, mountpoint, selected_root


def collect_linux_cpu_capacity(
    proc_cgroup_text: str,
    mountinfo_text: str,
    affinity_cpus: Iterable[int] | None,
    read_text: Callable[[Path], str | None],
) -> dict:
    """Collect counts and quota bounds from synthetic or live proc/cgroup inputs."""
    affinity: frozenset[int] | None
    try:
        affinity = frozenset(int(cpu) for cpu in affinity_cpus) if affinity_cpus is not None else None
        if affinity is not None and any(cpu < 0 for cpu in affinity):
            raise ValueError("affinity CPU identifiers must be non-negative")
    except (TypeError, ValueError):
        affinity = None

    membership: str | None = None
    mounts: list[tuple[str, str]] = []
    parse_error = False
    try:
        membership = parse_cgroup_v2_membership(proc_cgroup_text)
        mounts = parse_cgroup2_mounts(mountinfo_text)
    except ValueError:
        parse_error = True

    resolved = resolve_cgroup2_path(membership, mounts) if membership and mounts else None
    quota_limits: list[float] = []
    cpuset_sets: list[frozenset[int]] = []
    cgroup_status = "not_found"
    if resolved is not None:
        cgroup_path, mountpoint, _selected_root = resolved
        cgroup_status = "available"
        current = cgroup_path
        while True:
            raw_quota = read_text(current / "cpu.max")
            if raw_quota is not None:
                try:
                    quota = parse_cpu_max(raw_quota)
                    if quota is not None:
                        quota_limits.append(quota)
                except ValueError:
                    parse_error = True
            raw_cpuset = read_text(current / "cpuset.cpus.effective")
            if raw_cpuset is not None:
                if not raw_cpuset.strip():
                    parse_error = True
                else:
                    try:
                        cpuset_sets.append(parse_cpu_list(raw_cpuset))
                    except ValueError:
                        parse_error = True
            if current == mountpoint:
                break
            parent = current.parent
            if parent == current:
                parse_error = True
                break
            try:
                parent.relative_to(mountpoint)
            except ValueError:
                parse_error = True
                break
            current = parent
    elif not mounts:
        cgroup_status = "cgroup_v2_mount_not_found"
    elif membership is None:
        cgroup_status = "unified_membership_not_found"
    else:
        cgroup_status = "membership_outside_visible_mount"

    cpuset_effective: frozenset[int] | None = None
    if cpuset_sets:
        effective = set(cpuset_sets[0])
        for cpu_set in cpuset_sets[1:]:
            effective.intersection_update(cpu_set)
        cpuset_effective = frozenset(effective)

    if affinity is not None and cpuset_effective is not None:
        launcher_intersection = affinity.intersection(cpuset_effective)
    else:
        launcher_intersection = None

    quota_bound = min(quota_limits) if quota_limits else None
    cpuset_count = len(cpuset_effective) if cpuset_effective is not None else None
    cgroup_capacity_candidates = [x for x in (cpuset_count, quota_bound) if x is not None]
    cgroup_capacity = min(cgroup_capacity_candidates) if cgroup_capacity_candidates else None
    status = "available" if cgroup_capacity is not None else "partial"
    if parse_error:
        status = "partial"

    return {
        "status": status,
        "cgroup_v2_status": cgroup_status,
        "launcher_thread_affinity_cpu_count": len(affinity) if affinity is not None else None,
        "cpuset_effective_cpu_count": cpuset_count,
        "launcher_thread_cpuset_intersection_count": len(launcher_intersection) if launcher_intersection is not None else None,
        "finite_cpu_quota_ancestor_count": len(quota_limits),
        "quota_core_equivalent_upper_bound": quota_bound,
        "visible_cgroup_cpu_capacity_upper_bound": cgroup_capacity,
        "outer_ancestors_may_be_hidden": True,
        "capacity_basis": "minimum of effective cpuset count and all visible finite cgroup-v2 ancestor cpu.max quota ratios; visible-mount diagnostic upper bound only. Main-thread affinity is reported separately and is not assumed to describe OpenMP workers.",
        "parse_warning": parse_error,
        "privacy": {
            "cpu_ids_included": False,
            "cgroup_paths_included": False,
            "mountinfo_included": False,
        },
    }


def inspect_linux_cpu_capacity() -> dict:
    """Read the current process limits without exposing exact host paths or CPU IDs."""
    def safe_read(path: Path) -> str | None:
        try:
            return path.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            return None

    try:
        proc_cgroup = Path("/proc/self/cgroup").read_text(encoding="utf-8")
        mountinfo = Path("/proc/self/mountinfo").read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        proc_cgroup = ""
        mountinfo = ""

    affinity = None
    affinity_provider = getattr(os, "sched_getaffinity", None)
    if affinity_provider is not None:
        try:
            affinity = affinity_provider(0)
        except OSError:
            affinity = None

    return collect_linux_cpu_capacity(proc_cgroup, mountinfo, affinity, safe_read)
