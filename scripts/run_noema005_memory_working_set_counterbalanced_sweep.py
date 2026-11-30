#!/usr/bin/env python3
"""Run the preregistered four-size sweep with the frozen counterbalanced native C runner."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.reproduce_noema005_measurement_order import (
    DATA as DEFAULT_ORDER_PROTOCOL,
    SCHEMA as DEFAULT_ORDER_SCHEMA,
    generate_schedule,
    reproduce as reproduce_order,
)
from scripts.run_noema005_memory_bandwidth_counterbalanced import run as run_counterbalanced
from scripts.validate_noema005_memory_bandwidth_report import validate_report
from scripts.validate_noema005_memory_working_set_sweep import (
    build_sweep,
    sha256_bytes,
    validate_protocol,
    validate_sweep,
)
from scripts.validate_noema005_memory_working_set_counterbalanced_sweep import validate_counterbalanced_report

DEFAULT_PROTOCOL = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-protocol-r2-2026-11-30.json"
PROTOCOL_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-protocol-r2-2026-11-30.schema.json"
RESULT_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-result.schema.json"


def run_sweep(
    protocol_path: Path,
    head_sha: str,
    order_protocol_path: Path = DEFAULT_ORDER_PROTOCOL,
    order_schema_path: Path = DEFAULT_ORDER_SCHEMA,
) -> dict:
    protocol_bytes = protocol_path.read_bytes()
    protocol = json.loads(protocol_bytes)
    protocol_schema = json.loads(PROTOCOL_SCHEMA.read_text(encoding="utf-8"))
    result_schema = json.loads(RESULT_SCHEMA.read_text(encoding="utf-8"))
    validate_protocol(protocol, protocol_schema)
    if not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise ValueError("NOEMA_TESTED_HEAD_SHA must be the exact 40-character lowercase commit SHA")

    order_bytes = order_protocol_path.read_bytes()
    order_summary = reproduce_order(order_protocol_path, order_schema_path)
    order_protocol = json.loads(order_bytes)
    schedule = generate_schedule(order_protocol["seed"])
    order_protocol_sha256 = hashlib.sha256(order_bytes).hexdigest()
    schedule_sha256 = order_summary["schedule_sha256"]

    reports = []
    for specification in protocol["working_sets"]:
        report = run_counterbalanced(
            specification["repeat_count"],
            head_sha,
            order_protocol_path,
            order_schema_path,
            purpose="working_set_sweep",
        )
        validate_report(report)
        validate_counterbalanced_report(report, schedule, schedule_sha256, order_protocol_sha256, require_process_cpu_window=protocol.get("protocol_revision", 1) >= 2)
        reports.append(report)

    protocol_digest = sha256_bytes(protocol_bytes)
    sweep = build_sweep(protocol, reports, protocol_digest)
    validate_sweep(sweep, protocol, result_schema, protocol_digest)
    return sweep


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=DEFAULT_PROTOCOL)
    parser.add_argument("--tested-head-sha", default=os.environ.get("NOEMA_TESTED_HEAD_SHA"))
    parser.add_argument("--order-protocol", type=Path, default=DEFAULT_ORDER_PROTOCOL)
    parser.add_argument("--order-schema", type=Path, default=DEFAULT_ORDER_SCHEMA)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.tested_head_sha:
        parser.error("provide --tested-head-sha or NOEMA_TESTED_HEAD_SHA")
    sweep = run_sweep(args.protocol, args.tested_head_sha, args.order_protocol, args.order_schema)
    rendered = json.dumps(sweep, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
