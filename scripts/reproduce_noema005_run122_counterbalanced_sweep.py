#!/usr/bin/env python3
"""Reproduce the frozen Run122 NOEMA-005 counterbalanced four-size sweep."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import lzma
import sys
import tempfile
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_noema005_memory_working_set_counterbalanced_sweep import validate_counterbalanced_sweep

ARCHIVE = ROOT / "data/noema-005/frozen-results/NOEMA-2026-005-MEMORY-004-run122-2026-11-30.json.xz.b64"
MANIFEST = ROOT / "data/noema-005/frozen-results/NOEMA-2026-005-MEMORY-004-run122-2026-11-30.manifest.json"
MANIFEST_SCHEMA = ROOT / "data/noema-005/frozen-results/NOEMA-2026-005-MEMORY-004-run122-2026-11-30.manifest.schema.json"
PROTOCOL = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-protocol-2026-11-30.json"
PROTOCOL_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-protocol-2026-11-30.schema.json"
RESULT_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-result.schema.json"
EXPECTED_SCHEDULE_SHA256 = "37cb28352c091c63c128ecc0ce41a77ada740dec0a178dfc6e1abd5d0469e5ac"


def load_frozen_report() -> tuple[dict[str, Any], dict[str, Any]]:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    schema = json.loads(MANIFEST_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(manifest)

    encoded = ARCHIVE.read_text(encoding="ascii").strip()
    compressed = base64.b64decode(encoded, validate=True)
    if len(compressed) != manifest["compressed_bytes"]:
        raise ValueError("frozen xz archive byte length mismatch")
    if hashlib.sha256(compressed).hexdigest() != manifest["compressed_sha256"]:
        raise ValueError("frozen xz archive SHA-256 mismatch")

    raw = lzma.decompress(compressed)
    if len(raw) != manifest["raw_json_bytes"]:
        raise ValueError("decompressed JSON byte length mismatch")
    if hashlib.sha256(raw).hexdigest() != manifest["raw_json_sha256"]:
        raise ValueError("decompressed JSON SHA-256 mismatch")
    return json.loads(raw), manifest


def reproduce() -> dict[str, Any]:
    report, manifest = load_frozen_report()
    with tempfile.TemporaryDirectory(prefix="noema005-run122-") as directory:
        report_path = Path(directory) / "sweep.json"
        report_path.write_bytes(json.dumps(report, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        summary = validate_counterbalanced_sweep(
            report_path,
            PROTOCOL,
            PROTOCOL_SCHEMA,
            RESULT_SCHEMA,
        )

    if summary["tested_head_sha"] != manifest["tested_head_sha"]:
        raise ValueError("frozen result tested-head SHA mismatch")
    if summary["working_sets"] != 4 or summary["total_measured_runs"] != 300:
        raise ValueError("frozen result working-set or measurement count mismatch")
    if summary["host_context_consistent"] is not True:
        raise ValueError("frozen result host context is not consistent")
    if summary["counterbalanced_schedule_sha256"] != manifest["counterbalanced_schedule_sha256"]:
        raise ValueError("frozen counterbalanced schedule SHA-256 mismatch")
    return {
        **summary,
        "raw_json_sha256": manifest["raw_json_sha256"],
        "compressed_sha256": manifest["compressed_sha256"],
        "workflow_run_id": manifest["workflow_run_id"],
        "workflow_artifact_id": manifest["workflow_artifact_id"],
        "evidence_status": manifest["evidence_status"],
        "result": "PASS: frozen Run122 counterbalanced four-size sweep and all embedded reports reproduced",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(reproduce(), ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
