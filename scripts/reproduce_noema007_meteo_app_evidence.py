#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from noema_core.nea_meteo_app_evidence import derive_assessment
SNAPSHOT = ROOT / "data/noema-007/nea-meteo-app-platform-evidence-2026-11-30.json"


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce the NEA meteo.gov.ge app evidence assessment.")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    actual = derive_assessment(snapshot)
    if args.check and actual != snapshot["derived"]:
        raise SystemExit("NEA meteo.gov.ge derived assessment differs from frozen snapshot")
    print(json.dumps(actual, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
