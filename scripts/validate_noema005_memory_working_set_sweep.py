#!/usr/bin/env python3
"""Strictly validate the NOEMA-005 memory working-set sweep and embedded reports."""
from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import re
from pathlib import Path
from typing import Any
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jsonschema import Draft202012Validator, FormatChecker

from scripts.validate_noema005_memory_bandwidth_report import METHODS, validate_report

INTERPRETATION = (
    "Working-set/L3 ratios compare nominal buffer size with a uniquely identified "
    "level-3 Unified cache only; they do not measure cache residency, cache misses, "
    "memory-controller traffic, DRAM bandwidth, or NUMA placement. Effective input "
    "throughput remains a composite metric including reduction and runtime overhead."
)
CACHE_TOPOLOGY_SOURCE = (
    "Linux sysfs /sys/devices/system/cpu*/cache/index*/{level,type,size,shared_cpu_list,id}"
)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def parse_cache_size_bytes(value: Any) -> int | None:
    if not isinstance(value, str):
        return None
    match = re.fullmatch(r"([0-9]+)([KMG])?", value.strip().upper())
    if not match:
        return None
    # Linux sysfs documents size in kB; an omitted suffix is therefore treated as K.
    unit = match.group(2) or "K"
    return int(match.group(1)) * {"K": 1024, "M": 1024**2, "G": 1024**3}[unit]


def reported_l3_bytes(report: dict[str, Any]) -> int | None:
    metadata = report.get("provenance", {}).get("reported_l3_cache")
    if not isinstance(metadata, dict) or metadata.get("status") != "single_instance":
        return None
    if metadata.get("level") != 3 or str(metadata.get("type", "")).lower() != "unified":
        return None
    return parse_cache_size_bytes(metadata.get("size"))


def host_context_key(report: dict[str, Any]) -> tuple[Any, ...]:
    provenance = report.get("provenance", {})
    return (
        provenance.get("machine"),
        provenance.get("platform"),
        provenance.get("cpu_count"),
        provenance.get("cgroup_cpu_max"),
        provenance.get("cgroup_cpuset_cpus"),
        json.dumps(provenance.get("reported_l3_cache"), sort_keys=True, separators=(",", ":")),
        json.dumps(provenance.get("cache_hierarchy"), sort_keys=True, separators=(",", ":")),
    )


def correctness_counts(report: dict[str, Any]) -> dict[str, dict[str, int]]:
    result: dict[str, dict[str, int]] = {}
    for method in METHODS:
        cases = [case for case in report["cases"] if case["method"] == method]
        result[method] = {
            "correct_runs": sum(case["correct_runs"] for case in cases),
            "total_runs": sum(case["runs"] for case in cases),
        }
    return result


def validate_protocol(protocol: dict[str, Any], schema: dict[str, Any]) -> None:
    Draft202012Validator.check_schema(schema)
    errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(protocol), key=lambda e: list(e.path))
    if errors:
        raise ValueError("protocol schema validation failed: " + "; ".join(error.message for error in errors))
    expected = [
        ("24MiB", 1048576, 25165824),
        ("96MiB", 4194304, 100663296),
        ("384MiB", 16777216, 402653184),
        ("768MiB", 33554432, 805306368),
    ]
    actual = [(item["label"], item["repeat_count"], item["expected_bytes"]) for item in protocol["working_sets"]]
    if actual != expected:
        raise ValueError("protocol working-set matrix differs from the preregistered four-size sequence")
    for item in protocol["working_sets"]:
        if item["expected_bytes"] != item["repeat_count"] * 3 * 8:
            raise ValueError("protocol expected_bytes must equal repeat_count × 3 × binary64 size")


