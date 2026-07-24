from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .atmosphere import isa_atmosphere
from .config import load_aircraft, load_envelope, load_mass_items
from .mass_balance import calculate_mass_balance
from .mission import analyse_mission
from .performance import (
    analyse_performance_point,
    landing_ground_roll,
    stall_speed,
    takeoff_ground_roll,
)
from .reports import create_performance_plot, write_json, write_performance_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Aircraft performance, mission and mass-and-CG analysis."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    atmosphere = subparsers.add_parser("atmosphere")
    atmosphere.add_argument("--altitude", type=float, required=True)

    performance = subparsers.add_parser("performance")
    performance.add_argument("--config", required=True)
    performance.add_argument("--mass", type=float)
    performance.add_argument("--altitude", type=float, default=0.0)
    performance.add_argument("--speed", type=float)
    performance.add_argument("--speed-from", type=float, default=70.0)
    performance.add_argument("--speed-to", type=float, default=260.0)
    performance.add_argument("--speed-step", type=float, default=5.0)
    performance.add_argument("--output-dir", default="outputs/performance")
    performance.add_argument("--plot", action="store_true")

    mission = subparsers.add_parser("mission")
    mission.add_argument("--config", required=True)
    mission.add_argument("--output-dir", default="outputs/mission")

    cg = subparsers.add_parser("cg")
    cg.add_argument("--config", required=True)
    cg.add_argument("--output-dir", default="outputs/cg")

    runway = subparsers.add_parser("runway")
    runway.add_argument("--config", required=True)
    runway.add_argument("--mass", type=float)
    runway.add_argument("--altitude", type=float, default=0.0)
    runway.add_argument("--output-dir", default="outputs/runway")
    return parser


def _default_mass(data: dict) -> float:
    masses = data.get("masses", {})
    value = masses.get("maximum_takeoff_mass_kg")
    if value is None:
        raise ValueError("mass was not supplied and config has no maximum_takeoff_mass_kg")
    return float(value)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "atmosphere":
        result = isa_atmosphere(args.altitude)
        print(json.dumps(asdict(result), indent=2))
        return 0

    aircraft, data = load_aircraft(args.config)

    if args.command == "performance":
        mass = args.mass or _default_mass(data)
        if args.speed is not None:
            result = analyse_performance_point(
                aircraft, mass, args.altitude, args.speed
            )
            print(json.dumps(asdict(result), indent=2))
            return 0

        if args.speed_step <= 0 or args.speed_to < args.speed_from:
            raise ValueError("invalid speed sweep")
        rows = []
        speed = args.speed_from
        while speed <= args.speed_to + 1e-9:
            rows.append(
                asdict(
                    analyse_performance_point(
                        aircraft, mass, args.altitude, speed
                    )
                )
            )
            speed += args.speed_step

        output = Path(args.output_dir)
        csv_path = write_performance_csv(rows, output / "performance_sweep.csv")
        summary = {
            "aircraft": aircraft.name,
            "mass_kg": mass,
            "altitude_m": args.altitude,
            "stall_speed_clean_m_s": stall_speed(
                mass, aircraft.wing_area_m2, aircraft.cl_max_clean, args.altitude
            ),
            "max_lift_to_drag": aircraft.max_lift_to_drag,
            "rows": len(rows),
        }
        json_path = write_json(summary, output / "summary.json")
        plot_path = (
            create_performance_plot(rows, output / "thrust_required.png")
            if args.plot
            else None
        )
        print(json.dumps(
            {
                "summary": summary,
                "files": {
                    "csv": str(csv_path),
                    "json": str(json_path),
                    "plot": str(plot_path) if plot_path else None,
                },
            },
            indent=2,
        ))
        return 0

    if args.command == "mission":
        mission_data = data["mission"]
        masses = data["masses"]
        result = analyse_mission(
            aircraft,
            operating_empty_mass_kg=float(masses["operating_empty_mass_kg"]),
            payload_kg=float(masses["payload_kg"]),
            fuel_mass_kg=float(masses["fuel_mass_kg"]),
            cruise_range_km=float(mission_data["cruise_range_km"]),
            cruise_speed_m_s=float(mission_data["cruise_speed_m_s"]),
            cruise_lift_to_drag=(
                float(mission_data["cruise_lift_to_drag"])
                if mission_data.get("cruise_lift_to_drag") is not None
                else None
            ),
            tsfc_kg_per_n_s=float(mission_data["tsfc_kg_per_n_s"]),
            taxi_fuel_kg=float(mission_data.get("taxi_fuel_kg", 150.0)),
            climb_fuel_fraction=float(
                mission_data.get("climb_fuel_fraction", 0.015)
            ),
            descent_fuel_fraction=float(
                mission_data.get("descent_fuel_fraction", 0.003)
            ),
            reserve_loiter_min=float(
                mission_data.get("reserve_loiter_min", 30.0)
            ),
        )
        path = write_json(result, Path(args.output_dir) / "mission_summary.json")
        print(json.dumps({"result": asdict(result), "file": str(path)}, indent=2))
        return 0

    if args.command == "cg":
        items = load_mass_items(data)
        envelope = load_envelope(data)
        result = calculate_mass_balance(items, envelope)
        path = write_json(result, Path(args.output_dir) / "cg_summary.json")
        print(json.dumps({"result": asdict(result), "file": str(path)}, indent=2))
        return 0

    if args.command == "runway":
        mass = args.mass or _default_mass(data)
        result = {
            "aircraft": aircraft.name,
            "mass_kg": mass,
            "altitude_m": args.altitude,
            "takeoff_ground_roll_m": takeoff_ground_roll(
                aircraft, mass, args.altitude
            ),
            "landing_ground_roll_m": landing_ground_roll(
                aircraft, mass, args.altitude
            ),
        }
        path = write_json(result, Path(args.output_dir) / "runway_summary.json")
        print(json.dumps({"result": result, "file": str(path)}, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
