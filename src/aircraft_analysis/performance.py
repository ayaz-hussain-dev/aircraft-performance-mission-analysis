from __future__ import annotations

from dataclasses import dataclass
from math import pi, sqrt

from .atmosphere import G0, isa_atmosphere


@dataclass(frozen=True)
class Aircraft:
    name: str
    wing_area_m2: float
    aspect_ratio: float
    oswald_efficiency: float
    cd0: float
    cl_max_clean: float
    cl_max_takeoff: float
    cl_max_landing: float
    max_thrust_n: float
    rolling_friction_coefficient: float = 0.025
    braking_friction_coefficient: float = 0.35

    def __post_init__(self) -> None:
        positive = {
            "wing_area_m2": self.wing_area_m2,
            "aspect_ratio": self.aspect_ratio,
            "oswald_efficiency": self.oswald_efficiency,
            "cl_max_clean": self.cl_max_clean,
            "cl_max_takeoff": self.cl_max_takeoff,
            "cl_max_landing": self.cl_max_landing,
            "max_thrust_n": self.max_thrust_n,
        }
        for name, value in positive.items():
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        if self.cd0 < 0:
            raise ValueError("cd0 cannot be negative")

    @property
    def induced_drag_factor(self) -> float:
        return 1.0 / (pi * self.aspect_ratio * self.oswald_efficiency)

    @property
    def max_lift_to_drag(self) -> float:
        return 1.0 / (2.0 * sqrt(self.cd0 * self.induced_drag_factor))

    @property
    def cl_at_max_lift_to_drag(self) -> float:
        return sqrt(self.cd0 / self.induced_drag_factor)


@dataclass(frozen=True)
class PerformancePoint:
    altitude_m: float
    speed_m_s: float
    mach: float
    dynamic_pressure_pa: float
    lift_coefficient: float
    drag_coefficient: float
    drag_n: float
    lift_to_drag: float
    thrust_available_n: float
    excess_thrust_n: float
    rate_of_climb_m_s: float


def stall_speed(
    mass_kg: float,
    wing_area_m2: float,
    cl_max: float,
    altitude_m: float = 0.0,
    load_factor: float = 1.0,
) -> float:
    if mass_kg <= 0 or wing_area_m2 <= 0 or cl_max <= 0 or load_factor <= 0:
        raise ValueError("mass, wing area, cl_max and load factor must be positive")
    density = isa_atmosphere(altitude_m).density_kg_m3
    return sqrt(
        2.0 * mass_kg * G0 * load_factor / (density * wing_area_m2 * cl_max)
    )


def thrust_available(
    aircraft: Aircraft,
    altitude_m: float,
    lapse_exponent: float = 0.7,
) -> float:
    if lapse_exponent < 0:
        raise ValueError("lapse_exponent cannot be negative")
    sigma = isa_atmosphere(altitude_m).density_ratio
    return aircraft.max_thrust_n * sigma**lapse_exponent


def analyse_performance_point(
    aircraft: Aircraft,
    mass_kg: float,
    altitude_m: float,
    speed_m_s: float,
    load_factor: float = 1.0,
    thrust_lapse_exponent: float = 0.7,
) -> PerformancePoint:
    if mass_kg <= 0 or speed_m_s <= 0 or load_factor <= 0:
        raise ValueError("mass, speed and load factor must be positive")

    atmosphere = isa_atmosphere(altitude_m)
    q = 0.5 * atmosphere.density_kg_m3 * speed_m_s**2
    lift_required = mass_kg * G0 * load_factor
    cl = lift_required / (q * aircraft.wing_area_m2)
    cd = aircraft.cd0 + aircraft.induced_drag_factor * cl**2
    drag = q * aircraft.wing_area_m2 * cd
    available = thrust_available(
        aircraft, altitude_m, lapse_exponent=thrust_lapse_exponent
    )
    excess = available - drag
    rate_of_climb = excess * speed_m_s / (mass_kg * G0)

    return PerformancePoint(
        altitude_m=altitude_m,
        speed_m_s=speed_m_s,
        mach=speed_m_s / atmosphere.speed_of_sound_m_s,
        dynamic_pressure_pa=q,
        lift_coefficient=cl,
        drag_coefficient=cd,
        drag_n=drag,
        lift_to_drag=cl / cd,
        thrust_available_n=available,
        excess_thrust_n=excess,
        rate_of_climb_m_s=rate_of_climb,
    )


def takeoff_ground_roll(
    aircraft: Aircraft,
    mass_kg: float,
    altitude_m: float = 0.0,
    thrust_fraction: float = 1.0,
    rotation_factor: float = 1.2,
) -> float:
    """Estimate take-off ground roll using average acceleration.

    This deliberately simple model is intended for preliminary comparison, not
    certification analysis. It includes aerodynamic drag and rolling friction
    evaluated at 70% of rotation speed.
    """

    if not 0 < thrust_fraction <= 1.0:
        raise ValueError("thrust_fraction must be between 0 and 1")
    if rotation_factor <= 1.0:
        raise ValueError("rotation_factor must be greater than 1")

    atmosphere = isa_atmosphere(altitude_m)
    weight = mass_kg * G0
    stall = stall_speed(
        mass_kg, aircraft.wing_area_m2, aircraft.cl_max_takeoff, altitude_m
    )
    rotation_speed = rotation_factor * stall
    representative_speed = 0.7 * rotation_speed
    q = 0.5 * atmosphere.density_kg_m3 * representative_speed**2

    cl_ground = 0.7 * aircraft.cl_max_takeoff
    lift = q * aircraft.wing_area_m2 * cl_ground
    cd_ground = aircraft.cd0 + aircraft.induced_drag_factor * cl_ground**2 + 0.02
    drag = q * aircraft.wing_area_m2 * cd_ground
    rolling_resistance = aircraft.rolling_friction_coefficient * max(
        0.0, weight - lift
    )
    thrust = thrust_available(aircraft, altitude_m) * thrust_fraction
    acceleration = (thrust - drag - rolling_resistance) / mass_kg
    if acceleration <= 0:
        raise ValueError("available thrust is insufficient for positive acceleration")
    return rotation_speed**2 / (2.0 * acceleration)


def landing_ground_roll(
    aircraft: Aircraft,
    mass_kg: float,
    altitude_m: float = 0.0,
    approach_factor: float = 1.3,
    reverse_thrust_n: float = 0.0,
) -> float:
    if approach_factor <= 1.0:
        raise ValueError("approach_factor must be greater than 1")
    if reverse_thrust_n < 0:
        raise ValueError("reverse_thrust_n cannot be negative")

    atmosphere = isa_atmosphere(altitude_m)
    weight = mass_kg * G0
    stall = stall_speed(
        mass_kg, aircraft.wing_area_m2, aircraft.cl_max_landing, altitude_m
    )
    touchdown_speed = approach_factor * stall
    representative_speed = 0.7 * touchdown_speed
    q = 0.5 * atmosphere.density_kg_m3 * representative_speed**2
    cl_ground = 0.35 * aircraft.cl_max_landing
    lift = q * aircraft.wing_area_m2 * cl_ground
    cd_ground = aircraft.cd0 + aircraft.induced_drag_factor * cl_ground**2 + 0.06
    drag = q * aircraft.wing_area_m2 * cd_ground
    braking = aircraft.braking_friction_coefficient * max(0.0, weight - lift)
    deceleration = (braking + drag + reverse_thrust_n) / mass_kg
    return touchdown_speed**2 / (2.0 * deceleration)
