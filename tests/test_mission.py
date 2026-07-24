import unittest

from aircraft_analysis.mission import (
    analyse_mission,
    breguet_jet_range_m,
    cruise_fuel_required_kg,
)
from aircraft_analysis.performance import Aircraft


AIRCRAFT = Aircraft(
    name="Test aircraft",
    wing_area_m2=125.0,
    aspect_ratio=9.5,
    oswald_efficiency=0.82,
    cd0=0.021,
    cl_max_clean=1.5,
    cl_max_takeoff=2.0,
    cl_max_landing=2.4,
    max_thrust_n=250_000.0,
)


class MissionTests(unittest.TestCase):
    def test_breguet_range_increases_with_fuel(self):
        short = breguet_jet_range_m(70_000, 65_000, 230, 17, 1.6e-5)
        long = breguet_jet_range_m(70_000, 60_000, 230, 17, 1.6e-5)
        self.assertGreater(long, short)

    def test_cruise_fuel_increases_with_range(self):
        near = cruise_fuel_required_kg(70_000, 1_000_000, 230, 17, 1.6e-5)
        far = cruise_fuel_required_kg(70_000, 3_000_000, 230, 17, 1.6e-5)
        self.assertGreater(far, near)

    def test_mission_mass_conservation(self):
        result = analyse_mission(
            AIRCRAFT,
            operating_empty_mass_kg=45_000,
            payload_kg=15_000,
            fuel_mass_kg=14_000,
            cruise_range_km=2_500,
            cruise_speed_m_s=230,
            cruise_lift_to_drag=17,
            tsfc_kg_per_n_s=1.6e-5,
        )
        self.assertAlmostEqual(
            result.initial_mass_kg - result.final_mass_kg,
            result.fuel_burn_kg,
            places=6,
        )
        self.assertGreater(result.reserve_fuel_kg, 0)


if __name__ == "__main__":
    unittest.main()
