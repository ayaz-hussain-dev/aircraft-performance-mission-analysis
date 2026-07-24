from aircraft_analysis.config import load_aircraft
from aircraft_analysis.performance import (
    analyse_performance_point,
    landing_ground_roll,
    stall_speed,
    takeoff_ground_roll,
)

aircraft, data = load_aircraft("configs/hydrogen-narrowbody-concept.json")
mass = data["masses"]["maximum_takeoff_mass_kg"]

print(f"Aircraft: {aircraft.name}")
print(f"Clean stall speed: {stall_speed(mass, aircraft.wing_area_m2, aircraft.cl_max_clean):.1f} m/s")
print(f"Maximum theoretical L/D: {aircraft.max_lift_to_drag:.1f}")

point = analyse_performance_point(
    aircraft=aircraft,
    mass_kg=mass,
    altitude_m=10_000.0,
    speed_m_s=230.0,
)
print(f"Cruise Mach number: {point.mach:.3f}")
print(f"Cruise L/D: {point.lift_to_drag:.1f}")
print(f"Estimated rate of climb: {point.rate_of_climb_m_s:.1f} m/s")

print(f"Take-off ground roll: {takeoff_ground_roll(aircraft, mass):.0f} m")
print(f"Landing ground roll: {landing_ground_roll(aircraft, 81_600):.0f} m")
