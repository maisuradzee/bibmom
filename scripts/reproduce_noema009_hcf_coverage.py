from __future__ import annotations

import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-009/jmp-hcf-2026-coverage-2026-11-30.json"
SCHEMA = ROOT / "data/noema-009/jmp-hcf-2026-coverage-2026-11-30.schema.json"


def validate_record() -> dict:
    record = json.loads(DATA.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)

    coverage = record["coverage"]
    if coverage["global_population_covered_pct"]["environmental_cleaning"] is not None:
        raise ValueError("Environmental-cleaning population coverage is not reported by the cited topic page.")
    if len(set(coverage["countries_with_estimates"].values())) != 5:
        raise ValueError("Service-specific country denominators must remain distinct.")
    if not record["interpretation"]["REPRODUCED_RESULT"].startswith("Not claimed"):
        raise ValueError("The XLSX payload was not retrieved; no workbook reproduction is available.")
    return record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="validate the frozen source-coverage transcription")
    parser.parse_args()
    record = validate_record()
    coverage = record["coverage"]
    print(
        "NOEMA-009 JMP HCF coverage snapshot valid: "
        f"record={record['record_id']}; "
        f"country_counts={coverage['countries_with_estimates']}; "
        f"population_coverage_pct={coverage['global_population_covered_pct']}; "
        "xlsx_retrieved=false; workbook_reproduction=not_claimed"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
