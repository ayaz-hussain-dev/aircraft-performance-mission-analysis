from __future__ import annotations

import json
from pathlib import Path

from .mass_balance import CGEnvelope, MassItem
from .performance import Aircraft


def load_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_aircraft(path: str | Path) -> tuple[Aircraft, dict]:
    data = load_json(path)
    aircraft_data = data["aircraft"]
    aircraft = Aircraft(
        name=aircraft_data["name"],
        wing_area_m2=float(aircraft_data["wing_area_m2"]),
        aspect_ratio=float(aircraft_data["aspect_ratio"]),
        oswald_efficiency=float(aircraft_data["oswald_efficiency"]),
        cd0=float(aircraft_data["cd0"]),
        cl_max_clean=float(aircraft_data["cl_max_clean"]),
        cl_max_takeoff=float(aircraft_data["cl_max_takeoff"]),
        cl_max_landing=float(aircraft_data["cl_max_landing"]),
        max_thrust_n=float(aircraft_data["max_thrust_n"]),
        rolling_friction_coefficient=float(
            aircraft_data.get("rolling_friction_coefficient", 0.025)
        ),
        braking_friction_coefficient=float(
            aircraft_data.get("braking_friction_coefficient", 0.35)
        ),
    )
    return aircraft, data


def load_mass_items(data: dict) -> list[MassItem]:
    return [
        MassItem(
            name=item["name"],
            mass_kg=float(item["mass_kg"]),
            arm_m=float(item["arm_m"]),
        )
        for item in data.get("mass_items", [])
    ]


def load_envelope(data: dict) -> CGEnvelope | None:
    points = data.get("cg_envelope")
    if not points:
        return None
    return CGEnvelope(
        tuple(
            (
                float(point["mass_kg"]),
                float(point["forward_limit_m"]),
                float(point["aft_limit_m"]),
            )
            for point in points
        )
    )
