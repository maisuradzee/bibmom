#!/usr/bin/env python3
"""Compile and run the NOEMA-005 memory-backed OpenMP reduction."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import platform
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from noema_core.linux_cpu_capacity import inspect_linux_cpu_capacity
SOURCE = ROOT / "scripts" / "noema005_memory_bandwidth_benchmark.c"
CACHE_ROOT = Path("/sys/devices/system/cpu")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def optional_text(path: str | Path) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def discover_cache_hierarchy(root: Path = CACHE_ROOT) -> list[dict[str, Any]]:
    """Enumerate CPU cache views and deduplicate only by explicit shared_cpu_list."""
    grouped: dict[tuple[Any, ...], dict[str, Any]] = {}
    if not root.is_dir():
        return []
    for cpu_cache_root in sorted(root.glob("cpu[0-9]*/cache")):
        cpu_name = cpu_cache_root.parent.name
        for index_path in sorted(cpu_cache_root.glob("index*")):
            if not index_path.is_dir():
                continue
            level_text = optional_text(index_path / "level")
            cache_type = optional_text(index_path / "type")
            size = optional_text(index_path / "size")
            if level_text is None or cache_type is None or size is None:
                continue
            try:
                level = int(level_text)
            except ValueError:
                continue
            shared_cpu_list = optional_text(index_path / "shared_cpu_list")
            cache_id = optional_text(index_path / "id")
            # Without an explicit sharing set, do not assume two CPU views are
            # the same physical cache instance.
            identity: tuple[Any, ...] = (level, cache_type.lower(), size, cache_id, shared_cpu_list)
            if shared_cpu_list is None:
                identity += (cpu_name, index_path.name)
            view = {"cpu": cpu_name, "index": index_path.name}
            if identity in grouped:
                grouped[identity]["cpu_views"].append(view)
            else:
                grouped[identity] = {
                    "level": level,
                    "type": cache_type,
                    "size": size,
                    "cache_id": cache_id,
                    "shared_cpu_list": shared_cpu_list,
                    "cpu_views": [view],
                }
    return list(grouped.values())


def sanitize_cache_entry(entry: dict[str, Any]) -> dict[str, Any]:
    """Keep cache capacity context while removing raw CPU identifiers and topology lists."""
    views = entry.get("cpu_views", [])
    return {
        "level": entry.get("level"),
        "type": entry.get("type"),
        "size": entry.get("size"),
        "view_count": len(views) if isinstance(views, list) else 0,
    }


def sanitize_cache_hierarchy(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [sanitize_cache_entry(entry) for entry in entries]


def sanitize_l3_cache(entry: dict[str, Any]) -> dict[str, Any]:
    status = entry.get("status")
    if status == "single_instance":
        return {"status": status, **sanitize_cache_entry(entry)}
    if status == "multiple_instances":
        return {
            "status": status,
            "level": entry.get("level"),
            "type": entry.get("type"),
            "entries": [sanitize_cache_entry(item) for item in entry.get("entries", [])],
        }
    return {"status": "not_found", "entries": [sanitize_cache_entry(item) for item in entry.get("entries", [])]}

def select_l3_cache(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Return one unambiguous L3 Unified cache, or preserve ambiguity explicitly."""
    candidates = [
        entry for entry in entries
        if entry.get("level") == 3 and str(entry.get("type", "")).lower() == "unified"
    ]
    if len(candidates) == 1:
        return {"status": "single_instance", **candidates[0]}
    if len(candidates) > 1:
        return {"status": "multiple_instances", "level": 3, "type": "Unified", "entries": candidates}
    return {"status": "not_found", "entries": entries}


def run(repeat_count: int) -> dict:
    compiler_name = os.environ.get("CC", "gcc")
    compiler = shutil.which(compiler_name)
    if compiler is None:
        raise RuntimeError(f"compiler not found: {compiler_name}")
    version = subprocess.run(
        [compiler, "--version"], check=True, capture_output=True, text=True
    ).stdout.splitlines()[0]
    flags = ["-std=c11", "-O2", "-fopenmp", "-Wall", "-Wextra", "-Werror"]
    with tempfile.TemporaryDirectory(prefix="noema005-memory-build-") as directory:
        binary = Path(directory) / "noema005-memory"
        compile_result = subprocess.run(
            [compiler, *flags, str(SOURCE), "-lm", "-o", str(binary)],
            capture_output=True,
            text=True,
        )
        if compile_result.returncode:
            raise RuntimeError(
                f"compiler failed ({compile_result.returncode}):\n"
                f"{compile_result.stderr}\n{compile_result.stdout}"
            )
        completed = subprocess.run(
            [str(binary), str(repeat_count)], check=True, capture_output=True, text=True
        )

    raw_cache_hierarchy = discover_cache_hierarchy()
    raw_reported_l3 = select_l3_cache(raw_cache_hierarchy)
    l3_size = raw_reported_l3.get("size") if raw_reported_l3["status"] == "single_instance" else None
    cache_hierarchy = sanitize_cache_hierarchy(raw_cache_hierarchy)
    reported_l3 = sanitize_l3_cache(raw_reported_l3)
    report = json.loads(completed.stdout)
    report["provenance"] = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_path": "scripts/noema005_memory_bandwidth_benchmark.c",
        "source_sha256": sha256(SOURCE),
        "runner_path": "scripts/run_noema005_memory_bandwidth_benchmark.py",
        "runner_sha256": sha256(Path(__file__).resolve()),
        "compiler_path": compiler,
        "compiler_version": version,
        "compile_flags": flags,
        "compile_command": shlex.join([
            Path(compiler).name, *flags, "scripts/noema005_memory_bandwidth_benchmark.c",
            "-lm", "-o", "<temporary-binary>",
        ]),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "cpu_capacity": inspect_linux_cpu_capacity(),
        "l3_cache_size": l3_size,
        "cache_hierarchy": cache_hierarchy,
        "reported_l3_cache": reported_l3,
        "github_run_id": os.environ.get("GITHUB_RUN_ID"),
        "github_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "github_sha": os.environ.get("GITHUB_SHA"),
        "tested_head_sha": os.environ.get("NOEMA_TESTED_HEAD_SHA") or os.environ.get("GITHUB_SHA"),
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat-count", type=int, default=4194304)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.repeat_count < 8 or args.repeat_count % 8:
        parser.error("repeat-count must be at least 8 and divisible by 8")
    report = run(args.repeat_count)
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