def build_sweep(protocol: dict[str, Any], reports: list[dict[str, Any]], protocol_sha256: str) -> dict[str, Any]:
    if len(reports) != len(protocol["working_sets"]):
        raise ValueError("one report is required for every preregistered working set")
    if not re.fullmatch(r"[0-9a-f]{64}", protocol_sha256):
        raise ValueError("protocol SHA-256 is invalid")

    first_provenance = reports[0].get("provenance", {})
    expected_head = first_provenance.get("tested_head_sha")
    expected_source = first_provenance.get("source_sha256")
    expected_runner = first_provenance.get("runner_sha256")
    if not all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}" if key == "head" else r"[0-9a-f]{64}", value)
               for key, value in (("head", expected_head), ("source", expected_source), ("runner", expected_runner))):
        raise ValueError("exact tested head, C source SHA-256 and Python runner SHA-256 are required")

    working_sets: list[dict[str, Any]] = []
    for specification, report in zip(protocol["working_sets"], reports, strict=True):
        validate_report(report)
        provenance = report.get("provenance", {})
        if provenance.get("tested_head_sha") != expected_head:
            raise ValueError("reports do not share the exact tested head SHA")
        if provenance.get("source_sha256") != expected_source:
            raise ValueError("reports do not share the exact C source SHA-256")
        if provenance.get("runner_sha256") != expected_runner:
            raise ValueError("reports do not share the exact Python runner SHA-256")
        input_data = report["input"]
        if input_data["repeat_count"] != specification["repeat_count"]:
            raise ValueError("report repeat_count differs from the preregistered working set")
        if input_data["bytes"] != specification["expected_bytes"]:
            raise ValueError("report input bytes differ from the preregistered working set")
        l3_bytes = reported_l3_bytes(report)
        ratio = round(input_data["bytes"] / l3_bytes, 9) if l3_bytes else None
        relation = (
            "unknown" if l3_bytes is None
            else "below_or_equal_reported_l3" if input_data["bytes"] <= l3_bytes
            else "above_reported_l3"
        )
        working_sets.append({
            "label": specification["label"],
            "repeat_count": input_data["repeat_count"],
            "input_bytes": input_data["bytes"],
            "reported_l3_cache_bytes": l3_bytes,
            "working_set_to_reported_l3_ratio": ratio,
            "capacity_relation": relation,
            "report_sha256": sha256_bytes(canonical_json_bytes(report)),
            "source_sha256": expected_source,
            "runner_sha256": expected_runner,
            "tested_head_sha": expected_head,
            "case_count": len(report["cases"]),
            "measured_runs": sum(case["runs"] for case in report["cases"]),
            "correctness": correctness_counts(report),
            "report": report,
        })

    contexts = [host_context_key(report) for report in reports]
    consistent = all(context == contexts[0] for context in contexts)
    return {
        "schema_version": 1,
        "study_id": protocol["study_id"],
        "experiment_id": protocol["experiment_id"],
        "status": "synthetic_working_set_sweep",
        "protocol_sha256": protocol_sha256,
        "interpretation": INTERPRETATION,
        "host_context_consistent": consistent,
        "provenance": {
            "captured_at_utc": first_provenance.get("captured_at_utc"),
            "tested_head_sha": expected_head,
            "source_sha256": expected_source,
            "runner_sha256": expected_runner,
            "machine": first_provenance.get("machine", ""),
            "platform": first_provenance.get("platform", ""),
            "cpu_count": first_provenance.get("cpu_count"),
            "l3_cache_size": first_provenance.get("l3_cache_size"),
            "reported_l3_cache": first_provenance.get("reported_l3_cache", {}),
            "host_context_consistent": consistent,
            "cache_topology_source": CACHE_TOPOLOGY_SOURCE,
        },
        "working_sets": working_sets,
    }


def read_sweep_report(path: Path) -> dict[str, Any]:
    raw = path.read_bytes()
    if path.name.endswith(".json.gz.b64"):
        compressed = base64.b64decode(raw.strip(), validate=True)
        raw = gzip.decompress(compressed)
    elif path.suffix == ".gz":
        raw = gzip.decompress(raw)
    return json.loads(raw)


