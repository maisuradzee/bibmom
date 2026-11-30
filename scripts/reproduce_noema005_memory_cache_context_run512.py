from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPORT = ROOT / "data/noema-005/run112-memory-report-2026-11-30-b.json"
DEFAULT_SUMMARY = ROOT / "data/noema-005/run112-memory-cache-context-2026-11-30-b.json"
EXPECTED_REPORT_SHA256 = "fd8365d3132174f7936bee2272d305705ae2e5ef3afbc3392bb56d43d3618dca"
EXPECTED_ARTIFACT_SHA256 = "2f14e3ff938b822edd3bb0637ecbb6f2ca6d544b6e50174cf11f1ddcbe2f8916"
EXPECTED_HEAD_SHA = "b416bc2bfd7c7b3323e25555c72a99e55e129896"
EXPECTED_SOURCE_SHA256 = "dd62d21e579c8baf6e1e13587362b48ef9e015d259ae8d90c6264200d56f34ac"


def parse_cache_size(value: str | None) -> int | None:
    match = re.fullmatch(r"([0-9]+)([KMG])", value or "", flags=re.IGNORECASE)
    if not match:
        return None
    return int(match.group(1)) * {"K": 1024, "M": 1024**2, "G": 1024**3}[match.group(2).upper()]


def cpuset_count(value: str | None) -> int | None:
    if not value:
        return None
    count = 0
    for part in value.split(","):
        match = re.fullmatch(r"([0-9]+)-([0-9]+)", part)
        if match:
            count += int(match.group(2)) - int(match.group(1)) + 1
        elif re.fullmatch(r"[0-9]+", part):
            count += 1
        else:
            return None
    return count


def build_summary(report: dict[str, Any], raw: bytes) -> dict[str, Any]:
    report_sha = hashlib.sha256(raw).hexdigest()
    if report_sha != EXPECTED_REPORT_SHA256:
        raise ValueError("exact report SHA-256 mismatch")
    provenance = report.get("provenance", {})
    if provenance.get("tested_head_sha") != EXPECTED_HEAD_SHA:
        raise ValueError("tested head SHA mismatch")
    if provenance.get("source_sha256") != EXPECTED_SOURCE_SHA256:
        raise ValueError("source SHA-256 mismatch")
    if report.get("experiment_id") != "NOEMA-2026-005-MEMORY-001":
        raise ValueError("unexpected experiment ID")
    try:
        from scripts.validate_noema005_memory_bandwidth_report import validate_report
    except ModuleNotFoundError:
        from validate_noema005_memory_bandwidth_report import validate_report
    validate_report(report)

    l3_text = provenance.get("l3_cache_size")
    l3_bytes = parse_cache_size(l3_text)
    cpuset = provenance.get("cgroup_cpuset_cpus")
    cpus = cpuset_count(cpuset)
    neumaier = sorted(
        (case for case in report["cases"] if case["method"] == "openmp_neumaier_state"),
        key=lambda case: case["requested_workers"],
    )
    if len(neumaier) != 4 or l3_bytes is None or cpus is None:
        raise ValueError("required cache or CPU-set metadata missing")
    input_bytes = report["input"]["bytes"]
    return {
        "schema_version": 1,
        "study_id": "NOEMA-2026-005",
        "experiment_id": "NOEMA-2026-005-MEMORY-001",
        "evidence_class": "REPRODUCED_RESULT",
        "workflow_run_id": 46353660683,
        "workflow_run_url": "https://github.com/maisuradzee/bibmom/actions/runs/46353660683",
        "artifact_id": 15347441932,
        "artifact_sha256": EXPECTED_ARTIFACT_SHA256,
        "report_path": "data/noema-005/run112-memory-report-2026-11-30-b.json",
        "report_sha256": report_sha,
        "report_size_bytes": len(raw),
        "tested_head_sha": provenance["tested_head_sha"],
        "workflow_event_sha": provenance["github_sha"],
        "source_sha256": provenance["source_sha256"],
        "captured_at_utc": provenance["captured_at_utc"],
        "platform": provenance["platform"],
        "machine": provenance["machine"],
        "compiler_version": provenance["compiler_version"],
        "python_version": provenance["python_version"],
        "input_bytes": input_bytes,
        "reported_l3_cache_text": l3_text,
        "reported_l3_cache_bytes": l3_bytes,
        "working_set_to_reported_l3_ratio": input_bytes / l3_bytes,
        "working_set_classification": "smaller_than_reported_l3" if input_bytes < l3_bytes else "larger_than_or_equal_to_reported_l3",
        "cache_resident_possible": input_bytes < l3_bytes,
        "hardware_dram_bandwidth_claim_permitted": False,
        "cpu_count": provenance["cpu_count"],
        "effective_cpuset": cpuset,
        "effective_cpuset_cpu_count": cpus,
        "requested_workers": report["workers"],
        "actual_threads_match_requested": all(
            case["actual_threads_min"] == case["requested_workers"] == case["actual_threads_max"]
            for case in report["cases"] if case["method"].startswith("openmp_")
        ),
        "eight_worker_oversubscribed": 8 > cpus,
        "case_count": len(report["cases"]),
        "repetitions": report["repetitions"],
        "warmups": report["warmups"],
        "correctness": {
            "naive_correct_runs_per_case": 0,
            "long_double_correct_runs_per_case": 5,
            "neumaier_correct_runs_per_case": 5
        },
        "neumaier": {
            "median_wall_ns_by_workers": {str(c["requested_workers"]): c["median_wall_ns"] for c in neumaier},
            "median_process_cpu_ns_by_workers": {str(c["requested_workers"]): c["median_process_cpu_ns"] for c in neumaier},
            "speedup_vs_serial_by_workers": {str(c["requested_workers"]): c["speedup_vs_matching_serial"] for c in neumaier},
            "effective_input_gb_s_by_workers": {str(c["requested_workers"]): c["effective_read_gb_s"] for c in neumaier},
            "correct_runs_by_workers": {str(c["requested_workers"]): f'{c["correct_runs"]}/{c["runs"]}' for c in neumaier}
        },
        "process_peak_rss_platform_units": report["process_peak_rss_platform_units"],
        "limitations": [
            f"The 96 MiB input is smaller than the runner-reported L3 cache ({l3_text}); cache-resident execution is possible, not proven.",
            "No memory-controller counters were collected; effective input throughput is not DRAM bandwidth.",
            "The runner is GitHub-hosted x86-64 evidence, not independent physical-host replication.",
            "Eight OpenMP workers were created on a four-CPU effective cpuset and are oversubscribed.",
            "The synthetic [2^53, 1, -2^53] cancellation fixture is adversarial and does not establish performance on representative scientific datasets.",
            "Five measured repetitions and one warm-up per case are exploratory, not a confidence interval or a general performance guarantee.",
            "Peak RSS is whole-process and not attributable to an individual algorithm.",
            "This hosted runner reports a different L3 size and different serial baseline from the first hosted run; cross-run speedups are not a portable performance claim."
        ]
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--output", type=Path, default=DEFAULT_SUMMARY)
    args = parser.parse_args()
    raw = args.report.read_bytes()
    result = build_summary(json.loads(raw), raw)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print("PASS: exact-head memory/cache context reproduced; no DRAM-bandwidth claim emitted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
