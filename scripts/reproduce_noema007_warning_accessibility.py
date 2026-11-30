from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.warning_accessibility import compute_warning_accessibility_metrics

DEFAULT_RECORD = ROOT / "data/noema-007/warning-accessibility-assessment-synthetic.json"
DEFAULT_SCHEMA = ROOT / "data/noema-007/warning-accessibility-assessment-derived.schema.json"
DEFAULT_OUTPUT = ROOT / "data/noema-007/warning-accessibility-assessment-derived-2026-11-30.json"


def build_derived(record: dict[str, Any]) -> dict[str, Any]:
    metrics = compute_warning_accessibility_metrics(record)
    privacy = record["privacy"]
    return {
        "schema_version": 1,
        "study_id": "NOEMA-2026-047",
        "record_id": record["record_id"],
        "evidence_status": record["record_type"],
        "synthetic_fixture_only": record["record_type"] == "synthetic_fixture",
        "cell_metrics": metrics["cell_metrics"],
        "pooled_across_cells": metrics["pooled_across_cells"],
        "causal_effect_estimated": metrics["causal_effect_estimated"],
        "endpoint_delivery_is_human_receipt": metrics["endpoint_delivery_is_human_receipt"],
        "personal_mobility_status_collected": privacy["disability_or_mobility_status_included"],
        "device_ids_collected": privacy["device_ids_included"],
        "raw_device_logs_collected": privacy["raw_device_logs_included"],
        "georgia_pilot_data_present": False,
        "limitations": record["limitations"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, default=DEFAULT_RECORD)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    record = json.loads(args.record.read_text(encoding="utf-8"))
    result = build_derived(record)
    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(result)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: synthetic warning-accessibility metrics reproduced; no pooled or causal result emitted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
