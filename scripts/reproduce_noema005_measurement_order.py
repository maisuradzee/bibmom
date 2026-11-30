#!/usr/bin/env python3
"""Reproduce the frozen counterbalanced case-order schedule for NOEMA-005."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/memory-working-set-order-protocol-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/memory-working-set-order-protocol-2026-11-30.schema.json"
CASE_IDS = [
    "serial_naive@1", "serial_long_double@1", "serial_neumaier@1",
    *[f"openmp_naive_partials@{w}" for w in (1, 2, 4, 8)],
    *[f"openmp_long_double@{w}" for w in (1, 2, 4, 8)],
    *[f"openmp_neumaier_state@{w}" for w in (1, 2, 4, 8)],
]
OFFSETS = [0, 4, 8, 12, 1]
DOMAIN = "NOEMA-005-ORDER-v1"
MASK256 = (1 << 256) - 1


def _randbelow(seed: int, counter: int, upper: int) -> tuple[int, int]:
    """SHA-256 counter-mode rejection sampling; independent of Python PRNG versions."""
    limit = 1 << 256
    cutoff = limit - (limit % upper)
    while True:
        payload = f"{DOMAIN}:{seed}:{counter}".encode("ascii")
        value = int.from_bytes(hashlib.sha256(payload).digest(), "big")
        counter += 1
        if value < cutoff:
            return value % upper, counter


def generate_schedule(seed: int = 20261130) -> dict[str, Any]:
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    base = CASE_IDS[:]
    counter = 0
    for index in range(len(base) - 1, 0, -1):
        swap_index, counter = _randbelow(seed, counter, index + 1)
        base[index], base[swap_index] = base[swap_index], base[index]
    rounds = [
        {"round": number, "offset": offset, "order": base[offset:] + base[:offset]}
        for number, offset in enumerate(OFFSETS, start=1)
    ]
    positions = {case: [] for case in CASE_IDS}
    for item in rounds:
        for position, case in enumerate(item["order"]):
            positions[case].append(position)
    return {
        "base_order": base,
        "round_offsets": OFFSETS[:],
        "rounds": rounds,
        "positions_by_case": positions,
    }


def _schedule_digest(schedule: dict[str, Any]) -> str:
    payload = {
        "base_order": schedule["base_order"],
        "round_offsets": schedule["round_offsets"],
        "rounds": schedule["rounds"],
    }
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def schedule_sha256(schedule: dict[str, Any]) -> str:
    """Return the canonical digest used to pin the complete measured schedule."""
    return _schedule_digest(schedule)


def validate_report_order(report: dict[str, Any], schedule: dict[str, Any], expected_sha256: str) -> None:
    """Require the native report to emit the exact frozen warm-up and round order."""
    metadata = report.get("measurement_order")
    if not isinstance(metadata, dict):
        raise ValueError("native report is missing measurement_order metadata")
    expected_rounds = [
        {"round": item["round"], "offset": item["offset"], "order": item["order"]}
        for item in schedule["rounds"]
    ]
    expected = {
        "mode": "counterbalanced",
        "warmup_order": "reverse_base_order",
        "warmup_case_ids": list(reversed(schedule["base_order"])),
        "base_order": schedule["base_order"],
        "round_offsets": schedule["round_offsets"],
        "rounds": expected_rounds,
        "schedule_sha256": expected_sha256,
    }
    if metadata != expected:
        raise ValueError("native measurement-order trace differs from the frozen schedule")
    if expected_sha256 != _schedule_digest(schedule):
        raise ValueError("expected schedule SHA-256 does not match generated schedule")
    for round_item in metadata["rounds"]:
        if len(round_item["order"]) != len(CASE_IDS) or set(round_item["order"]) != set(CASE_IDS):
            raise ValueError("native round does not contain every case exactly once")


def reproduce(data_path: Path = DATA, schema_path: Path = SCHEMA) -> dict[str, Any]:
    protocol = json.loads(data_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(protocol)
    if protocol["case_ids"] != CASE_IDS:
        raise ValueError("case matrix does not match the native benchmark")
    generated = generate_schedule(protocol["seed"])
    frozen = protocol["randomization"]
    if generated["base_order"] != frozen["base_order"]:
        raise ValueError("base order does not reproduce from the pinned seed")
    if generated["round_offsets"] != frozen["round_offsets"]:
        raise ValueError("round offsets do not match the preregistration")
    digest = _schedule_digest(generated)
    if digest != frozen["schedule_sha256"]:
        raise ValueError("counterbalanced schedule SHA-256 mismatch")
    for item in generated["rounds"]:
        if len(item["order"]) != len(CASE_IDS) or set(item["order"]) != set(CASE_IDS):
            raise ValueError("each measured round must contain every case exactly once")
    if any(len(set(positions)) != len(OFFSETS) for positions in generated["positions_by_case"].values()):
        raise ValueError("each case must occupy a distinct position in every measured round")
    expected_runs = len(CASE_IDS) * len(OFFSETS)
    if protocol["measurement_design"]["measured_runs_per_working_set"] != expected_runs:
        raise ValueError("measured-run count does not match case matrix and rounds")
    return {
        "study_id": protocol["study_id"],
        "experiment_id": protocol["experiment_id"],
        "case_count": len(CASE_IDS),
        "round_count": len(OFFSETS),
        "measured_runs_per_working_set": expected_runs,
        "schedule_sha256": digest,
        "all_cases_once_per_round": True,
        "all_case_positions_distinct": True,
        "native_c_runner_integration": protocol["implementation_status"]["native_c_runner_integration"],
        "benchmark_execution": protocol["implementation_status"]["benchmark_execution"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--schema", type=Path, default=SCHEMA)
    args = parser.parse_args()
    print(json.dumps(reproduce(args.data, args.schema), ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
