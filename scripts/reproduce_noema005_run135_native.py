from __future__ import annotations

import argparse
import base64
import copy
import gzip
import hashlib
import json
import statistics
import tempfile
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "data/noema-005/run135-native-accumulator-summary-2026-11-30.json"
SCHEMA = ROOT / "data/noema-005/run135-native-accumulator-summary-2026-11-30.schema.json"
SOURCE = ROOT / "scripts/noema005_native_accumulator_benchmark.c"

from reproduce_noema005_run106_native import _load_report, _reproduce_workflow  # noqa: E402


def reproduce() -> dict:
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(summary)

    source_sha = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    if source_sha != summary["workflow"]["source_sha256"]:
        raise ValueError("pinned native C source SHA-256 mismatch")

    workflow = copy.deepcopy(summary["workflow"])
    temporary_paths: list[Path] = []
    try:
        for artifact in workflow["artifacts"]:
            encoded_path = ROOT / artifact["raw_report_path"]
            encoded_text = encoded_path.read_text(encoding="ascii")
            # GitHub checkout/text APIs may normalize the terminal newline; decoded
            # compressed length and SHA-256 below are the authoritative integrity checks.
            compressed = base64.b64decode(encoded_text.strip(), validate=True)
            if len(compressed) != artifact["compressed_bytes"]:
                raise ValueError(f"compressed report byte count mismatch: {encoded_path.name}")
            if hashlib.sha256(compressed).hexdigest() != artifact["compressed_sha256"]:
                raise ValueError(f"compressed report SHA-256 mismatch: {encoded_path.name}")
            raw = gzip.decompress(compressed)
            if len(raw) != artifact["raw_report_bytes"]:
                raise ValueError(f"raw report byte count mismatch: {encoded_path.name}")
            if hashlib.sha256(raw).hexdigest() != artifact["raw_report_sha256"]:
                raise ValueError(f"raw report SHA-256 mismatch: {encoded_path.name}")
            with tempfile.NamedTemporaryFile(prefix="noema005-run135-", suffix=".json.gz", delete=False) as tmp:
                tmp.write(compressed)
                temporary_paths.append(Path(tmp.name))
                artifact["raw_report_path"] = str(Path(tmp.name))

        derived = _reproduce_workflow(
            workflow,
            summary["runners"],
            summary["accuracy_by_method"],
            summary["exact_openmp_timing"],
            summary["configuration"],
            summary["workflow"]["source_sha256"],
        )

        # Independently reproduce four-worker correctness and performance from the raw samples.
        four_thread = {}
        for artifact in workflow["artifacts"]:
            report = _load_report(artifact)
            arch = "linux_x86_64" if artifact["architecture"] == "linux-x86_64" else "linux_arm64"
            methods = {}
            for method in (
                "openmp_exact_superaccumulator",
                "openmp_neumaier_state",
                "openmp_long_double",
                "openmp_pairwise_tree",
                "openmp_naive_partials",
            ):
                cases = [
                    case for case in report["cases"]
                    if case["method"] == method and case["requested_workers"] == 4
                ]
                methods[method] = {
                    "correct": sum(case["correct_runs"] for case in cases),
                    "total": sum(case["repetitions"] for case in cases),
                    "median_speedup_vs_matching_serial": round(
                        statistics.median(case["speedup_vs_matching_serial"] for case in cases), 3
                    ),
                    "median_wall_ms": round(
                        statistics.median(case["median_wall_ns"] for case in cases) / 1_000_000, 3
                    ),
                }
            serial = [case for case in report["cases"] if case["method"] == "serial_neumaier"]
            methods["serial_neumaier"] = {
                "correct": sum(case["correct_runs"] for case in serial),
                "total": sum(case["repetitions"] for case in serial),
                "median_wall_ms": round(
                    statistics.median(case["median_wall_ns"] for case in serial) / 1_000_000, 3
                ),
            }
            four_thread[arch] = methods

        if four_thread != summary["four_thread_performance"]:
            raise ValueError("four-thread summary does not reproduce from sanitized raw reports")

        return {
            "record_id": summary["record_id"],
            "workflow_run_id": summary["workflow"]["run_id"],
            "source_sha256": source_sha,
            "accuracy_by_method": derived["accuracy_by_method"],
            "four_thread_performance": four_thread,
            "status": summary["research_status"],
        }
    finally:
        for path in temporary_paths:
            path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="reproduce the frozen Run135 native result")
    parser.parse_args()
    print(json.dumps(reproduce(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
