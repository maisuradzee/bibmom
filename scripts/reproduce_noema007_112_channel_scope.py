"""Reproduce the frozen NOEMA-2026-077 service-role classification."""
from __future__ import annotations

import json
from pathlib import Path

from noema_core.warning_channel_scope import classify_112_service_for_warning_metrics

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-007/georgia-112-emergency-contact-scope-2026-11-30.json"


def main() -> int:
    record = json.loads(DATA.read_text(encoding="utf-8"))
    result = classify_112_service_for_warning_metrics(record)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