def validate_sweep(sweep: dict[str, Any], protocol: dict[str, Any], schema: dict[str, Any], expected_protocol_sha256: str) -> None:
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(sweep)
    if sweep["protocol_sha256"] != expected_protocol_sha256:
        raise ValueError("protocol SHA-256 does not match the exact protocol file")
    if sweep["interpretation"] != INTERPRETATION:
        raise ValueError("cache/DRAM interpretation boundary changed")
    expected_head = sweep["provenance"]["tested_head_sha"]
    expected_source = sweep["provenance"]["source_sha256"]
    expected_runner = sweep["provenance"]["runner_sha256"]
    if len(sweep["working_sets"]) != len(protocol["working_sets"]):
        raise ValueError("sweep working-set count differs from protocol")

    reports: list[dict[str, Any]] = []
    for specification, item in zip(protocol["working_sets"], sweep["working_sets"], strict=True):
        report = item["report"]
        validate_report(report)
        reports.append(report)
        if report["warmups"] != protocol["warmups"] or report["repetitions"] != protocol["measured_repetitions"]:
            raise ValueError("embedded report warm-up or measured repetition count differs from protocol")
        if report["workers"] != protocol["workers"]:
            raise ValueError("embedded report worker matrix differs from protocol")
        if item["label"] != specification["label"] or item["repeat_count"] != specification["repeat_count"]:
            raise ValueError("working-set identity differs from protocol")
        expected_bytes = specification["expected_bytes"]
        if item["input_bytes"] != expected_bytes or report["input"]["bytes"] != expected_bytes:
            raise ValueError("working-set byte count differs from protocol")
        if item["case_count"] != 15 or item["measured_runs"] != 75:
            raise ValueError("case or measured-run count differs from protocol")
        provenance = report["provenance"]
        if provenance.get("tested_head_sha") != expected_head:
            raise ValueError("embedded report tested-head SHA differs from sweep")
        if provenance.get("source_sha256") != expected_source or item["source_sha256"] != expected_source:
            raise ValueError("embedded report source SHA differs from sweep")
        if provenance.get("runner_sha256") != expected_runner or item["runner_sha256"] != expected_runner:
            raise ValueError("embedded report runner SHA differs from sweep")
        if item["tested_head_sha"] != expected_head:
            raise ValueError("working-set tested-head SHA differs from sweep")
        if item["report_sha256"] != sha256_bytes(canonical_json_bytes(report)):
            raise ValueError("embedded report SHA-256 does not reproduce")
        if item["correctness"] != correctness_counts(report):
            raise ValueError("correctness summary does not reproduce from raw cases")
        l3_bytes = reported_l3_bytes(report)
        ratio = round(expected_bytes / l3_bytes, 9) if l3_bytes else None
        relation = (
            "unknown" if l3_bytes is None
            else "below_or_equal_reported_l3" if expected_bytes <= l3_bytes
            else "above_reported_l3"
        )
        if item["reported_l3_cache_bytes"] != l3_bytes:
            raise ValueError("reported L3 capacity does not reproduce from sysfs metadata")
        if item["working_set_to_reported_l3_ratio"] != ratio or item["capacity_relation"] != relation:
            raise ValueError("working-set/L3 capacity comparison does not reproduce")

    contexts = [host_context_key(report) for report in reports]
    consistent = all(context == contexts[0] for context in contexts)
    if sweep["host_context_consistent"] != consistent:
        raise ValueError("host-context consistency flag does not reproduce")
    if sweep["provenance"]["host_context_consistent"] != consistent:
        raise ValueError("provenance host-context flag does not reproduce")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--protocol-schema", type=Path, required=True)
    parser.add_argument("--result-schema", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    protocol_bytes = args.protocol.read_bytes()
    protocol = json.loads(protocol_bytes)
    protocol_schema = json.loads(args.protocol_schema.read_text(encoding="utf-8"))
    result_schema = json.loads(args.result_schema.read_text(encoding="utf-8"))
    validate_protocol(protocol, protocol_schema)
    sweep = read_sweep_report(args.report)
    validate_sweep(sweep, protocol, result_schema, sha256_bytes(protocol_bytes))
    print("PASS: NOEMA-005 four-size memory working-set sweep validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
