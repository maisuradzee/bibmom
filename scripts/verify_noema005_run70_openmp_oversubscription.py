#!/usr/bin/env python3
"""Verify the frozen NOEMA-005 Run 70 native OpenMP oversubscription report."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import statistics
import struct
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "data/noema-005/raw/run70-openmp-raw-2026-11-29.json.gz"
MANIFEST = ROOT / "data/noema-005/run70-openmp-manifest-2026-11-29.json"
RAW_SCHEMA = ROOT / "data/noema-005/run70-openmp-raw.schema.json"
MANIFEST_SCHEMA = ROOT / "data/noema-005/run70-openmp-manifest.schema.json"
SOURCE = ROOT / "scripts/noema005_run70_openmp_oversubscription.c"
RUNNER = ROOT / "scripts/run_noema005_run70_openmp_oversubscription.sh"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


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


def _median(values: list[int]) -> int:
    return int(round(statistics.median(values)))


def _close(actual: float, expected: float, *, rel: float = 2e-5, abs_: float = 2e-5) -> bool:
    return math.isclose(actual, expected, rel_tol=rel, abs_tol=abs_)


def verify_bundle(artifact_path: Path = ARTIFACT, manifest_path: Path = MANIFEST) -> tuple[dict[str, Any], dict[str, Any]]:
    artifact_bytes = artifact_path.read_bytes()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if sha256(artifact_bytes) != manifest["raw_report"]["artifact_sha256"] or len(artifact_bytes) != manifest["raw_report"]["artifact_bytes"]:
        raise ValueError("compressed artifact digest or byte length does not match manifest")
    raw_bytes = gzip.decompress(artifact_bytes)
    raw = json.loads(raw_bytes)
    for schema_path, instance in ((RAW_SCHEMA, raw), (MANIFEST_SCHEMA, manifest)):
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(instance))
        if errors:
            raise ValueError(f"{schema_path.name} validation failed: " + "; ".join(error.message for error in errors[:5]))

    if sha256(raw_bytes) != manifest["raw_report"]["raw_sha256"] or len(raw_bytes) != manifest["raw_report"]["raw_bytes"]:
        raise ValueError("decompressed raw report digest or byte length does not match manifest")
    if sha256(SOURCE.read_bytes()) != manifest["source"]["sha256"]:
        raise ValueError("C source digest does not match manifest")
    if sha256(RUNNER.read_bytes()) != manifest["runner"]["sha256"]:
        raise ValueError("runner digest does not match manifest")

    expected = {
        (layout, "serial_naive", 1)
        for layout in ("triplet_order", "grouped_cancellation")
    } | {
        (layout, "serial_neumaier", 1)
        for layout in ("triplet_order", "grouped_cancellation")
    } | {
        (layout, method, workers)
        for layout in ("triplet_order", "grouped_cancellation")
        for method in ("openmp_naive_partials", "openmp_neumaier_state")
        for workers in (1, 2, 4, 8)
    }
    by_key: dict[tuple[str, str, int], dict[str, Any]] = {}
    for case in raw["cases"]:
        key = (case["layout"], case["method"], case["requested_workers"])
        if key in by_key:
            raise ValueError(f"duplicate case: {key!r}")
        by_key[key] = case
        repetitions = raw["repetitions"]
        for field in ("wall_samples_ns", "process_cpu_samples_ns", "thread_cpu_sum_samples_ns"):
            samples = case[field]
            if len(samples) != repetitions or any(type(value) is not int or value <= 0 for value in samples):
                raise ValueError(f"invalid sample array: {key!r} {field}")
        if case["runs"] != repetitions:
            raise ValueError(f"run count mismatch: {key!r}")
        if case["actual_threads_min"] != case["requested_workers"] or case["actual_threads_max"] != case["requested_workers"]:
            raise ValueError(f"requested and observed thread counts differ: {key!r}")
        wall = _median(case["wall_samples_ns"])
        process_cpu = _median(case["process_cpu_samples_ns"])
        thread_cpu = _median(case["thread_cpu_sum_samples_ns"])
        if case["median_wall_ns"] != wall or case["median_process_cpu_ns"] != process_cpu or case["median_thread_cpu_sum_ns"] != thread_cpu:
            raise ValueError(f"median does not reproduce: {key!r}")
        if not _close(case["median_cpu_wall_ratio"], process_cpu / wall):
            raise ValueError(f"process CPU/wall ratio does not reproduce: {key!r}")
        if not _close(case["median_thread_cpu_wall_ratio"], thread_cpu / wall):
            raise ValueError(f"worker-thread CPU/wall ratio does not reproduce: {key!r}")

    if set(by_key) != expected:
        raise ValueError("case matrix is incomplete or contains unexpected cases")

    for layout in ("triplet_order", "grouped_cancellation"):
        for method, expected_correct in (("serial_naive", 0), ("serial_neumaier", 20)):
            if by_key[(layout, method, 1)]["correctly_rounded_runs"] != expected_correct:
                raise ValueError(f"serial accuracy mismatch: {layout} {method}")
        for workers in (1, 2, 4, 8):
            naive = by_key[(layout, "openmp_naive_partials", workers)]
            compensated = by_key[(layout, "openmp_neumaier_state", workers)]
            if naive["correctly_rounded_runs"] != 0 or compensated["correctly_rounded_runs"] != 20:
                raise ValueError(f"OpenMP accuracy mismatch: {layout} {workers}")
            serial_naive = by_key[(layout, "serial_naive", 1)]["median_wall_ns"]
            serial_neumaier = by_key[(layout, "serial_neumaier", 1)]["median_wall_ns"]
            if not _close(naive["speedup_vs_matching_serial"], serial_naive / naive["median_wall_ns"]):
                raise ValueError(f"naive speedup mismatch: {layout} {workers}")
            if not _close(compensated["speedup_vs_matching_serial"], serial_neumaier / compensated["median_wall_ns"]):
                raise ValueError(f"Neumaier speedup mismatch: {layout} {workers}")

    if manifest["input_hashes_sha256"] != {
        "triplet_order": _input_hash(raw["input"]["repeat_count"], "triplet_order"),
        "grouped_cancellation": _input_hash(raw["input"]["repeat_count"], "grouped_cancellation"),
    }:
        raise ValueError("generated input hashes do not reproduce")
    summary = manifest["summary"]
    openmp_naive = [case for case in raw["cases"] if case["method"] == "openmp_naive_partials"]
    openmp_neumaier = [case for case in raw["cases"] if case["method"] == "openmp_neumaier_state"]
    if summary["case_count"] != len(raw["cases"]):
        raise ValueError("manifest case count mismatch")
    if summary["measured_run_count"] != sum(case["runs"] for case in raw["cases"]):
        raise ValueError("manifest measured run count mismatch")
    if summary["openmp_naive_correct_runs"] != sum(case["correctly_rounded_runs"] for case in openmp_naive):
        raise ValueError("manifest naive accuracy total mismatch")
    if summary["openmp_neumaier_correct_runs"] != sum(case["correctly_rounded_runs"] for case in openmp_neumaier):
        raise ValueError("manifest Neumaier accuracy total mismatch")
    if not summary["all_requested_threads_observed"]:
        raise ValueError("manifest must record all requested worker counts as observed")
    for layout in ("triplet_order", "grouped_cancellation"):
        for method in ("openmp_naive_partials", "openmp_neumaier_state"):
            c4 = by_key[(layout, method, 4)]
            c8 = by_key[(layout, method, 8)]
            expected_ratio = c8["median_wall_ns"] / c4["median_wall_ns"]
            recorded = summary["oversubscription_vs_four_workers"][layout][method]
            if not _close(recorded["eight_over_four_wall_ratio"], expected_ratio):
                raise ValueError(f"oversubscription ratio mismatch: {layout} {method}")
            if recorded["eight_worker_actual_threads_min"] != 8 or recorded["eight_worker_actual_threads_max"] != 8:
                raise ValueError("eight-worker actual thread count mismatch")
    if raw["process_peak_rss_kib"] != manifest["memory"]["process_peak_rss_kib"]:
        raise ValueError("C getrusage RSS does not match manifest")
    if raw["process_peak_rss_kib"] != manifest["memory"]["gnu_time_peak_rss_kib"]:
        raise ValueError("GNU time RSS does not match C getrusage")
    if manifest["environment"]["bare_metal_verified"] or manifest["environment"]["host_name_persisted"] or manifest["environment"]["exact_cpu_ids_persisted"]:
        raise ValueError("environment privacy/host-verification boundary changed")
    return raw, manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed frozen bundle")
    parser.parse_args()
    raw, manifest = verify_bundle()
    print(f"NOEMA-005 Run 70 verified: {len(raw['cases'])} cases, {manifest['summary']['measured_run_count']} measured runs; 8 requested/observed OpenMP workers in a 4-core cgroup quota.")


if __name__ == "__main__":
    main()
