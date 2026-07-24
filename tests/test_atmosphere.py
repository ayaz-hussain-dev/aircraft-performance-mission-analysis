import unittest

from aircraft_analysis.atmosphere import isa_atmosphere


class AtmosphereTests(unittest.TestCase):
    def test_sea_level_values(self):
        state = isa_atmosphere(0.0)
        self.assertAlmostEqual(state.temperature_k, 288.15, places=2)
        self.assertAlmostEqual(state.pressure_pa, 101325.0, delta=1.0)
        self.assertAlmostEqual(state.density_kg_m3, 1.225, delta=0.002)

    def test_eleven_kilometres(self):
        state = isa_atmosphere(11_000.0)
        self.assertAlmostEqual(state.temperature_k, 216.65, delta=0.05)
        self.assertAlmostEqual(state.pressure_pa, 22632.0, delta=40.0)

    def test_density_decreases_with_altitude(self):
        self.assertGreater(
            isa_atmosphere(0).density_kg_m3,
            isa_atmosphere(10_000).density_kg_m3,
        )

    def test_rejects_out_of_range_altitude(self):
        with self.assertRaises(ValueError):
            isa_atmosphere(25_000)


if __name__ == "__main__":
    unittest.main()
