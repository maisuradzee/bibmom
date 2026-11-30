#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from noema_core.noema005_native_range_bound import derive_range_bound, verify_source_binding

SNAPSHOT = ROOT / "data/noema-005/native-accumulator-range-proof-2026-11-30.json"
SOURCE = ROOT / "scripts/noema005_native_accumulator_benchmark.c"


def main() -> int:
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    source_binding = verify_source_binding(snapshot, SOURCE)
    actual = derive_range_bound(snapshot)
    if actual != snapshot["derived"]:
        raise SystemExit("NOEMA-005 native accumulator range proof differs from frozen result")
    print(json.dumps({
        "source_binding": source_binding,
        "derived": actual,
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
