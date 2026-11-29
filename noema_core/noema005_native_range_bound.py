"""Reproduce the static range bound for the NOEMA-005 native exact accumulator."""
from __future__ import annotations

from fractions import Fraction


def derive_range_bound(snapshot: dict) -> dict:
    constants = snapshot["source_code"]["constants"]
    arithmetic = snapshot["arithmetic"]
    limbs = constants["exact_limbs"]
    limb_bits = constants["limb_bits"]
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
