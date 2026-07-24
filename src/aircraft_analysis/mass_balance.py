from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class MassItem:
    name: str
    mass_kg: float
    arm_m: float

    def __post_init__(self) -> None:
        if self.mass_kg < 0:
            raise ValueError("mass cannot be negative")


@dataclass(frozen=True)
class CGEnvelope:
    """Piecewise-linear CG limits defined by (mass, forward, aft) points."""

    points: tuple[tuple[float, float, float], ...]

    def __post_init__(self) -> None:
        if len(self.points) < 2:
            raise ValueError("at least two envelope points are required")
        masses = [point[0] for point in self.points]
        if masses != sorted(masses):
            raise ValueError("envelope points must be sorted by mass")
        for mass, forward, aft in self.points:
            if mass <= 0 or forward >= aft:
                raise ValueError("invalid envelope point")

    def limits_at(self, mass_kg: float) -> tuple[float, float]:
        if not self.points[0][0] <= mass_kg <= self.points[-1][0]:
            raise ValueError("mass is outside the envelope mass range")

        for left, right in zip(self.points, self.points[1:]):
            m1, f1, a1 = left
            m2, f2, a2 = right
            if m1 <= mass_kg <= m2:
                fraction = (mass_kg - m1) / (m2 - m1)
                forward = f1 + fraction * (f2 - f1)
                aft = a1 + fraction * (a2 - a1)
                return forward, aft
        raise RuntimeError("failed to interpolate envelope")


@dataclass(frozen=True)
class MassBalanceResult:
    total_mass_kg: float
    total_moment_kg_m: float
    cg_arm_m: float
    forward_limit_m: float | None
    aft_limit_m: float | None
    within_envelope: bool | None


def calculate_mass_balance(
    items: Iterable[MassItem],
    envelope: CGEnvelope | None = None,
) -> MassBalanceResult:
    item_list = list(items)
    if not item_list:
        raise ValueError("at least one mass item is required")

    total_mass = sum(item.mass_kg for item in item_list)
    if total_mass <= 0:
        raise ValueError("total mass must be positive")
    total_moment = sum(item.mass_kg * item.arm_m for item in item_list)
    cg = total_moment / total_mass

    if envelope is None:
        return MassBalanceResult(
            total_mass_kg=total_mass,
            total_moment_kg_m=total_moment,
            cg_arm_m=cg,
            forward_limit_m=None,
            aft_limit_m=None,
            within_envelope=None,
        )

    forward, aft = envelope.limits_at(total_mass)
    return MassBalanceResult(
        total_mass_kg=total_mass,
        total_moment_kg_m=total_moment,
        cg_arm_m=cg,
        forward_limit_m=forward,
        aft_limit_m=aft,
        within_envelope=forward <= cg <= aft,
    )
