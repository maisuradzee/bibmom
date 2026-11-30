#!/usr/bin/env python3
"""Reproduce the frozen NOEMA-005 Run118 MEMORY-004 counterbalanced sweep."""
from __future__ import annotations
import argparse, base64, gzip, hashlib, json, tempfile
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-run118-2026-11-30.manifest.json"
MANIFEST_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-run118-2026-11-30.manifest.schema.json"
PAYLOAD = ROOT / "data/noema-005/raw/memory-working-set-counterbalanced-sweep-run118-2026-11-30.json.gz.b64"
PROTOCOL = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-protocol-2026-11-30.json"
PROTOCOL_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-protocol-2026-11-30.schema.json"
RESULT_SCHEMA = ROOT / "data/noema-005/memory-working-set-counterbalanced-sweep-result.schema.json"
ORDER_PROTOCOL = ROOT / "data/noema-005/memory-working-set-order-protocol-2026-11-30.json"
ORDER_SCHEMA = ROOT / "data/noema-005/memory-working-set-order-protocol-2026-11-30.schema.json"

def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()

def decode_payload(encoded: str, manifest: dict[str, Any]) -> bytes:
    compressed = base64.b64decode(encoded.strip(), validate=True)
    if sha256_bytes(compressed) != manifest["gzip_sha256"]:
        raise ValueError("frozen gzip payload SHA-256 mismatch")
    raw = gzip.decompress(compressed)
    if sha256_bytes(raw) != manifest["raw_report_sha256"]:
        raise ValueError("frozen raw report SHA-256 mismatch")
    return raw

def validate_frozen_report(raw: bytes, manifest: dict[str, Any]) -> dict[str, Any]:
    report = json.loads(raw)
    for key in ("study_id", "experiment_id", "protocol_sha256"):
        if report.get(key) != manifest[key]:
            raise ValueError(f"frozen report {key} differs from manifest")
    provenance = report.get("provenance", {})
    for key in ("tested_head_sha", "source_sha256", "runner_sha256", "captured_at_utc"):
        if provenance.get(key) != manifest[key]:
            raise ValueError(f"frozen report provenance {key} differs from manifest")
    embedded = report.get("working_sets", [{}])[0].get("report", {})
    if embedded.get("provenance", {}).get("order_protocol_sha256") != manifest["order_protocol_sha256"]:
        raise ValueError("embedded order-protocol digest differs from manifest")
    if embedded.get("measurement_order", {}).get("schedule_sha256") != manifest["schedule_sha256"]:
        raise ValueError("embedded schedule digest differs from manifest")
    if sha256_bytes(PROTOCOL.read_bytes()) != manifest["protocol_sha256"]:
        raise ValueError("current frozen MEMORY-004 protocol bytes differ from manifest")
    if sha256_bytes(ORDER_PROTOCOL.read_bytes()) != manifest["order_protocol_sha256"]:
        raise ValueError("current frozen measurement-order protocol bytes differ from manifest")
    try:
        from .validate_noema005_memory_working_set_counterbalanced_sweep import validate_counterbalanced_sweep
    except ImportError:
        from validate_noema005_memory_working_set_counterbalanced_sweep import validate_counterbalanced_sweep
    with tempfile.NamedTemporaryFile(mode="wb", suffix=".json", delete=False) as handle:
        handle.write(raw)
        temp_path = Path(handle.name)
    try:
        validation = validate_counterbalanced_sweep(temp_path, PROTOCOL, PROTOCOL_SCHEMA, RESULT_SCHEMA, ORDER_PROTOCOL, ORDER_SCHEMA)
    finally:
        temp_path.unlink(missing_ok=True)
    host = report["provenance"]
    details = []
    for item in report["working_sets"]:
        native = item["report"]
        details.append({
            "label": item["label"], "input_bytes": item["input_bytes"],
            "reported_l3_cache_bytes": item["reported_l3_cache_bytes"],
            "working_set_to_l3_ratio": item["working_set_to_reported_l3_ratio"],
            "measured_runs": item["measured_runs"], "correctness": item["correctness"],
            "openmp_4_worker_median_wall_ns": {case["method"]:case["median_wall_ns"] for case in native["cases"] if case["requested_workers"]==4},
            "openmp_8_worker_actual_threads": {case["method"]:[case["actual_threads_min"],case["actual_threads_max"]] for case in native["cases"] if case["requested_workers"]==8},
            "embedded_report_sha256": item["report_sha256"],
        })
    oversubscribed = sorted({case["requested_workers"] for item in report["working_sets"] for case in item["report"]["cases"] if case["requested_workers"]>host["cpu_count"]})
    return {
        **validation, "run_id":manifest["run_id"], "run_url":manifest["run_url"], "artifact_id":manifest["artifact_id"],
        "artifact_zip_sha256_recorded":manifest["artifact_zip_sha256"], "raw_report_sha256":manifest["raw_report_sha256"],
        "gzip_sha256":manifest["gzip_sha256"], "host":{"machine":host["machine"],"platform":host["platform"],"cpu_count":host["cpu_count"],"l3_cache_size":host["l3_cache_size"],"reported_l3_cache":host["reported_l3_cache"]},
        "captured_at_utc":host["captured_at_utc"], "requested_worker_counts_over_cpu_count":oversubscribed,
        "working_sets_detail":details, "interpretation":report["interpretation"],
        "evidence_boundary":[
            "One hosted AWS x86-64 runner only; not independent physical-host replication.",
            "Eight-worker cases requested and observed 8 threads while the runner exposed 4 CPUs; these cases are oversubscribed.",
            "Nominal working-set/L3 ratios do not prove cache residency or DRAM traffic.",
            "Effective input throughput is composite reduction/runtime throughput, not DRAM bandwidth.",
            "The cancellation fixture is synthetic; no application-level external validity is established."
        ]
    }

def reproduce(manifest_path: Path=MANIFEST, manifest_schema_path: Path=MANIFEST_SCHEMA, payload_path: Path=PAYLOAD) -> dict[str, Any]:
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    schema=json.loads(manifest_schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(manifest)
    raw=decode_payload(payload_path.read_text(encoding="ascii"),manifest)
    return validate_frozen_report(raw,manifest)

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest",type=Path,default=MANIFEST)
    parser.add_argument("--manifest-schema",type=Path,default=MANIFEST_SCHEMA)
    parser.add_argument("--payload",type=Path,default=PAYLOAD)
    args=parser.parse_args()
    result=reproduce(args.manifest,args.manifest_schema,args.payload)
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
    print("PASS: frozen NOEMA-005 Run118 MEMORY-004 sweep reproduced and validated")
    return 0
if __name__=="__main__":
    raise SystemExit(main())
