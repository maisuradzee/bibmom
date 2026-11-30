"""Validate a preregistered physical-host protocol without implying execution."""
from __future__ import annotations

import re
from typing import Any


class BenchmarkProtocolError(ValueError):
    """Raised when the preregistration contract is incomplete or overclaims evidence."""


_TOP = {
    "schema_version", "protocol_id", "record_id", "snapshot_date", "status",
    "baseline_main_sha", "baseline_source_path", "baseline_source_blob_sha",
    "baseline_source_sha256", "research_question", "primary_algorithms",
    "candidate_algorithms", "correctness_fixtures", "performance_workloads",
    "input_sizes", "requested_team_sizes", "openmp_schedules",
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
    "performance_summaries", "uncertainty",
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
    unknown = set(value) - fields
    missing = fields - set(value)
    if unknown or missing:
        raise BenchmarkProtocolError(
            f"{label} violates the closed contract; unknown={sorted(unknown)}, missing={sorted(missing)}"
        )
    return value


def validate_physical_host_protocol(record: dict[str, Any]) -> dict[str, Any]:
    """Validate the frozen protocol and return deterministic configuration counts."""
    _closed(record, _TOP, "protocol")
    if record.get("schema_version") != 1 or record.get("protocol_id") != "NOEMA005-PHYSICAL-HOST-2026-11-30":
        raise BenchmarkProtocolError("unsupported protocol identity or schema version")
    if record.get("record_id") != "NOEMA-2026-078" or record.get("status") != "preregistered_not_executed":
        raise BenchmarkProtocolError("protocol must remain Preliminary and not executed")
    if record.get("execution_observed") is not False:
        raise BenchmarkProtocolError("this record is a preregistration, not an execution report")
    for field, width in (("baseline_main_sha", 40), ("baseline_source_blob_sha", 40), ("baseline_source_sha256", 64)):
        value = record.get(field)
        if not isinstance(value, str) or len(value) != width or not re.fullmatch(r"[0-9a-f]+", value):
            raise BenchmarkProtocolError(f"{field} must be a lowercase hexadecimal digest of length {width}")
    if record.get("baseline_source_path") != "scripts/noema005_native_accumulator_benchmark.c":
        raise BenchmarkProtocolError("baseline source path does not identify the pinned native benchmark")

    primary = record.get("primary_algorithms")
    expected_primary = {"naive", "pairwise", "neumaier", "long_double", "exact_40_limb"}
    if not isinstance(primary, list) or len(primary) != len(expected_primary):
        raise BenchmarkProtocolError("primary algorithm matrix is incomplete")
    primary_ids = set()
    for index, item in enumerate(primary):
        algorithm = _closed(item, _ALGORITHM, f"primary_algorithms[{index}]")
        primary_ids.add(algorithm["id"])
        if algorithm["implementation_status"] != "present_in_native_benchmark":
            raise BenchmarkProtocolError("primary algorithms must exist in the pinned native benchmark")
    if primary_ids != expected_primary:
        raise BenchmarkProtocolError("primary algorithm IDs do not match the pinned native benchmark")

    candidates = record.get("candidate_algorithms")
    expected_candidates = {"kahan", "gill_moller", "binned_reproducible", "fastaccsum"}
    if not isinstance(candidates, list) or len(candidates) != len(expected_candidates):
        raise BenchmarkProtocolError("candidate algorithm matrix is incomplete")
    candidate_ids = set()
    for index, item in enumerate(candidates):
        candidate = _closed(item, _CANDIDATE, f"candidate_algorithms[{index}]")
        candidate_ids.add(candidate["id"])
        if candidate["implementation_status"] != "not_in_current_native_matrix":
            raise BenchmarkProtocolError("literature candidates must not be presented as implemented")
    if candidate_ids != expected_candidates:
        raise BenchmarkProtocolError("candidate algorithm IDs do not match the preregistered literature set")

    hardware = _closed(record.get("hardware_requirements"), _HARDWARE, "hardware_requirements")
    if hardware != {
        "architectures": ["x86_64", "arm64"],
        "minimum_physical_hosts_per_architecture": 2,
        "independent_administration_required": True,
        "physical_hosts_only": True,
        "distinct_cpu_models_per_architecture": True,
        "vm_or_container_runs_are_bare_metal_evidence": False,
        "record_fields": hardware["record_fields"],
    }:
        raise BenchmarkProtocolError("host matrix must require independently administered bare-metal x86-64 and ARM64 systems")
    if len(hardware["record_fields"]) < 10 or len(set(hardware["record_fields"])) != len(hardware["record_fields"]):
        raise BenchmarkProtocolError("hardware metadata fields must be unique and sufficiently complete")

    measurement = _closed(record.get("measurement"), _MEASUREMENT, "measurement")
    if measurement["warmup_runs_per_configuration"] != 5 or measurement["measured_runs_per_configuration"] != 20:
        raise BenchmarkProtocolError("warm-up and measured repetition counts differ from preregistration")
    if measurement["randomized_configuration_order"] is not True or measurement["isolate_benchmark_process"] is not True:
        raise BenchmarkProtocolError("configuration order must be randomized and runs isolated")
    if measurement["record_actual_openmp_team_size"] is not True or measurement["do_not_request_more_threads_than_physical_cores"] is not True:
        raise BenchmarkProtocolError("actual OpenMP team size and physical-core cap are mandatory")

    correctness = _closed(record.get("correctness"), _CORRECTNESS, "correctness")
    if correctness["exact_oracles"] != ["python_fraction_exact_sum", "mpfr_4_2_1"]:
        raise BenchmarkProtocolError("exact correctness oracles must remain Fraction and MPFR 4.2.1")
    compile_contract = _closed(record.get("compile_contract"), _COMPILE, "compile_contract")
    if compile_contract["fast_math_permitted"] is not False or compile_contract["rounding_mode"] != "FE_TONEAREST":
        raise BenchmarkProtocolError("fast-math must be disabled and round-to-nearest recorded")
    if "-fno-fast-math" not in compile_contract["baseline_flags"] or "-ffp-contract=off" not in compile_contract["baseline_flags"]:
        raise BenchmarkProtocolError("baseline flags must disable fast-math and implicit FMA contraction")

    correctness_configs = (
        len(record["correctness_fixtures"]) * len(primary) *
        len(record["requested_team_sizes"]) * len(record["openmp_schedules"])
    )
    performance_configs = (
        len(record["performance_workloads"]) * len(record["input_sizes"]) * len(primary) *
        len(record["requested_team_sizes"]) * len(record["openmp_schedules"])
    )
    return {
        "protocol_id": record["protocol_id"],
        "status": record["status"],
        "primary_algorithm_count": len(primary),
        "candidate_algorithm_count": len(candidates),
        "correctness_configurations_per_host": correctness_configs,
        "performance_configurations_per_host": performance_configs,
        "total_configurations_per_host": correctness_configs + performance_configs,
        "minimum_physical_hosts": len(hardware["architectures"]) * hardware["minimum_physical_hosts_per_architecture"],
        "measured_runs_per_configuration": measurement["measured_runs_per_configuration"],
        "warmup_runs_per_configuration": measurement["warmup_runs_per_configuration"],
        "minimum_measured_runs_across_all_hosts": (
            (correctness_configs + performance_configs)
            * len(hardware["architectures"])
            * hardware["minimum_physical_hosts_per_architecture"]
            * measurement["measured_runs_per_configuration"]
        ),
        "execution_observed": False,
    }
