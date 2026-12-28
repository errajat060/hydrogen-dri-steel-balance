import csv
import io
import math
import subprocess
import sys
import unittest

from dri_balance import FE, FE2O3, H2, H2O, Inputs, calculate


class BalanceTests(unittest.TestCase):
    def test_complete_reaction_matches_stoichiometry(self):
        result = calculate(Inputs(
            ore_kg=FE2O3, hematite_fraction=1, conversion=1,
            hydrogen_utilization=1,
        ))
        self.assertAlmostEqual(result.iron_kg, 2 * FE)
        self.assertAlmostEqual(result.hydrogen_feed_kg, 3 * H2)
        self.assertAlmostEqual(result.water_product_kg, 3 * H2O)
        self.assertEqual(result.hydrogen_out_kg, 0)
        self.assertEqual(result.unreacted_hematite_kg, 0)

    def test_mass_conservation_and_electricity(self):
        inputs = Inputs()
        result = calculate(inputs)
        mass_out = (result.iron_kg + result.unreacted_hematite_kg
                    + result.gangue_kg + result.hydrogen_out_kg
                    + result.water_product_kg)
        self.assertAlmostEqual(inputs.ore_kg + result.hydrogen_feed_kg, mass_out)
        self.assertAlmostEqual(result.hydrogen_reacted_kg / result.hydrogen_feed_kg,
                               inputs.hydrogen_utilization)
        self.assertAlmostEqual(result.total_electricity_kwh,
                               result.hydrogen_feed_kg * 50 + 1000 * 0.60 / 0.90)

    def test_zero_conversion_and_zero_feed(self):
        for inputs in (Inputs(conversion=0), Inputs(ore_kg=0)):
            result = calculate(inputs)
            self.assertEqual(result.hydrogen_feed_kg, 0)
            self.assertEqual(result.iron_kg, 0)
            self.assertAlmostEqual(result.unreacted_hematite_kg + result.gangue_kg,
                                   inputs.ore_kg)

    def test_invalid_inputs(self):
        for args in ({"ore_kg": -1}, {"conversion": 1.01}, {"hematite_fraction": -0.1},
                     {"hydrogen_utilization": 0}, {"heater_efficiency": 1.1},
                     {"heat_kwh_per_kg_ore": math.nan},
                     {"electrolysis_kwh_per_kg_h2": math.inf}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Inputs(**args)

    def test_scenario_cli(self):
        output = subprocess.run(
            [sys.executable, "dri_balance.py", "--scenarios"],
            check=True, text=True, capture_output=True,
        ).stdout
        rows = list(csv.DictReader(io.StringIO(output)))
        self.assertEqual(len(rows), 3)
        self.assertEqual([float(row["hydrogen_utilization"]) for row in rows],
                         [0.5, 0.7, 0.9])
        self.assertGreater(float(rows[0]["total_electricity_kwh"]),
                           float(rows[-1]["total_electricity_kwh"]))
        self.assertAlmostEqual(float(rows[0]["iron_kg"]), float(rows[-1]["iron_kg"]))

    def test_cli_rejects_invalid_input(self):
        result = subprocess.run(
            [sys.executable, "dri_balance.py", "--conversion", "nan"],
            text=True, capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("conversion must be finite", result.stderr)

    def test_overflow_is_rejected_without_partial_scenario_output(self):
        with self.assertRaisesRegex(ValueError, "finite numerical range"):
            calculate(Inputs(ore_kg=1e308))
        result = subprocess.run(
            [sys.executable, "dri_balance.py", "--ore-kg", "1e308", "--scenarios"],
            text=True, capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("finite numerical range", result.stderr)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
