#!/usr/bin/env python3
"""Run the preregistered NOEMA-005 geometric memory working-set sweep."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_noema005_memory_bandwidth_report import validate_report
from scripts.validate_noema005_memory_working_set_sweep import build_sweep, sha256_bytes, validate_protocol, validate_sweep
DEFAULT_PROTOCOL = ROOT / "data/noema-005/memory-working-set-sweep-protocol-2026-11-30.json"
PROTOCOL_SCHEMA = ROOT / "data/noema-005/memory-working-set-sweep-protocol-2026-11-30.schema.json"
RESULT_SCHEMA = ROOT / "data/noema-005/memory-working-set-sweep-result.schema.json"
RUNNER = ROOT / "scripts/run_noema005_memory_bandwidth_benchmark.py"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_sweep(protocol_path: Path, head_sha: str) -> dict:
    protocol_bytes = protocol_path.read_bytes()
    protocol = json.loads(protocol_bytes)
    protocol_schema = json.loads(PROTOCOL_SCHEMA.read_text(encoding="utf-8"))
    result_schema = json.loads(RESULT_SCHEMA.read_text(encoding="utf-8"))
    validate_protocol(protocol, protocol_schema)
    if not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise ValueError("NOEMA_TESTED_HEAD_SHA must be the exact 40-character lowercase commit SHA")

    reports = []
    with tempfile.TemporaryDirectory(prefix="noema005-working-set-") as directory:
        temp_root = Path(directory)
        for specification in protocol["working_sets"]:
            report_path = temp_root / f"{specification['label']}.json"
            environment = os.environ.copy()
            environment["NOEMA_TESTED_HEAD_SHA"] = head_sha
            command = [
                sys.executable, str(RUNNER), "--repeat-count",
                str(specification["repeat_count"]), "--output", str(report_path),
            ]
            completed = subprocess.run(command, check=True, capture_output=True, text=True, env=environment)
            if not report_path.is_file():
                raise RuntimeError(f"benchmark did not create report for {specification['label']}: {completed.stdout} {completed.stderr}")
            report = json.loads(report_path.read_text(encoding="utf-8"))
            validate_report(report)
            reports.append(report)

    protocol_digest = sha256_bytes(protocol_bytes)
    sweep = build_sweep(protocol, reports, protocol_digest)
    validate_sweep(sweep, protocol, result_schema, protocol_digest)
    return sweep


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=DEFAULT_PROTOCOL)
    parser.add_argument("--tested-head-sha", default=os.environ.get("NOEMA_TESTED_HEAD_SHA"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.tested_head_sha:
        parser.error("provide --tested-head-sha or NOEMA_TESTED_HEAD_SHA")
    sweep = run_sweep(args.protocol, args.tested_head_sha)
    rendered = json.dumps(sweep, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
