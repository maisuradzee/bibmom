"""Source-bound static range proof for the NOEMA-005 native exact accumulator."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path


_SOURCE_CONTRACT = {
    "repeat_cap_macro": "MAX_REPEAT_COUNT",
    "values_per_repeat_macro": "VALUES_PER_REPEAT",
    "repeat_cap_guard": "repeats > MAX_REPEAT_COUNT",
    "count_expression": "VALUES_PER_REPEAT * repeats",
    "triplet_index_expression": "i % VALUES_PER_REPEAT",
}


def git_blob_sha1(content: bytes) -> str:
    """Return the SHA-1 Git uses for a blob containing these exact bytes."""
    header = f"blob {len(content)}\\0".encode("ascii")
    return hashlib.sha1(header + content).hexdigest()


def verify_source_binding(snapshot: dict, source_path: Path) -> dict:
    """Fail closed unless the frozen proof is bound to the exact C source contract."""
    source_bytes = Path(source_path).read_bytes()
    actual_blob_sha = git_blob_sha1(source_bytes)
    source_record = snapshot["source_code"]
    expected_blob_sha = source_record["blob_sha"]
    if actual_blob_sha != expected_blob_sha:
        raise ValueError(
            f"native C source Git blob SHA mismatch: expected {expected_blob_sha}, "
            f"got {actual_blob_sha}"
        )

    source_text = source_bytes.decode("utf-8")
    constants = source_record["constants"]
    patterns = {
        "exact_limbs": r"^#define\\s+EXACT_LIMBS\\s+(\\d+)\\s*$",
        "max_repeat_count": r"^#define\\s+MAX_REPEAT_COUNT\\s+(\\d+)LL\\s*$",
        "values_per_repeat": r"^#define\\s+VALUES_PER_REPEAT\\s+(\\d+)LL\\s*$",
    }
    parsed = {}
    for key, pattern in patterns.items():
        matches = re.findall(pattern, source_text, flags=re.MULTILINE)
        if len(matches) != 1:
            raise ValueError(f"native C source must define {key} exactly once")
        parsed[key] = int(matches[0])
        if parsed[key] != constants[key]:
            raise ValueError(
                f"native C source {key}={parsed[key]} does not match frozen "
                f"proof constant {constants[key]}"
            )

    if source_record.get("source_contract") != _SOURCE_CONTRACT:
        raise ValueError("frozen source_contract does not match the verified C contract")
    required_expressions = {
        "repeat_cap_guard": r"repeats\\s*>\\s*MAX_REPEAT_COUNT",
        "count_expression": (
            r"long long\\s+count\\s*=\\s*VALUES_PER_REPEAT\\s*\\*\\s*repeats\\s*;"
        ),
        "triplet_index_expression": (
            r"switch\\s*\\(\\s*i\\s*%\\s*VALUES_PER_REPEAT\\s*\\)"
        ),
    }
    for label, pattern in required_expressions.items():
        if re.search(pattern, source_text) is None:
            raise ValueError(f"native C source no longer satisfies {label}")

    return {
        "git_blob_sha1": actual_blob_sha,
        "exact_limbs": parsed["exact_limbs"],
        "max_repeat_count": parsed["max_repeat_count"],
        "values_per_repeat": parsed["values_per_repeat"],
        "repeat_cap_guard_verified": True,
        "count_expression_verified": True,
        "triplet_index_expression_verified": True,
    }


def derive_range_bound(snapshot: dict) -> dict:
    constants = snapshot["source_code"]["constants"]
    arithmetic = snapshot["arithmetic"]
    limbs = constants["exact_limbs"]
    limb_bits = constants["limb_bits"]
    if type(limbs) is not int or limbs < 1 or type(limb_bits) is not int or limb_bits < 1:
        raise ValueError("limb geometry must contain positive integers")
    if type(constants["max_repeat_count"]) is not int or constants["max_repeat_count"] < 1:
        raise ValueError("max_repeat_count must be a positive integer")
    if type(constants["values_per_repeat"]) is not int or constants["values_per_repeat"] < 1:
        raise ValueError("values_per_repeat must be a positive integer")

    accumulator_bits = limbs * limb_bits
    if accumulator_bits != arithmetic["accumulator_bits"]:
        raise ValueError("limb geometry does not match the frozen arithmetic record")

    max_repeats = constants["max_repeat_count"]
    elements = max_repeats * constants["values_per_repeat"]
    max_finite_scaled = ((1 << 53) - 1) << 2045
    signed_positive_limit = (1 << (accumulator_bits - 1)) - 1

    elements_below_2_42 = elements < (1 << 42)
    finite_scaled_below_2_2098 = max_finite_scaled < (1 << 2098)
    general_sum_below_2_2140 = elements * max_finite_scaled < (1 << 2140)
    general_sum_below_signed_limit = elements * max_finite_scaled < signed_positive_limit

    fixture_abs_sum_below_2_95 = elements * (1 << 53) < (1 << 95)
    return {
        "max_elements_less_than_2_pow_42": elements_below_2_42,
        "max_finite_scaled_integer_less_than_2_pow_2098": finite_scaled_below_2_2098,
        "absolute_sum_less_than_2_pow_2140": general_sum_below_2_2140,
        "absolute_sum_less_than_signed_positive_limit": general_sum_below_signed_limit,
        "general_margin_bits": 2559 - 2140,
        "current_fixture_absolute_sum_less_than_2_pow_95": fixture_abs_sum_below_2_95,
        "current_fixture_margin_bits": 2559 - 95,
        "overflow_checks_still_required_for_unbounded_reuse": True,
        "physical_benchmark_performed": False,
        "independent_host_replication_performed": False,
    }
