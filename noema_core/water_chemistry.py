"""Unit-safe nitrate basis conversion for AquaSignal research metadata.

This module only converts reporting basis for nitrate in mg/L. It does not
compare water matrices, apply a regulatory threshold, classify potability, or
make a public-health decision.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum
from math import isfinite
from typing import Any

# The current WHO consolidated edition (2026-06-17) retains the nitrate
# conversion factor 1 mg/L as nitrate ion = 0.226 mg/L as nitrate-nitrogen;
# its fact sheet still states an assessment date of 2016. The published factor
# is rounded, so preserve source basis/precision and never use this conversion
# alone for a near-threshold legal/compliance decision.
NO3_TO_NO3_N_FACTOR = Decimal("0.226")


class WaterChemistryError(ValueError):
    """Invalid water-chemistry value or reporting basis."""


class NitrateBasis(str, Enum):
    NO3 = "NO3"
    NO3_N = "NO3-N"


@dataclass(frozen=True)
class NitrateConcentration:
    """Nitrate concentration with explicit matrix, unit and reporting basis."""

    value: Decimal | int | float
    basis: NitrateBasis | str
    matrix: str
    unit: str = "mg/L"

    def __post_init__(self) -> None:
        raw = self.value
        if isinstance(raw, bool) or not isinstance(raw, (Decimal, int, float)):
            raise WaterChemistryError("value must be a Decimal, integer or finite float")
        if isinstance(raw, float) and not isfinite(raw):
            raise WaterChemistryError("value must be finite")
        try:
            value = raw if isinstance(raw, Decimal) else Decimal(str(raw))
        except (InvalidOperation, ValueError) as exc:
            raise WaterChemistryError("value cannot be represented as a Decimal") from exc
        if not value.is_finite():
            raise WaterChemistryError("value must be finite")
        if value < 0:
            raise WaterChemistryError("nitrate concentration cannot be negative")

        try:
            basis = self.basis if isinstance(self.basis, NitrateBasis) else NitrateBasis(self.basis)
        except (TypeError, ValueError) as exc:
            raise WaterChemistryError("basis must be NO3 or NO3-N") from exc

        if not isinstance(self.matrix, str) or not self.matrix.strip():
            raise WaterChemistryError("matrix must be a non-empty string")
        if self.unit != "mg/L":
            raise WaterChemistryError("only mg/L is supported; convert units separately")

        object.__setattr__(self, "value", value)
        object.__setattr__(self, "basis", basis)


def convert_nitrate_basis(
    measurement: NitrateConcentration,
    target_basis: NitrateBasis | str,
) -> NitrateConcentration:
    """Convert NO3 <-> NO3-N while preserving the declared water matrix.

    The factor is rounded by the cited WHO source. This function intentionally
    does not compare groundwater, surface-water, bottled-water or drinking-
    water matrices, and it never applies a regulatory or health threshold.
    """
    if not isinstance(measurement, NitrateConcentration):
        raise WaterChemistryError("measurement must be a NitrateConcentration")
    try:
        target = target_basis if isinstance(target_basis, NitrateBasis) else NitrateBasis(target_basis)
    except (TypeError, ValueError) as exc:
        raise WaterChemistryError("target_basis must be NO3 or NO3-N") from exc

    if measurement.basis is target:
        return measurement
    if measurement.basis is NitrateBasis.NO3 and target is NitrateBasis.NO3_N:
        converted = measurement.value * NO3_TO_NO3_N_FACTOR
    else:
        converted = measurement.value / NO3_TO_NO3_N_FACTOR

    return NitrateConcentration(
        value=converted,
        basis=target,
        matrix=measurement.matrix,
        unit=measurement.unit,
    )

@dataclass(frozen=True)
class NitrateConversionResult:
    """A conversion together with immutable source and target measurements.

    Keeping both measurements prevents a caller from silently losing the
    source-native value/basis when a normalized value is used downstream.
    The published factor is rounded and is not a legal threshold calculator.
    """

    source: NitrateConcentration
    converted: NitrateConcentration
    factor: Decimal
    operation: str
    factor_source_id: str
    factor_is_rounded: bool

    def __post_init__(self) -> None:
        if not isinstance(self.source, NitrateConcentration) or not isinstance(self.converted, NitrateConcentration):
            raise WaterChemistryError("source and converted must be NitrateConcentration values")
        if self.source.matrix != self.converted.matrix or self.source.unit != self.converted.unit:
            raise WaterChemistryError("conversion must preserve matrix and unit")
        if not isinstance(self.factor, Decimal) or not self.factor.is_finite() or self.factor <= 0:
            raise WaterChemistryError("conversion factor must be a positive finite Decimal")
        if not isinstance(self.factor_source_id, str) or not self.factor_source_id.strip():
            raise WaterChemistryError("factor_source_id must be non-empty")
        if type(self.factor_is_rounded) is not bool:
            raise WaterChemistryError("factor_is_rounded must be boolean")
        if self.source.basis is self.converted.basis:
            if self.operation != "identity" or self.factor != Decimal("1") or self.factor_is_rounded:
                raise WaterChemistryError("same-basis conversion must be an exact identity")
            if self.converted != self.source or self.factor_source_id != "NOEMA-IDENTITY":
                raise WaterChemistryError("identity result must preserve the exact source measurement")
        elif self.source.basis is NitrateBasis.NO3 and self.converted.basis is NitrateBasis.NO3_N:
            if self.operation != "multiply" or self.factor != NO3_TO_NO3_N_FACTOR or not self.factor_is_rounded:
                raise WaterChemistryError("NO3 to NO3-N conversion metadata is inconsistent")
            if self.converted.value != self.source.value * self.factor:
                raise WaterChemistryError("converted value does not match source multiplied by factor")
            if self.factor_source_id != "WHO-GDWQ-2026-NITRATE-FACTOR-0.226":
                raise WaterChemistryError("unsupported factor source identifier")
        elif self.source.basis is NitrateBasis.NO3_N and self.converted.basis is NitrateBasis.NO3:
            if self.operation != "divide" or self.factor != NO3_TO_NO3_N_FACTOR or not self.factor_is_rounded:
                raise WaterChemistryError("NO3-N to NO3 conversion metadata is inconsistent")
            if self.converted.value != self.source.value / self.factor:
                raise WaterChemistryError("converted value does not match source divided by factor")
            if self.factor_source_id != "WHO-GDWQ-2026-NITRATE-FACTOR-0.226":
                raise WaterChemistryError("unsupported factor source identifier")
        else:
            raise WaterChemistryError("unsupported nitrate conversion direction")


def convert_nitrate_basis_with_provenance(
    measurement: NitrateConcentration,
    target_basis: NitrateBasis | str,
) -> NitrateConversionResult:
    """Convert nitrate while retaining the immutable source value and basis.

    WHO's published 0.226 factor is rounded. The returned record stores the
    factor and whether it was multiplied or divided; it does not upgrade
    precision, resolve a disputed source basis, compare water matrices, or
    make a legal/health classification.
    """
    converted = convert_nitrate_basis(measurement, target_basis)
    if measurement.basis is converted.basis:
        return NitrateConversionResult(
            source=measurement,
            converted=converted,
            factor=Decimal("1"),
            operation="identity",
            factor_source_id="NOEMA-IDENTITY",
            factor_is_rounded=False,
        )
    return NitrateConversionResult(
        source=measurement,
        converted=converted,
        factor=NO3_TO_NO3_N_FACTOR,
        operation="multiply" if measurement.basis is NitrateBasis.NO3 else "divide",
        factor_source_id="WHO-GDWQ-2026-NITRATE-FACTOR-0.226",
        factor_is_rounded=True,
    )

