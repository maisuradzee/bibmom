#!/usr/bin/env python3
"""Validate the pinned, metadata-only GLAAS 2024/2025 evidence snapshot."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from noema_core.glaas_readiness import load_and_validate
DEFAULT_SNAPSHOT=ROOT/"data/noema-009/glaas-2025-system-readiness.json"
DEFAULT_SCHEMA=ROOT/"data/noema-009/glaas-2025-system-readiness.schema.json"
def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--snapshot",type=Path,default=DEFAULT_SNAPSHOT)
    parser.add_argument("--schema",type=Path,default=DEFAULT_SCHEMA)
    args=parser.parse_args()
    print(json.dumps(load_and_validate(args.snapshot,args.schema),ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
