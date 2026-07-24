import unittest

from aircraft_analysis.performance import (
    Aircraft,
    analyse_performance_point,
    landing_ground_roll,
    stall_speed,
    takeoff_ground_roll,
)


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


class PerformanceTests(unittest.TestCase):
    def test_stall_speed_increases_with_mass(self):
        low = stall_speed(60_000, 125, 1.5)
        high = stall_speed(80_000, 125, 1.5)
        self.assertGreater(high, low)

    def test_stall_speed_increases_with_altitude(self):
        sea_level = stall_speed(70_000, 125, 1.5, 0)
        altitude = stall_speed(70_000, 125, 1.5, 5_000)
        self.assertGreater(altitude, sea_level)

    def test_max_lift_to_drag_is_reasonable(self):
        self.assertGreater(AIRCRAFT.max_lift_to_drag, 14)
        self.assertLess(AIRCRAFT.max_lift_to_drag, 22)

    def test_performance_point_is_consistent(self):
        point = analyse_performance_point(AIRCRAFT, 70_000, 10_000, 230)
        self.assertGreater(point.drag_n, 0)
        self.assertGreater(point.lift_to_drag, 0)
        self.assertAlmostEqual(
            point.excess_thrust_n,
            point.thrust_available_n - point.drag_n,
            places=6,
        )

    def test_runway_estimates_are_positive(self):
        self.assertGreater(takeoff_ground_roll(AIRCRAFT, 70_000), 0)
        self.assertGreater(landing_ground_roll(AIRCRAFT, 60_000), 0)


if __name__ == "__main__":
    unittest.main()
