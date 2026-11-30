#!/usr/bin/env python3
"""Validate the public-source access boundary for Decree 447's annex DOCX."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/aquasignal/decree447-annex-access-2026-11-30.json"
SCHEMA = ROOT / "data/aquasignal/decree447-annex-access-2026-11-30.schema.json"


def reproduce(data_path: Path = DATA, schema_path: Path = SCHEMA) -> dict[str, Any]:
    record = json.loads(data_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)

    attachment = record["source_page"]["attachment"]
    attempt = record["retrieval_attempt"]
    interpretation = record["interpretation"]
    if attachment["declared_size_bytes"] != 46049:
        raise ValueError("source-page listed attachment size changed")
    if attempt["bytes_retrieved"] or attempt["payload_sha256"] is not None or attempt["text_extracted"]:
        raise ValueError("unretrieved attachment must not acquire payload/hash/extraction claims")
    if interpretation["annex_content_verified"] or interpretation["annex_specific_frequencies_usable"]:
        raise ValueError("uninspected annex content cannot support operational frequency claims")
    return {
        "study_id": record["study_id"],
        "attachment_listed": attachment["listed"],
        "declared_size_bytes": attachment["declared_size_bytes"],
        "bytes_retrieved": attempt["bytes_retrieved"],
        "payload_sha256": attempt["payload_sha256"],
        "annex_content_verified": interpretation["annex_content_verified"],
        "annex_specific_frequencies_usable": interpretation["annex_specific_frequencies_usable"],
        "evidence_status": interpretation["evidence_status"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--schema", type=Path, default=SCHEMA)
    args = parser.parse_args()
    print(json.dumps(reproduce(args.data, args.schema), ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
