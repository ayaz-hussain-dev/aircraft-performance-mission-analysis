import unittest

from aircraft_analysis.mass_balance import (
    CGEnvelope,
    MassItem,
    calculate_mass_balance,
)


class MassBalanceTests(unittest.TestCase):
    def test_cg_is_mass_weighted_average(self):
        result = calculate_mass_balance(
            [MassItem("A", 100, 10), MassItem("B", 100, 20)]
        )
        self.assertAlmostEqual(result.cg_arm_m, 15.0)

    def test_envelope_interpolation(self):
        envelope = CGEnvelope(
            (
                (1_000, 10.0, 20.0),
                (2_000, 12.0, 18.0),
            )
        )
        forward, aft = envelope.limits_at(1_500)
        self.assertAlmostEqual(forward, 11.0)
        self.assertAlmostEqual(aft, 19.0)

    def test_inside_envelope(self):
        envelope = CGEnvelope(
            (
                (1_000, 10.0, 20.0),
                (2_000, 10.0, 20.0),
            )
        )
        result = calculate_mass_balance(
            [MassItem("A", 750, 14), MassItem("B", 750, 16)],
            envelope,
        )
        self.assertTrue(result.within_envelope)

    def test_outside_envelope(self):
        envelope = CGEnvelope(
            (
                (1_000, 10.0, 14.0),
                (2_000, 10.0, 14.0),
            )
        )
        result = calculate_mass_balance(
            [MassItem("A", 750, 15), MassItem("B", 750, 16)],
            envelope,
        )
        self.assertFalse(result.within_envelope)


if __name__ == "__main__":
    unittest.main()
