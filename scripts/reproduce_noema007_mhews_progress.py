from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data/noema-007/georgia-mhews-progress-reconciliation-2026-11-29.json"


def reproduce(record: dict[str, Any]) -> dict[str, Any]:
    results = []
    for observation in record["station_observations"]:
        category_sum = sum(item["count"] for item in observation["category_counts"])
        if category_sum != observation["reported_count"]:
            raise ValueError(f"station category sum mismatch for {observation['source_id']}")
        planned = observation["planned_count"]
        if planned <= 0:
            raise ValueError("planned station denominator must be positive")
        results.append({
            "source_id": observation["source_id"],
            "category_sum": category_sum,
            "placement_share_percent": round(observation["reported_count"] / planned * 100, 6),
        })
    if len(results) != 2:
        raise ValueError("expected exactly two source-specific station observations")
    return {
        "station_observations": results,
        "count_difference": abs(
            record["station_observations"][1]["reported_count"]
            - record["station_observations"][0]["reported_count"]
        ),
        "interpretation": record["reproduced_arithmetic"]["interpretation"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Reproduce arithmetic in the Georgia MHEWS progress snapshot.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--check", action="store_true", help="compare generated arithmetic with the frozen record")
    args = parser.parse_args()
    record = json.loads(args.input.read_text(encoding="utf-8"))
    result = reproduce(record)
    if args.check and result != record["reproduced_arithmetic"]:
        raise SystemExit("MHEWS progress arithmetic differs from frozen results")
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    if args.check:
        print("MHEWS progress arithmetic matches the frozen source snapshot")


if __name__ == "__main__":
    main()
