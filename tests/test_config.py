import unittest
from pathlib import Path

from aircraft_analysis.config import load_aircraft, load_envelope, load_mass_items


class ConfigTests(unittest.TestCase):
    def test_example_config_loads(self):
        path = Path("configs/hydrogen-narrowbody-concept.json")
        aircraft, data = load_aircraft(path)
        self.assertEqual(aircraft.name, "Hydrogen Narrow-Body Concept")
        self.assertGreater(len(load_mass_items(data)), 0)
        self.assertIsNotNone(load_envelope(data))


if __name__ == "__main__":
    unittest.main()
