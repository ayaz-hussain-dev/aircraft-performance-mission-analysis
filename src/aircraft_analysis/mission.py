from __future__ import annotations

from dataclasses import dataclass
from math import exp, log

from .atmosphere import G0
from .performance import Aircraft


@dataclass(frozen=True)
class MissionResult:
    initial_mass_kg: float
    final_mass_kg: float
    fuel_burn_kg: float
    reserve_fuel_kg: float
    cruise_range_km: float
    cruise_time_min: float
    segment_masses_kg: dict[str, float]
    feasible: bool


def breguet_jet_range_m(
    initial_mass_kg: float,
    final_mass_kg: float,
    speed_m_s: float,
    lift_to_drag: float,
    tsfc_kg_per_n_s: float,
) -> float:
    if not initial_mass_kg > final_mass_kg > 0:
        raise ValueError("initial mass must be greater than final mass and both positive")
    if speed_m_s <= 0 or lift_to_drag <= 0 or tsfc_kg_per_n_s <= 0:
        raise ValueError("speed, lift-to-drag ratio and TSFC must be positive")
    return speed_m_s / (G0 * tsfc_kg_per_n_s) * lift_to_drag * log(
        initial_mass_kg / final_mass_kg
    )


def cruise_fuel_required_kg(
    initial_mass_kg: float,
    range_m: float,
    speed_m_s: float,
    lift_to_drag: float,
    tsfc_kg_per_n_s: float,
) -> float:
    if initial_mass_kg <= 0 or range_m < 0:
        raise ValueError("initial mass must be positive and range non-negative")
    if speed_m_s <= 0 or lift_to_drag <= 0 or tsfc_kg_per_n_s <= 0:
        raise ValueError("speed, lift-to-drag ratio and TSFC must be positive")
    mass_ratio = exp(
        range_m * G0 * tsfc_kg_per_n_s / (speed_m_s * lift_to_drag)
    )
    final_mass = initial_mass_kg / mass_ratio
    return initial_mass_kg - final_mass


def loiter_fuel_required_kg(
    initial_mass_kg: float,
    endurance_s: float,
    lift_to_drag: float,
    tsfc_kg_per_n_s: float,
) -> float:
    if initial_mass_kg <= 0 or endurance_s < 0:
        raise ValueError("initial mass must be positive and endurance non-negative")
    if lift_to_drag <= 0 or tsfc_kg_per_n_s <= 0:
        raise ValueError("lift-to-drag ratio and TSFC must be positive")
    mass_ratio = exp(endurance_s * G0 * tsfc_kg_per_n_s / lift_to_drag)
    final_mass = initial_mass_kg / mass_ratio
    return initial_mass_kg - final_mass


def analyse_mission(
    aircraft: Aircraft,
    *,
    operating_empty_mass_kg: float,
    payload_kg: float,
    fuel_mass_kg: float,
    cruise_range_km: float,
    cruise_speed_m_s: float,
    cruise_lift_to_drag: float | None,
    tsfc_kg_per_n_s: float,
    taxi_fuel_kg: float = 150.0,
    climb_fuel_fraction: float = 0.015,
    descent_fuel_fraction: float = 0.003,
    reserve_loiter_min: float = 30.0,
) -> MissionResult:
    values = [
        operating_empty_mass_kg,
        payload_kg,
        fuel_mass_kg,
        cruise_speed_m_s,
        tsfc_kg_per_n_s,
    ]
    if any(value <= 0 for value in values):
        raise ValueError("masses, speed and TSFC must be positive")
    if cruise_range_km < 0 or taxi_fuel_kg < 0 or reserve_loiter_min < 0:
        raise ValueError("range, taxi fuel and reserve time cannot be negative")
    if not 0 <= climb_fuel_fraction < 1 or not 0 <= descent_fuel_fraction < 1:
        raise ValueError("fuel fractions must be between 0 and 1")

    ld = cruise_lift_to_drag or aircraft.max_lift_to_drag
    initial_mass = operating_empty_mass_kg + payload_kg + fuel_mass_kg
    mass = initial_mass
    masses: dict[str, float] = {"ramp": mass}

    mass -= taxi_fuel_kg
    masses["takeoff"] = mass

    climb_burn = mass * climb_fuel_fraction
    mass -= climb_burn
    masses["top_of_climb"] = mass

    cruise_burn = cruise_fuel_required_kg(
        mass,
        cruise_range_km * 1000.0,
        cruise_speed_m_s,
        ld,
        tsfc_kg_per_n_s,
    )
    mass -= cruise_burn
    masses["top_of_descent"] = mass

    descent_burn = mass * descent_fuel_fraction
    mass -= descent_burn
    masses["landing"] = mass

    reserve_burn = loiter_fuel_required_kg(
        mass,
        reserve_loiter_min * 60.0,
        ld,
        tsfc_kg_per_n_s,
    )
    masses["after_reserve"] = mass - reserve_burn

    trip_burn = taxi_fuel_kg + climb_burn + cruise_burn + descent_burn
    feasible = trip_burn + reserve_burn <= fuel_mass_kg
    final_mass = initial_mass - trip_burn

    return MissionResult(
        initial_mass_kg=initial_mass,
        final_mass_kg=final_mass,
        fuel_burn_kg=trip_burn,
        reserve_fuel_kg=reserve_burn,
        cruise_range_km=cruise_range_km,
        cruise_time_min=cruise_range_km * 1000.0 / cruise_speed_m_s / 60.0,
        segment_masses_kg=masses,
        feasible=feasible,
    )
