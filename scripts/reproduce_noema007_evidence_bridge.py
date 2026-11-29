from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from noema_core.noema007_evidence_bridge import evaluate_bridge
DEFAULT_INPUT = ROOT / "data/noema-007/mhews-wrp-cross-level-bridge.json"


def reproduce(payload: dict) -> dict:
    sources = payload["sources"]
    return evaluate_bridge(sources["mhews"], sources["wrp"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Reproduce the NOEMA-007 cross-level evidence comparability gate")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    result = reproduce(payload)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
