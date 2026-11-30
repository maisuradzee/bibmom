"""Validate source-aligned NOEMA-005 physical-host benchmark preregistration."""
from __future__ import annotations

import hashlib
import re
from typing import Any


class BenchmarkProtocolError(ValueError):
    """Raised when the preregistration overstates the pinned native source."""


_TOP = {
    "schema_version", "protocol_id", "protocol_revision", "record_id", "snapshot_date",
    "status", "baseline_main_sha", "baseline_source_path", "baseline_source_blob_sha",
    "baseline_source_sha256", "research_question", "primary_algorithms",
    "candidate_algorithms", "correctness_fixtures", "performance_workloads",
    "repeat_counts", "values_per_repeat", "element_counts", "source_contract",
    "deferred_workloads", "requested_team_sizes", "openmp_schedules",
    "hardware_requirements", "measurement", "correctness", "compile_contract",
    "acceptance_rules", "execution_observed", "limitations",
}
_ALGORITHM = {"id", "implementation_status", "guarantee_scope"}
_CANDIDATE = {"id", "implementation_status", "source_basis"}
_HARDWARE = {
    "architectures", "minimum_physical_hosts_per_architecture",
    "independent_administration_required", "physical_hosts_only",
    "distinct_cpu_models_per_architecture", "vm_or_container_runs_are_bare_metal_evidence",
    "record_fields",
}
_MEASUREMENT = {
    "warmup_runs_per_configuration", "measured_runs_per_configuration",
    "randomized_configuration_order", "randomization_seed", "isolate_benchmark_process",
    "record_actual_openmp_team_size", "do_not_request_more_threads_than_physical_cores",
    "performance_summaries", "uncertainty", "memory_scope",
}
_MEMORY_SCOPE = {
    "process_peak_rss_scope", "per_algorithm_peak_rss_available",
    "per_algorithm_memory_comparison_permitted", "dram_bandwidth_measured", "explanation",
}
_SOURCE_CONTRACT = {
    "input_generation", "layout_names", "values_per_repeat",
    "resident_array_workload_implemented", "pairwise_array_role",
    "memory_bandwidth_claim_permitted", "process_peak_rss_scope",
}
_CORRECTNESS = {
    "exact_oracles", "exact_algorithm_requirement",
    "compensated_algorithm_requirement", "reproducibility_requirement",
}
_COMPILE = {
    "baseline_flags", "rounding_mode", "record_compiler_and_flags",
    "record_fma_support", "fast_math_permitted",
}


