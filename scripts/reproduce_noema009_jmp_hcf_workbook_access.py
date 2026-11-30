from __future__ import annotations

import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/jmp-hcf-2026-workbook-access-2026-11-30.json"
SCHEMA = ROOT / "data/noema-009/jmp-hcf-2026-workbook-access-2026-11-30.schema.json"


def validate_record() -> dict:
    record = json.loads(DATA.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
    retrieval = record["retrieval"]
    if retrieval["raw_bytes_retrieved"] or retrieval["bytes_received"] != 0:
        raise ValueError("The snapshot must remain metadata-only until the workbook bytes are retrieved.")
    if retrieval["sha256"] is not None or retrieval["workbook_row_count"] is not None:
        raise ValueError("Do not invent a workbook hash or row count.")
    if not record["interpretation"]["REPRODUCED_RESULT"].startswith("Not claimed"):
        raise ValueError("Workbook-derived reproduction is not available.")
    return record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="validate the frozen metadata-only snapshot")
    parser.parse_args()
    record = validate_record()
    print(
        "NOEMA-009 JMP HCF access snapshot valid: "
        f"record={record['record_id']}; "
        f"dataset_license={record['source']['dataset_license']}; "
        "payload_retrieved=false; sha256=none; workbook_reproduction=not_claimed"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
