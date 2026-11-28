#!/usr/bin/env python3
"""Reproduce the frozen synthetic NOEMA-007 warning-timing fixture."""
from __future__ import annotations

import json
from pathlib import Path

from noema_core.warning_timing import compute_warning_timing_metrics

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "data/noema-007/warning-timing-synthetic.json"


def main() -> None:
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    actual = compute_warning_timing_metrics(payload["record"])
    if actual != payload["expected"]:
        raise SystemExit("NOEMA-007 warning timing reproduction mismatch")
    print("NOEMA-007 warning timing synthetic fixture reproduced exactly")


if __name__ == "__main__":
    main()
