from __future__ import annotations

import argparse
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/noema-005/run71-resident-array-manifest-2026-11-29.json"
RAW = ROOT / "data/noema-005/raw/run71-resident-array-raw-2026-11-29.json.gz"
OUTPUT = ROOT / "data/noema-005/run71-resident-array-scaling-derived-2026-11-29.json"
VERIFIER_DIR = ROOT / "scripts"


def derive_scaling(manifest_path: Path = MANIFEST, raw_path: Path = RAW) -> dict[str, Any]:
    import sys
    sys.path.insert(0, str(VERIFIER_DIR))
    from verify_noema005_run71_resident_array import verify_report

    verify_report(raw_path, manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    medians = {
        (row["layout"], row["method"], row["requested_workers"]): row["median_wall_ns"]
        for row in manifest["summary"]
    }
    comparisons = []
    for layout, layout_name in ((0, "interleaved_cancellation"), (1, "grouped_cancellation")):
        for method in ("openmp_naive", "openmp_neumaier_full_state"):
            four = medians[(layout, method, 4)]
            eight = medians[(layout, method, 8)]
            ratio = (Decimal(eight) / Decimal(four)).quantize(
                Decimal("0.000001"), rounding=ROUND_HALF_UP
            )
            comparisons.append({
                "layout": layout_name,
                "method": method,
                "workers_4_median_wall_ns": four,
                "workers_8_median_wall_ns": eight,
                "ratio_8_over_4": float(ratio),
                "direction": "8_worker_lower_median" if ratio < 1 else "8_worker_higher_median",
            })
    directions = {row["direction"] for row in comparisons}
    if len(directions) != 2:
        raise ValueError("expected mixed 8-versus-4 worker median directions")
    return {
        "schema_version": 1,
        "research_id": "NOEMA-2026-032",
        "source": {
            "manifest_path": "data/noema-005/run71-resident-array-manifest-2026-11-29.json",
            "raw_path": "data/noema-005/raw/run71-resident-array-raw-2026-11-29.json.gz",
            "raw_sha256": manifest["raw_sha256"],
            "source_sha256": manifest["source_sha256"],
            "runner_sha256": manifest["runner_sha256"],
            "input_spec_sha256": manifest["input_spec_sha256"],
        },
        "method": "ratio_8_over_4 = median_wall_ns(requested_workers=8) / median_wall_ns(requested_workers=4); rounded to six decimal places with decimal ROUND_HALF_UP",
        "comparisons": comparisons,
        "conclusion": {
            "directions_mixed": True,
            "consistent_8_worker_advantage": False,
            "interpretation": "Two of four descriptive comparisons have a lower eight-worker median and two have a higher eight-worker median. This single KVM host result does not support a general eight-worker advantage or a portable worker-count policy.",
        },
        "limitations": [
            "Derived from the frozen Run 71 manifest; no new benchmark run was performed.",
            "One managed x86-64 KVM host with a four-CPU cgroup quota.",
            "Ten measured repetitions per configuration; no confidence intervals or inferential test.",
            "Only two synthetic cancellation layouts and two OpenMP reduction methods.",
            "No DRAM counters, CPU-frequency controls, NUMA controls or independent-host replication.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce the NOEMA-005 Run 71 8-versus-4 worker scaling analysis")
    parser.add_argument("--check", action="store_true", help="compare the derived output with the frozen JSON")
    args = parser.parse_args()
    result = derive_scaling()
    if args.check:
        frozen = json.loads(OUTPUT.read_text(encoding="utf-8"))
        if result != frozen:
            raise SystemExit("derived scaling result differs from frozen JSON")
        print("Run 71 scaling analysis matches frozen derived JSON")
    else:
        print(json.dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
