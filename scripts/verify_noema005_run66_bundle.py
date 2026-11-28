#!/usr/bin/env python3
"""Verify the frozen NOEMA-005 Run 66 OpenMP raw-sample bundle."""
from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import struct
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "data/noema-005/run66-openmp-raw-2026-11-28.json.gz.b64"
MANIFEST = ROOT / "data/noema-005/run66-openmp-manifest-2026-11-28.json"
RAW_SCHEMA = ROOT / "data/noema-005/run66-openmp-raw.schema.json"
MANIFEST_SCHEMA = ROOT / "data/noema-005/run66-openmp-manifest.schema.json"
SOURCE = ROOT / "scripts/noema005_run66_openmp.c"
RUNNER = ROOT / "scripts/run_noema005_run66_openmp.sh"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _median(values: list[int]) -> int:
    return int(round(statistics.median(values)))


def _input_hash(repeat_count: int, layout: str) -> str:
    digest = hashlib.sha256()
    large = 9007199254740992.0
    for index in range(3 * repeat_count):
        if layout == "triplet_order":
            value = large if index % 3 == 0 else (1.0 if index % 3 == 1 else -large)
        else:
            value = large if index < repeat_count else (1.0 if index < 2 * repeat_count else -large)
        digest.update(struct.pack(">d", value))
    return digest.hexdigest()


