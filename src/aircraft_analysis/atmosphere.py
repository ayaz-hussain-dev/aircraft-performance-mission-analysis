from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

GAMMA_AIR = 1.4
R_AIR = 287.05287
G0 = 9.80665
T0 = 288.15
P0 = 101325.0
RHO0 = 1.225
LAPSE_TROPOSPHERE = -0.0065


@dataclass(frozen=True)
class AtmosphereState:
    altitude_m: float
    temperature_k: float
    pressure_pa: float
    density_kg_m3: float
    speed_of_sound_m_s: float
    dynamic_viscosity_pa_s: float

    @property
    def density_ratio(self) -> float:
        return self.density_kg_m3 / RHO0


def _sutherland_viscosity(temperature_k: float) -> float:
    reference_mu = 1.716e-5
    reference_temperature = 273.15
    sutherland_constant = 110.4
    return (
        reference_mu
        * (temperature_k / reference_temperature) ** 1.5
        * (reference_temperature + sutherland_constant)
        / (temperature_k + sutherland_constant)
    )


def isa_atmosphere(altitude_m: float) -> AtmosphereState:
    """Return ISA conditions from -500 m to 20 km geopotential altitude.

    The implementation covers the troposphere and the lower isothermal
    stratosphere. This is sufficient for conventional subsonic transport
    performance studies.
    """

    if not -500.0 <= altitude_m <= 20_000.0:
        raise ValueError("altitude_m must be between -500 and 20,000 m")

    if altitude_m <= 11_000.0:
        temperature = T0 + LAPSE_TROPOSPHERE * altitude_m
        pressure = P0 * (temperature / T0) ** (
            -G0 / (LAPSE_TROPOSPHERE * R_AIR)
        )
    else:
        temperature_11 = T0 + LAPSE_TROPOSPHERE * 11_000.0
        pressure_11 = P0 * (temperature_11 / T0) ** (
            -G0 / (LAPSE_TROPOSPHERE * R_AIR)
        )
        temperature = temperature_11
        pressure = pressure_11 * math_exp(
            -G0 * (altitude_m - 11_000.0) / (R_AIR * temperature)
        )

    density = pressure / (R_AIR * temperature)
    speed_of_sound = sqrt(GAMMA_AIR * R_AIR * temperature)
    viscosity = _sutherland_viscosity(temperature)

    return AtmosphereState(
        altitude_m=altitude_m,
        temperature_k=temperature,
        pressure_pa=pressure,
        density_kg_m3=density,
        speed_of_sound_m_s=speed_of_sound,
        dynamic_viscosity_pa_s=viscosity,
    )


def math_exp(value: float) -> float:
    # Kept as a small wrapper to make the atmospheric equations easy to test.
    from math import exp

    return exp(value)
