"""Reproduce the deterministic NOEMA-005 physical-host protocol summary."""
from __future__ import annotations

import json
from pathlib import Path

from noema_core.noema005_benchmark_protocol import (
    validate_physical_host_protocol,
    verify_native_source_binding,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-005/physical-host-benchmark-preregistration-2026-11-30.json"


def main() -> int:
    protocol = json.loads(DATA.read_text(encoding="utf-8"))
    source_bytes = (ROOT / protocol["baseline_source_path"]).read_bytes()
    source_binding = verify_native_source_binding(source_bytes, protocol)
    summary = validate_physical_host_protocol(protocol)
    print(json.dumps({"source_binding": source_binding, "summary": summary},
                     ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