def validate_raw_report(raw: dict[str, Any], manifest: dict[str, Any]) -> None:
    raw_schema = json.loads(RAW_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(raw_schema)
    errors = list(Draft202012Validator(raw_schema, format_checker=FormatChecker()).iter_errors(raw))
    if errors:
        raise ValueError("raw report schema validation failed: " + "; ".join(error.message for error in errors[:5]))
    cases = raw["cases"]
    if len(cases) != 16 or raw["cases_expected"] != 16:
        raise ValueError("expected exactly 16 cases")
    by_key: dict[tuple[str, str, int], dict[str, Any]] = {}
    expected = {
        (layout, method, workers)
        for layout in ("triplet_order", "grouped_cancellation")
        for method, workers in (("serial_naive", 1), ("serial_neumaier", 1),
                                ("openmp_naive_partials", 1), ("openmp_neumaier_state", 1),
                                ("openmp_naive_partials", 2), ("openmp_neumaier_state", 2),
                                ("openmp_naive_partials", 4), ("openmp_neumaier_state", 4))
    }
    for case in cases:
        key = (case["layout"], case["method"], case["requested_workers"])
        if key in by_key:
            raise ValueError("duplicate benchmark case")
        by_key[key] = case
        repetitions = raw["repetitions"]
        for field in ("wall_samples_ns", "process_cpu_samples_ns", "thread_cpu_sum_samples_ns"):
            samples = case[field]
            if len(samples) != repetitions or any(type(value) is not int or value <= 0 for value in samples):
                raise ValueError(f"invalid raw sample array: {key!r} {field}")
        if case["runs"] != repetitions:
            raise ValueError("case run count differs from sample arrays")
        if case["actual_threads_min"] != case["requested_workers"] or case["actual_threads_max"] != case["requested_workers"]:
            raise ValueError("requested and observed OpenMP thread counts differ")
        wall = _median(case["wall_samples_ns"])
        process_cpu = _median(case["process_cpu_samples_ns"])
        thread_cpu = _median(case["thread_cpu_sum_samples_ns"])
        if case["median_wall_ns"] != wall or case["median_process_cpu_ns"] != process_cpu or case["median_thread_cpu_sum_ns"] != thread_cpu:
            raise ValueError(f"median does not reproduce: {key!r}")
        if not math.isclose(case["median_cpu_wall_ratio"], process_cpu / wall, rel_tol=2e-5, abs_tol=2e-5):
            raise ValueError(f"process CPU/wall ratio does not reproduce: {key!r}")
        if not math.isclose(case["median_thread_cpu_wall_ratio"], thread_cpu / wall, rel_tol=2e-5, abs_tol=2e-5):
            raise ValueError(f"thread CPU/wall ratio does not reproduce: {key!r}")
    if set(by_key) != expected:
        raise ValueError("benchmark case matrix is incomplete")
    for layout in ("triplet_order", "grouped_cancellation"):
        serial_naive = by_key[(layout, "serial_naive", 1)]["median_wall_ns"]
        serial_neumaier = by_key[(layout, "serial_neumaier", 1)]["median_wall_ns"]
        if by_key[(layout, "serial_naive", 1)]["correctly_rounded_runs"] != 0:
            raise ValueError("serial naive accuracy changed")
        if by_key[(layout, "serial_neumaier", 1)]["correctly_rounded_runs"] != 20:
            raise ValueError("serial Neumaier accuracy changed")
        for workers in (1, 2, 4):
            naive = by_key[(layout, "openmp_naive_partials", workers)]
            compensated = by_key[(layout, "openmp_neumaier_state", workers)]
            if naive["correctly_rounded_runs"] != 0 or compensated["correctly_rounded_runs"] != 20:
                raise ValueError("per-layout accuracy matrix changed")
            if not math.isclose(naive["speedup_vs_matching_serial"], serial_naive / naive["median_wall_ns"], rel_tol=2e-5, abs_tol=2e-5):
                raise ValueError("naive speedup does not reproduce")
            if not math.isclose(compensated["speedup_vs_matching_serial"], serial_neumaier / compensated["median_wall_ns"], rel_tol=2e-5, abs_tol=2e-5):
                raise ValueError("Neumaier speedup does not reproduce")
    summary = manifest["summary"]
    openmp = [case for case in cases if case["method"].startswith("openmp_")]
    naive = [case for case in openmp if case["method"] == "openmp_naive_partials"]
    compensated = [case for case in openmp if case["method"] == "openmp_neumaier_state"]
    if summary["case_count"] != len(cases) or summary["measured_run_count"] != sum(case["runs"] for case in cases):
        raise ValueError("manifest case/run totals do not match raw report")
    if summary["openmp_neumaier_correct_runs"] != sum(case["correctly_rounded_runs"] for case in compensated):
        raise ValueError("manifest Neumaier accuracy count does not match raw report")
    if summary["openmp_naive_correct_runs"] != sum(case["correctly_rounded_runs"] for case in naive):
        raise ValueError("manifest naive accuracy count does not match raw report")
    if not summary["all_requested_threads_observed"]:
        raise ValueError("manifest says requested thread counts were not observed")
    threshold = manifest["environment"]["cgroup_cpu_quota_cores"] + 0.25
    serial_cases = [case for case in cases if case["method"].startswith("serial_")]
    serial_outliers = sum(value / wall > threshold for case in serial_cases for value, wall in zip(case["process_cpu_samples_ns"], case["wall_samples_ns"]))
    process_outliers = sum(value / wall > threshold for case in openmp for value, wall in zip(case["process_cpu_samples_ns"], case["wall_samples_ns"]))
    thread_outliers = sum(value / wall > threshold for case in openmp for value, wall in zip(case["thread_cpu_sum_samples_ns"], case["wall_samples_ns"]))
    if summary["serial_outlier_samples_above_quota_plus_0_25"] != serial_outliers:
        raise ValueError("serial timing-outlier count does not reproduce")
    if summary["openmp_process_outlier_samples_above_quota_plus_0_25"] != process_outliers:
        raise ValueError("OpenMP process-clock outlier count does not reproduce")
    if summary["openmp_thread_outlier_samples_above_quota_plus_0_25"] != thread_outliers:
        raise ValueError("OpenMP thread-clock outlier count does not reproduce")
    for layout in ("triplet_order", "grouped_cancellation"):
        actual = by_key[(layout, "openmp_neumaier_state", 4)]["speedup_vs_matching_serial"]
        if not math.isclose(summary["four_thread_neumaier_speedup_vs_serial"][layout], actual, rel_tol=2e-5, abs_tol=2e-5):
            raise ValueError("manifest speedup summary does not match raw report")
    if raw["process_peak_rss_kib"] != manifest["memory"]["process_peak_rss_kib"] or raw["process_peak_rss_kib"] != manifest["memory"]["gnu_time_peak_rss_kib"]:
        raise ValueError("C getrusage and GNU time peak RSS values do not match")
    if manifest["input_hashes_sha256"] != {
        "triplet_order": _input_hash(raw["input"]["repeat_count"], "triplet_order"),
        "grouped_cancellation": _input_hash(raw["input"]["repeat_count"], "grouped_cancellation"),
    }:
        raise ValueError("generated input SHA-256 does not reproduce")


def verify_bundle(artifact_path: Path = ARTIFACT, manifest_path: Path = MANIFEST) -> tuple[dict[str, Any], dict[str, Any]]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_schema = json.loads(MANIFEST_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(manifest_schema)
    errors = list(Draft202012Validator(manifest_schema, format_checker=FormatChecker()).iter_errors(manifest))
    if errors:
        raise ValueError("manifest schema validation failed: " + "; ".join(error.message for error in errors[:5]))
    if artifact_path.resolve().relative_to(ROOT.resolve()).as_posix() != manifest["artifact_path"]:
        raise ValueError("manifest artifact path does not match selected file")
    if sha256(SOURCE.read_bytes()) != manifest["source_sha256"]:
        raise ValueError("C source SHA-256 mismatch")
    if sha256(RUNNER.read_bytes()) != manifest["runner_sha256"]:
        raise ValueError("shell runner SHA-256 mismatch")
    artifact_bytes = artifact_path.read_bytes().strip()
    if len(artifact_bytes) != manifest["artifact_bytes"] or sha256(artifact_bytes) != manifest["artifact_sha256"]:
        raise ValueError("base64 artifact length or SHA-256 mismatch")
    gzip_bytes = base64.b64decode(artifact_bytes, validate=True)
    if len(gzip_bytes) != manifest["gzip_bytes"] or sha256(gzip_bytes) != manifest["gzip_sha256"]:
        raise ValueError("gzip payload length or SHA-256 mismatch")
    raw_bytes = gzip.decompress(gzip_bytes)
    if len(raw_bytes) != manifest["raw_bytes"] or sha256(raw_bytes) != manifest["raw_sha256"]:
        raise ValueError("raw JSON length or SHA-256 mismatch")
    raw = json.loads(raw_bytes)
    validate_raw_report(raw, manifest)
    return raw, manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=Path, default=ARTIFACT)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args()
    raw, manifest = verify_bundle(args.artifact, args.manifest)
    print("PASS: NOEMA-005 Run 66 raw OpenMP bundle, SHA-256, schema, medians and accuracy matrix validate")
    print(f"cases={len(raw['cases'])} measured_runs={sum(case['runs'] for case in raw['cases'])} rss_kib={raw['process_peak_rss_kib']}")
    print(json.dumps(manifest["summary"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
