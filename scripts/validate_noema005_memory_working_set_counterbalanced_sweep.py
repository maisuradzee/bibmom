#!/usr/bin/env python3
"""Validate the exact-head counterbalanced NOEMA-005 four-size working-set sweep."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.reproduce_noema005_measurement_order import (
    DATA as DEFAULT_ORDER_PROTOCOL,
    SCHEMA as DEFAULT_ORDER_SCHEMA,
    generate_schedule,
    reproduce as reproduce_order,
    validate_report_order,
)
from scripts.validate_noema005_memory_bandwidth_report import validate_report
from scripts.validate_noema005_memory_working_set_sweep import (
    read_sweep_report,
    sha256_bytes,
    validate_protocol,
    validate_sweep,
)

RUNNER_EXPERIMENT_ID = "NOEMA-2026-005-MEMORY-003"
SWEEP_EXPERIMENT_ID = "NOEMA-2026-005-MEMORY-004"


def validate_counterbalanced_report(
    report: dict[str, Any],
    schedule: dict[str, Any],
    schedule_sha256: str,
    order_protocol_sha256: str,
    require_process_cpu_window: bool = False,
) -> None:
    if report.get("experiment_id") != RUNNER_EXPERIMENT_ID:
        raise ValueError("embedded report must identify the versioned MEMORY-003 native runner")
    provenance = report.get("provenance", {})
    expected = {
        "benchmark_purpose": "working_set_sweep",
        "benchmark_role": "counterbalanced_working_set_measurement",
        "execution_mode": "hosted_single_runner_working_set_sweep",
        "order_protocol_sha256": order_protocol_sha256,
        "order_schedule_sha256": schedule_sha256,
    }
    for key, value in expected.items():
        if provenance.get(key) != value:
            raise ValueError(f"counterbalanced report provenance mismatch: {key}")
    validate_report_order(report, schedule, schedule_sha256)
    relation = report.get("process_cpu_window_relation")
    if relation is not None and relation != "nested_inside_wall_window":
        raise ValueError("process CPU window is not nested inside wall timing")
    if require_process_cpu_window and (relation != "nested_inside_wall_window" or report.get("process_cpu_clock") != "CLOCK_PROCESS_CPUTIME_ID"):
        raise ValueError("protocol revision 2 requires a nested process CPU clock window")


def validate_counterbalanced_sweep(
    report_path: Path,
    protocol_path: Path,
    protocol_schema_path: Path,
    result_schema_path: Path,
    order_protocol_path: Path = DEFAULT_ORDER_PROTOCOL,
    order_schema_path: Path = DEFAULT_ORDER_SCHEMA,
) -> dict[str, Any]:
    protocol_bytes = protocol_path.read_bytes()
    protocol = json.loads(protocol_bytes)
    protocol_schema = json.loads(protocol_schema_path.read_text(encoding="utf-8"))
    result_schema = json.loads(result_schema_path.read_text(encoding="utf-8"))
    validate_protocol(protocol, protocol_schema)

    order_bytes = order_protocol_path.read_bytes()
    order_summary = reproduce_order(order_protocol_path, order_schema_path)
    order_protocol = json.loads(order_bytes)
    schedule = generate_schedule(order_protocol["seed"])
    order_protocol_sha256 = hashlib.sha256(order_bytes).hexdigest()
    schedule_sha256 = order_summary["schedule_sha256"]

    sweep = read_sweep_report(report_path)
    validate_sweep(sweep, protocol, result_schema, sha256_bytes(protocol_bytes))
    if sweep.get("experiment_id") != SWEEP_EXPERIMENT_ID:
        raise ValueError("outer sweep must identify MEMORY-004")
    for item in sweep["working_sets"]:
        report = item["report"]
        validate_report(report)
        validate_counterbalanced_report(report, schedule, schedule_sha256, order_protocol_sha256, require_process_cpu_window=protocol.get("protocol_revision", 1) >= 2)
    return {
        "experiment_id": SWEEP_EXPERIMENT_ID,
        "working_sets": len(sweep["working_sets"]),
        "cases_per_working_set": 15,
        "measured_runs_per_working_set": 75,
        "total_measured_runs": sum(item["measured_runs"] for item in sweep["working_sets"]),
        "tested_head_sha": sweep["provenance"]["tested_head_sha"],
        "host_context_consistent": sweep["host_context_consistent"],
        "counterbalanced_schedule_sha256": schedule_sha256,
        "order_protocol_sha256": order_protocol_sha256,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--protocol-schema", type=Path, required=True)
    parser.add_argument("--result-schema", type=Path, required=True)
    parser.add_argument("--order-protocol", type=Path, default=DEFAULT_ORDER_PROTOCOL)
    parser.add_argument("--order-schema", type=Path, default=DEFAULT_ORDER_SCHEMA)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    summary = validate_counterbalanced_sweep(
        args.report,
        args.protocol,
        args.protocol_schema,
        args.result_schema,
        args.order_protocol,
        args.order_schema,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    print("PASS: NOEMA-005 counterbalanced four-size working-set sweep validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