def _closed(value: Any, fields: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise BenchmarkProtocolError(f"{label} must be an object")
    unknown, missing = set(value) - fields, fields - set(value)
    if unknown or missing:
        raise BenchmarkProtocolError(
            f"{label} violates the closed contract; unknown={sorted(unknown)}, missing={sorted(missing)}"
        )
    return value


def validate_physical_host_protocol(record: dict[str, Any]) -> dict[str, Any]:
    """Validate protocol identity, source-matched workload counts and evidence limits."""
    _closed(record, _TOP, "protocol")
    if (record["schema_version"] != 1
        or record["protocol_id"] != "NOEMA005-PHYSICAL-HOST-2026-11-30-R2"
        or record["protocol_revision"] != 2
        or record["record_id"] != "NOEMA-2026-078"):
        raise BenchmarkProtocolError("unsupported protocol identity or revision")
    if record["status"] != "preregistered_not_executed" or record["execution_observed"] is not False:
        raise BenchmarkProtocolError("this record is a preregistration, not an execution report")
    for field, width in (("baseline_main_sha", 40), ("baseline_source_blob_sha", 40), ("baseline_source_sha256", 64)):
        value = record[field]
        if not isinstance(value, str) or len(value) != width or not re.fullmatch(r"[0-9a-f]+", value):
            raise BenchmarkProtocolError(f"{field} must be a lowercase hexadecimal digest of length {width}")
    if record["baseline_source_path"] != "scripts/noema005_native_accumulator_benchmark.c":
        raise BenchmarkProtocolError("baseline source path does not identify the pinned native benchmark")

    primary = record["primary_algorithms"]
    expected_primary = {"naive", "pairwise", "neumaier", "long_double", "exact_40_limb"}
    if not isinstance(primary, list) or len(primary) != 5:
        raise BenchmarkProtocolError("primary algorithm matrix is incomplete")
    primary_ids = set()
    for index, item in enumerate(primary):
        alg = _closed(item, _ALGORITHM, f"primary_algorithms[{index}]")
        primary_ids.add(alg["id"])
        if alg["implementation_status"] != "present_in_native_benchmark":
            raise BenchmarkProtocolError("primary algorithms must exist in the pinned native benchmark")
    if primary_ids != expected_primary:
        raise BenchmarkProtocolError("primary algorithm IDs do not match the pinned native benchmark")

    candidates = record["candidate_algorithms"]
    expected_candidates = {"kahan", "gill_moller", "binned_reproducible", "fastaccsum"}
    if not isinstance(candidates, list) or len(candidates) != 4:
        raise BenchmarkProtocolError("candidate algorithm matrix is incomplete")
    candidate_ids = set()
    for index, item in enumerate(candidates):
        candidate = _closed(item, _CANDIDATE, f"candidate_algorithms[{index}]")
        candidate_ids.add(candidate["id"])
        if candidate["implementation_status"] != "not_in_current_native_matrix":
            raise BenchmarkProtocolError("literature candidates must not be presented as implemented")
    if candidate_ids != expected_candidates:
        raise BenchmarkProtocolError("candidate algorithm IDs do not match the preregistered literature set")

    if record["correctness_fixtures"] != ["cancellation", "mixed_exponent", "subnormal_edge", "overflow_rejection"]:
        raise BenchmarkProtocolError("correctness fixture matrix changed")
    if record["performance_workloads"] != ["triplet_order", "grouped_cancellation"]:
        raise BenchmarkProtocolError("active performance workloads must match the two pinned C layouts")
    if record["repeat_counts"] != [349525, 5592405] or record["values_per_repeat"] != 3:
        raise BenchmarkProtocolError("repeat counts must match the source-backed benchmark input generator")
    if record["element_counts"] != [n * record["values_per_repeat"] for n in record["repeat_counts"]]:
        raise BenchmarkProtocolError("element counts must equal repeat_count times VALUES_PER_REPEAT")

    source = _closed(record["source_contract"], _SOURCE_CONTRACT, "source_contract")
    expected_source = {
        "input_generation": "value_at_on_the_fly",
        "layout_names": ["triplet_order", "grouped_cancellation"],
        "values_per_repeat": 3,
        "resident_array_workload_implemented": False,
        "pairwise_array_role": "worker_partial_merge_only",
        "memory_bandwidth_claim_permitted": False,
        "process_peak_rss_scope": "whole_benchmark_process_across_all_cases",
    }
    if source != expected_source:
        raise BenchmarkProtocolError("source contract does not match the pinned C implementation")
    deferred = record["deferred_workloads"]
    if not isinstance(deferred, list) or len(deferred) != 1:
        raise BenchmarkProtocolError("resident-array workload must remain explicitly deferred")
    deferred_item = _closed(deferred[0], {"id", "implementation_status", "reason"}, "deferred_workloads[0]")
    if (deferred_item["id"] != "resident_array"
        or deferred_item["implementation_status"] != "not_implemented_in_pinned_source"
        or not isinstance(deferred_item["reason"], str)
        or len(deferred_item["reason"]) < 80):
        raise BenchmarkProtocolError("resident-array workload must remain explicitly deferred")

    hardware = _closed(record["hardware_requirements"], _HARDWARE, "hardware_requirements")
    if (hardware["architectures"] != ["x86_64", "arm64"]
        or hardware["minimum_physical_hosts_per_architecture"] != 2
        or hardware["independent_administration_required"] is not True
        or hardware["physical_hosts_only"] is not True
        or hardware["distinct_cpu_models_per_architecture"] is not True
        or hardware["vm_or_container_runs_are_bare_metal_evidence"] is not False):
        raise BenchmarkProtocolError("host matrix must require independently administered bare-metal x86-64 and ARM64 systems")
    fields = hardware["record_fields"]
    required_fields = {
        "cpu_model", "physical_cores", "logical_cpus", "numa_topology",
        "cache_hierarchy_sizes_bytes", "last_level_cache_size_bytes", "cache_line_bytes",
        "memory_capacity", "kernel", "governor", "compiler", "compiler_version",
        "openmp_runtime", "cpu_affinity", "virtualization_and_container_status",
    }
    if len(fields) != len(set(fields)) or not required_fields.issubset(fields):
        raise BenchmarkProtocolError("host metadata must include unique CPU, cache, memory and virtualization fields")

    measurement = _closed(record["measurement"], _MEASUREMENT, "measurement")
    if measurement["warmup_runs_per_configuration"] != 5 or measurement["measured_runs_per_configuration"] != 20:
        raise BenchmarkProtocolError("warm-up and measured repetition counts differ from preregistration")
    for flag in ("randomized_configuration_order", "isolate_benchmark_process", "record_actual_openmp_team_size", "do_not_request_more_threads_than_physical_cores"):
        if measurement[flag] is not True:
            raise BenchmarkProtocolError(f"{flag} must be true")
    if "generated_input_elements_per_s" not in measurement["performance_summaries"] or "effective_memory_bandwidth_bytes_per_s" in measurement["performance_summaries"]:
        raise BenchmarkProtocolError("generated-input throughput must not be mislabeled as memory bandwidth")
    memory = _closed(measurement["memory_scope"], _MEMORY_SCOPE, "memory_scope")
    if (memory["process_peak_rss_scope"] != "whole_benchmark_process_across_all_cases"
        or memory["per_algorithm_peak_rss_available"] is not False
        or memory["per_algorithm_memory_comparison_permitted"] is not False
        or memory["dram_bandwidth_measured"] is not False):
        raise BenchmarkProtocolError("memory reporting must remain process-level and must not claim DRAM bandwidth")

    correctness = _closed(record["correctness"], _CORRECTNESS, "correctness")
    if correctness["exact_oracles"] != ["python_fraction_exact_sum", "mpfr_4_2_1"]:
        raise BenchmarkProtocolError("exact correctness oracles must remain Fraction and MPFR 4.2.1")
    compile_contract = _closed(record["compile_contract"], _COMPILE, "compile_contract")
    if compile_contract["fast_math_permitted"] is not False or compile_contract["rounding_mode"] != "FE_TONEAREST":
        raise BenchmarkProtocolError("fast-math must be disabled and round-to-nearest recorded")
    if "-fno-fast-math" not in compile_contract["baseline_flags"] or "-ffp-contract=off" not in compile_contract["baseline_flags"]:
        raise BenchmarkProtocolError("baseline flags must disable fast-math and implicit FMA contraction")

    correctness_configs = len(record["correctness_fixtures"]) * len(primary) * len(record["requested_team_sizes"]) * len(record["openmp_schedules"])
    performance_configs = len(record["performance_workloads"]) * len(record["repeat_counts"]) * len(primary) * len(record["requested_team_sizes"]) * len(record["openmp_schedules"])
    hosts = len(hardware["architectures"]) * hardware["minimum_physical_hosts_per_architecture"]
    total = correctness_configs + performance_configs
    return {
        "protocol_id": record["protocol_id"], "status": record["status"],
        "primary_algorithm_count": len(primary), "candidate_algorithm_count": len(candidates),
        "correctness_configurations_per_host": correctness_configs,
        "performance_configurations_per_host": performance_configs,
        "total_configurations_per_host": total, "minimum_physical_hosts": hosts,
        "measured_runs_per_configuration": measurement["measured_runs_per_configuration"],
        "warmup_runs_per_configuration": measurement["warmup_runs_per_configuration"],
        "minimum_measured_runs_across_all_hosts": total * hosts * measurement["measured_runs_per_configuration"],
        "minimum_warmup_runs_across_all_hosts": total * hosts * measurement["warmup_runs_per_configuration"],
        "element_counts": record["element_counts"],
        "memory_bandwidth_measured": False,
        "per_algorithm_memory_comparison_permitted": False,
        "execution_observed": False,
    }


def verify_native_source_contract(source_text: str, record: dict[str, Any]) -> dict[str, Any]:
    """Fail closed if the C workload names or value-generation contract drift."""
    expected = record["source_contract"]
    match = re.search(r"^#define\s+VALUES_PER_REPEAT\s+(\d+)LL\s*$", source_text, flags=re.MULTILINE)
    if not match or int(match.group(1)) != expected["values_per_repeat"]:
        raise BenchmarkProtocolError("VALUES_PER_REPEAT differs from the frozen source contract")
    layout_match = re.search(
        r'const char \*layouts\[\]\s*=\s*\{\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\};',
        source_text,
    )
    if not layout_match or list(layout_match.groups()) != expected["layout_names"]:
        raise BenchmarkProtocolError("native C layouts differ from the source-aligned protocol")
    if "static double value_at(" not in source_text or "value_at(i, repeats, layout)" not in source_text:
        raise BenchmarkProtocolError("native benchmark no longer generates values through value_at()")
    if "correct = pairwise_array(double_sums, actual)" not in source_text:
        raise BenchmarkProtocolError("pairwise_array is no longer limited to worker-partial merging")
    if "resident_array" in source_text:
        raise BenchmarkProtocolError("resident_array cannot be deferred if it appears in the pinned source without protocol review")
    if "process_peak_rss" not in source_text:
        raise BenchmarkProtocolError("process-level peak RSS output is missing")
    return {
        "values_per_repeat": int(match.group(1)),
        "layout_names": list(layout_match.groups()),
        "input_generation": "value_at_on_the_fly",
        "resident_array_workload_implemented": False,
        "memory_bandwidth_claim_permitted": False,
    }



def verify_native_source_binding(source_bytes: bytes, record: dict[str, Any]) -> dict[str, Any]:
    """Verify the exact Git blob and SHA-256 before checking C workload semantics."""
    header = f"blob {len(source_bytes)}\0".encode("ascii")
    actual_blob_sha = hashlib.sha1(header + source_bytes).hexdigest()
    actual_sha256 = hashlib.sha256(source_bytes).hexdigest()
    if actual_blob_sha != record["baseline_source_blob_sha"]:
        raise BenchmarkProtocolError("native C source Git blob SHA does not match preregistration")
    if actual_sha256 != record["baseline_source_sha256"]:
        raise BenchmarkProtocolError("native C source SHA-256 does not match preregistration")
    try:
        source_text = source_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise BenchmarkProtocolError("native C source is not valid UTF-8") from exc
    contract = verify_native_source_contract(source_text, record)
    return {"git_blob_sha1": actual_blob_sha, "sha256": actual_sha256, **contract}
